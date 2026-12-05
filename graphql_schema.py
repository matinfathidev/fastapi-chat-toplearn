import strawberry
from typing import List, Optional
from strawberry.types import Info
from sqlalchemy.orm import Session
from database import get_db
from models import User, Message
from auth import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    create_user,
    create_message,
    get_messages,
    get_user,
)
from dependencies import get_current_user



@strawberry.type
class UserType:
    id: int
    username: str
    created_at: Optional[str]


@strawberry.type
class MessageType:
    id: int
    content: str
    sender_id: int
    created_at: Optional[str]


@strawberry.type
class Query:
    @strawberry.field
    def users(self, info: Info) -> List[UserType]:
        db: Session = next(get_db())
        users = db.query(User).all()
        return [
            UserType(id=u.id, username=u.username, created_at=str(u.created_at) if u.created_at else None)
            for u in users
        ]

    @strawberry.field
    def messages(self, info: Info) -> List[MessageType]:
        db: Session = next(get_db())
        messages = db.query(Message).all()
        return [
            MessageType(
                id=m.id,
                content=m.content,
                sender_id=m.sender_id,
                created_at=str(m.created_at) if m.created_at else None,
            )
            for m in messages
        ]


@strawberry.type
class Mutation:
    @strawberry.mutation
    def register(self, username: str, password: str) -> UserType:
        db: Session = next(get_db())
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            raise Exception("Username already exists")
        user = create_user(db, username, password)
        return UserType(id=user.id, username=user.username, created_at=str(user.created_at))

    @strawberry.mutation
    def login(self, username: str, password: str) -> str:
        db: Session = next(get_db())
        user = authenticate_user(db, username, password)
        if not user:
            raise Exception("Invalid credentials")
        access_token = create_access_token(data={"sub": user.username})
        return access_token

    @strawberry.mutation
    def send_message(self, content: str, sender_id: int) -> MessageType:
        db: Session = next(get_db())
        user = get_user(db, sender_id)
        if not user:
            raise Exception("User not found")
        message = create_message(db, content, sender_id)
        return MessageType(
            id=message.id,
            content=message.content,
            sender_id=message.sender_id,
            created_at=str(message.created_at) if message.created_at else None,
        )


schema = strawberry.Schema(query=Query, mutation=Mutation)
