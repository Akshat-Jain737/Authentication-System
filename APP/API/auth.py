from fastapi import APIRouter, Depends, Response, status, Request
from APP.API.SERVICES.email_services import Email
from APP.API.SERVICES.user_service import UserServices
from APP.CORE.security import Oauth
from APP.SCHEMA.user_schema import EmailSchema, OTPVerifySchema, UserSchema
from dependencies import UserFunc, UserServicesDep


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_data: UserSchema, user_service: UserServicesDep):
    # Create the user via the service
    await user_service.register_user(user_data)
    return {"message": "Registration successful. Check email for verification code"}

@router.post('/verify_email')
async def verify(otpschema:OTPVerifySchema,user_service: UserServicesDep):
    await user_service.verfy(otpschema)
    return {"NOTE":"VERIFIED"}

@router.post("/resend_otp")
async def resend(email:EmailSchema,user_service: UserServicesDep):
    ans=await user_service.resend_OTP(email)
    return ans

@router.post("/login")
def LogIN(user:UserSchema,user_service: UserServicesDep, request:Request, response:Response):
    return user_service.Login(user, request, response)


@router.get('/refresh')
def refresh(request:Request, response:Response, user_service:UserServicesDep):
    return user_service.refresh(request, response)

@router.get("/sessions")
def Sessions(user_service:UserServicesDep, request:Request):
    return user_service.sessions(request)


# @router.get("/inspect-all-cookies/")
# def inspect_all_cookies(request: Request):
#     """
#     Grabs the raw dictionary of all cookies stored by the browser for this domain.
#     """
#     all_cookies = request.cookies
    
#     # Example: Check if a specific cookie exists manually
#     user_session = all_cookies.get("session_id", "No active session")
    
#     return {
#         "total_cookies_found": len(all_cookies),
#         "all_stored_data": all_cookies,
#         "specific_session": user_session
#     }


@router.post("/delete")
def delete(response:Response):
    response.delete_cookie("refresh-token")
    return {"message": "All cookies removed"}

@router.post("/logout")
def logout(user_service: UserServicesDep, request: Request, response: Response):
    return user_service.logout(request, response)

@router.post("/logout_from_all")
def logout_from_all(user_service: UserServicesDep, request: Request, response: Response):
    return user_service.logout_from_all(request, response)


@router.get("/protected")
def Protected_Route(user_service: UserServicesDep,token:str=Depends(Oauth)):
    return user_service.protected_routes(token)