from typing import Annotated
from fastapi import Depends
from sqlmodel import Session
from APP.API.SERVICES.user_service import UserServices
from APP.CORE.database import get_session

def UserFunc(session=Depends(get_session)):
    return UserServices(session)

UserServicesDep=Annotated[UserServices, Depends(UserFunc)]