from datetime import datetime, timedelta, timezone
import uuid
from user_agents import parse
from fastapi import Cookie, HTTPException, Response, status, Request
from sqlmodel import Session, select
from APP.API.SERVICES.email_services import Email
from APP.API.SERVICES.otp_services import deleteOTP, generate_otp, getOTP, saveOTP
from APP.MODEL.models import Sessions, User
from APP.SCHEMA.user_schema import EmailSchema, OTPVerifySchema, UserSchema
from APP.CORE.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_hash_password,
    hash_token,
    verify_password,
)

class UserServices:
    def __init__(self, session: Session):
        self.session = session

    async def register_user(self, user_data: UserSchema):
        # 1. Check if email already exists
        statement = select(User).where(User.email == user_data.email)
        if self.session.exec(statement).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        
        # 2. Hash password and create user with is_verified=False
        hashed_pwd = get_hash_password(user_data.password)
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_pwd,
            is_verified=False
        )
        
        # 3. Save to database

        plain_otp=generate_otp()
        hashed_otp=get_hash_password(plain_otp)

        try:
            self.session.add(new_user)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise
        self.session.refresh(new_user)

        await saveOTP(user_data.email, hashed_otp)
        await Email(user_data.email, plain_otp)
        
        return new_user

    async def verfy(self,vefy:OTPVerifySchema):
        user = self.session.exec(
            select(User).where(User.email == vefy.email)
        ).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already verified"
            )

        else:
            otp=await getOTP(vefy.email)
            if not otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="OTP expired"
                )
            
            if not verify_password(vefy.otp, otp):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid OTP"
                )
            
            user.is_verified=True
            self.session.add(user)
            self.session.commit()
            await deleteOTP(user.email)
        return

    async def resend_OTP(self, email: EmailSchema):
        user = self.session.exec(
            select(User).where(User.email == email.email)
        ).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already verified"
            )
            
        plain_otp = generate_otp()
        hashed_otp = get_hash_password(plain_otp)
        
        await saveOTP(email.email, hashed_otp)
        await Email(email.email, plain_otp)
        
        return {"message": "OTP resent successfully"}
    
    def Login(self, user:UserSchema, request:Request, response:Response):
        user_db = self.session.exec(
            select(User).where(User.email == user.email)
        ).first()
        if not user_db:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        if not user_db.is_verified:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Email not verified"
            )
        if (verify_password(user.password,user_db.hashed_password)) is False:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )


        session_id=uuid.uuid4()
        refresh_token=create_refresh_token(session_id)
        session = Sessions(
            session_id=session_id,
            user_id=user_db.id,
            refresh_token=hash_token(refresh_token),
            device_info=request.headers.get("user-agent"),
            expires_at=datetime.now(timezone.utc) + timedelta(days=30)
        )

        self.session.add(session)
        self.session.commit() 

        response.set_cookie(
            key="refresh-token",
            value=refresh_token,
            secure=False,
            samesite="Lax"
        )


        return {
            "access_token":create_access_token(user_db.id),
            "token_type": "bearer"
        }


    def refresh(self,request:Request, response:Response):
        token = request.cookies.get("refresh-token") # str

        if token:
            data=decode_token(token)
            session_id=data["jti"]
            is_session = self.session.exec(
                select(Sessions).where(
                    Sessions.session_id == uuid.UUID(session_id)
                )
            ).first()

            if not is_session:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Session not found or revoked'
                )
                
            if (
                is_session.is_revoked 
                or is_session.expires_at.replace(tzinfo=timezone.utc) 
                < datetime.now(timezone.utc)
            ):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Session revoked or expired'
                )

            if is_session.refresh_token != hash_token(token):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Invalid refresh token'
                )

            new_refresh_token=create_refresh_token(session_id)
            is_session.created_at=datetime.now(timezone.utc)
            is_session.expires_at=datetime.now(timezone.utc) + timedelta(days=30)
            is_session.refresh_token=hash_token(new_refresh_token)
    
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Refresh token missing'
            )

        response.set_cookie(
            key='refresh-token',
            value=new_refresh_token,
            secure=False,
            samesite='Lax'
        )

        self.session.add(is_session)
        self.session.commit()

        return {
            "access_token":create_access_token(is_session.user_id)
        }



    def sessions(self, request:Request):
        token = request.cookies.get("refresh-token") # str

        if token:
            data=decode_token(token)
            session_id=data["jti"]
            is_session = self.session.exec(
                select(Sessions).where(
                    Sessions.session_id == uuid.UUID(session_id)
                )
            ).first()

            
            if not is_session:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Session not found'
                )
                
            if (
                is_session.is_revoked 
                or is_session.expires_at.replace(tzinfo=timezone.utc) 
                < datetime.now(timezone.utc)
            ):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail='Session revoked or expired'
                )

            user_id=is_session.user_id
            sessions=[]

            my_sessions = self.session.exec(
                select(Sessions.device_info)
                .where(Sessions.user_id == user_id)
                .where(Sessions.is_revoked != True)
                .where(Sessions.expires_at > datetime.now(timezone.utc))
            ).all()

            for session in my_sessions:
                ua = parse(session)
                sessions.append(
                    {
                        "browser":ua.browser.family,
                        "device":ua.device.family
                    }
                )

            return sessions
    
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Refresh token missing'
            )
        
    def logout(self, request:Request, response:Response):
        token=request.cookies.get("refresh-token")
        if token:
            try:
                data=decode_token(token)
                session_id=data["jti"]
                is_session = self.session.exec(
                    select(Sessions).where(
                        Sessions.session_id == uuid.UUID(session_id)
                    )
                ).first()

                if is_session:
                    is_session.is_revoked=True
                    self.session.add(is_session)
                    self.session.commit()
            except HTTPException:
                pass
                
        response.delete_cookie("refresh-token")
        return {"detail": "logout successful"}
        
    def logout_from_all(self, request:Request, response:Response):
        token=request.cookies.get("refresh-token")
        if token:
            try:
                data=decode_token(token)
                session_id=data["jti"]
                is_session = self.session.exec(
                    select(Sessions).where(
                        Sessions.session_id == uuid.UUID(session_id)
                    )
                ).first()

                if is_session:
                    all_user_sessions = self.session.exec(
                        select(Sessions).where(
                            Sessions.user_id == is_session.user_id
                        )
                    ).all()
                    for s in all_user_sessions:
                        s.is_revoked = True
                        self.session.add(s)
                    self.session.commit()
            except HTTPException:
                pass
            
        response.delete_cookie("refresh-token")
        return {"detail": "logged out from all devices"}
    
    def protected_routes(self,token:str):
        data = decode_token(token)
        return {"message": "Successfully authenticated", "user_data": data}