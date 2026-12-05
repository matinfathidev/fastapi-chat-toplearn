from pydantic import BaseModel, constr
from datetime import datetime
from typing import Optional, List


class TokenData(BaseModel):
    username: Optional[str] = None


class UserBase(BaseModel):
    username: constr(min_length=3, max_length=50)


class UserCreate(UserBase):
    password: constr(min_length=6, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class UserOut(UserBase):
    id: int
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class MessageBase(BaseModel):
    content: constr(min_length=1, max_length=1000)


class MessageCreate(MessageBase):
    sender_id: int


class MessageOut(MessageBase):
    id: int
    sender_id: int
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class MessageList(BaseModel):
    messages: List[MessageOut]


