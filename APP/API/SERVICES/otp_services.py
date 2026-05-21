import secrets
from APP.CORE.redis import r

def generate_otp() -> str:
    return "".join(secrets.choice("0123456789") for _ in range(6))

async def saveOTP(email:str, otp:str):
    await r.set(f"OTP:{email}", otp,ex=300)

async def getOTP(email:str):
    return await r.get(f'OTP:{email}')

async def deleteOTP(email: str):
    key = f"OTP:{email}"
    await r.delete(key)