from pydantic import BaseModel, EmailStr

class UserSchema(BaseModel):
    email:str
    password:str

class OTPVerifySchema(BaseModel):
    email: str
    otp: str

class EmailSchema(BaseModel):
    email:str