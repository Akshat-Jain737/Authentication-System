from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import uuid
from fastapi.security import OAuth2PasswordBearer
from fastapi import HTTPException, status

import argon2
import jwt
from passlib.context import CryptContext
pwd_context = CryptContext(
schemes=["argon2"],
deprecated="auto"
)

Oauth=OAuth2PasswordBearer(tokenUrl='/auth/login')


def get_hash_password(password):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data:int):
    token=jwt.encode(
        payload={ # data
            "sub":str(data),
            "type":"access",
            "exp":datetime.now(timezone.utc)+timedelta(minutes=15)
        },
        algorithm="HS256", # header
        key="secured" # signature
    )
    return token

def create_refresh_token(session_id:str|uuid.UUID):
    token=jwt.encode(
        payload={ # data
            "jti":str(session_id),
            "exp":datetime.now(timezone.utc)+timedelta(days=30)
        },
        algorithm="HS256", # header
        key="secured" # signature
    )
    return token

def hash_token(token:str):
    return hashlib.sha256(token.encode()).hexdigest()

def decode_token(token:str):
    try:
        data=jwt.decode(token, algorithms=["HS256"], key='secured')
        return data
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
