from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    bio: Optional[str]
    avatar_url: Optional[str]
    cover_url: Optional[str]
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfile(UserResponse):
    followers_count: int = 0
    following_count: int = 0
    posts_count: int = 0
    is_following: bool = False


class Token(BaseModel):
    access_token: str
    token_type: str


# Post schemas
class PostCreate(BaseModel):
    content: str
    image_url: Optional[str] = None


class PostResponse(BaseModel):
    id: int
    content: str
    image_url: Optional[str]
    author: UserResponse
    likes_count: int = 0
    comments_count: int = 0
    is_liked: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


# Comment schemas
class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None


class CommentResponse(BaseModel):
    id: int
    content: str
    author: UserResponse
    post_id: int
    parent_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# Notification schemas
class NotificationResponse(BaseModel):
    id: int
    type: str
    message: str
    read: bool
    related_user_id: Optional[int]
    related_post_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True
