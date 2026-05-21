from sqlmodel import create_engine, Session
from APP.CORE.config import DBSettings

obj=DBSettings()

engine=create_engine(url=obj.url())

def get_session():
    with Session(engine) as session:
        yield session