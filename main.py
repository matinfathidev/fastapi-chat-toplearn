from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models import User, Message
from schemas import (
    UserCreate,
    UserLogin,
    UserOut,
    Token,
    MessageOut,
    MessageList,
    MessageCreate,
)
from auth import (
    authenticate_user,
    create_access_token,
    create_user,
    create_message,
    get_messages,
    get_user,
)
from dependencies import get_current_user, get_current_active_user
from graphql_schema import schema
from strawberry.fastapi import GraphQLRouter

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chat App 1 - SQLite + GraphQL + WebSocket")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(GraphQLRouter(schema), prefix="/graphql")

active_connections: dict = {}


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.post("/register", response_model=UserOut)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user_in.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    user = create_user(db, user_in.username, user_in.password)
    return user


@app.post("/login", response_model=Token)
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_in.username, user_in.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_active_user)):
    return current_user


@app.get("/users", response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return db.query(User).all()


@app.get("/messages", response_model=MessageList)
def list_messages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    messages = get_messages(db)
    return {"messages": messages}


@app.post("/messages", response_model=MessageOut)
async def send_message_rest(
    message_in: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    message = create_message(db, message_in.content, current_user.id)
    payload = f"User {current_user.id}: {message_in.content}"
    for uid, conn in active_connections.items():
        if uid != current_user.id:
            await conn.send_text(payload)
    return message


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()
    active_connections[user_id] = websocket
    try:
        while True:
            data = await websocket.receive_text()
            for uid, conn in active_connections.items():
                if uid != user_id:
                    await conn.send_text(f"User {user_id}: {data}")
    except WebSocketDisconnect:
        active_connections.pop(user_id, None)




@app.get("/")
def root():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")
