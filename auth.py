from typing import Optional
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
from schemas import TokenData
from database import SessionLocal
from models import User, Message

SECRET_KEY = "qwer1234!@#$"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def verify_password(plain_password: str, hashed_password: str) -> bool:
    pwd = plain_password.encode("utf-8")[:72]
    return bcrypt.checkpw(pwd, hashed_password.encode("utf-8"))


def get_password_hash(password: str) -> str:
    pwd = password.encode("utf-8")[:72]
    hashed = bcrypt.hashpw(pwd, bcrypt.gensalt())
    return hashed.decode("utf-8")



def authenticate_user(db, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_user_by_username(db, username: str):
    return db.query(User).filter(User.username == username).first()


def create_user(db, username: str, password: str):
    hashed_password = get_password_hash(password)
    db_user = User(username=username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_message(db, content: str, sender_id: int):
    db_message = Message(content=content, sender_id=sender_id)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message


def get_messages(db, skip: int = 0, limit: int = 100):
    return db.query(Message).offset(skip).limit(limit).all()


def get_user(db, user_id: int):
    return db.query(User).filter(User.id == user_id).first()
