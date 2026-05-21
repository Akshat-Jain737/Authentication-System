from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone
import uuid

class User(SQLModel, table=True):
    id:Optional[int]=Field(default=None, primary_key=True)
    email:str=Field(
        unique=True,
        index=True
    )
    hashed_password: str
    is_verified:bool = False
    created_at:datetime=Field(default_factory=lambda: datetime.now(timezone.utc)) # load new every time in DB 

class OTP(SQLModel, table=True):
    id:int|None=Field(default=None, primary_key=True)
    user_id:int=Field(foreign_key="user.id")
    hashed_otp:str
    expires_at:datetime
    created_at:datetime=Field(default_factory=lambda:datetime.now(timezone.utc))

class Sessions(SQLModel,table=True):
    session_id:uuid.UUID=Field(primary_key=True)
    user_id:int=Field(foreign_key="user.id")
    refresh_token:str
    device_info:str
    is_revoked:bool=Field(default=False)
    expires_at:datetime
    created_at:datetime=Field(default_factory=lambda:datetime.now(timezone.utc))
