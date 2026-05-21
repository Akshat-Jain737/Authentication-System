from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from APP.API.SERVICES.otp_services import generate_otp
from APP.CORE.config import emailobj

conf = ConnectionConfig(
    MAIL_USERNAME=emailobj.MAIL_USERNAME,
    MAIL_PASSWORD=emailobj.MAIL_PASS,
    MAIL_FROM=emailobj.MAIL_FROM,
    MAIL_PORT=emailobj.MAIL_PORT,
    MAIL_SERVER=emailobj.MAIL_SERVER,
    MAIL_FROM_NAME=emailobj.MAIL_FROM_NAME,
    MAIL_STARTTLS=False,
    MAIL_SSL_TLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)

fast_mail = FastMail(conf)


async def Email(email:str, otp:str):
    await fast_mail.send_message(
        message=MessageSchema(
            recipients=[email],
            subject="OTP",
            body=otp,
            subtype=MessageType.plain
        )
    )
