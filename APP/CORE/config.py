from pydantic_settings import BaseSettings, SettingsConfigDict
from urllib.parse import quote_plus
import redis

class DBSettings(BaseSettings):
    server:str
    port:int
    db_user:str
    password:str
    Schema:str  


    model_config=SettingsConfigDict(env_file='.env',extra='ignore')
    def url(self):
        encoded_password = quote_plus(self.password)
        # encoded_password = encoded_password.replace("%", "%%")

        DataBase_URL=f'mysql+pymysql://{self.db_user}:{encoded_password}@{self.server}:{self.port}/{self.Schema}'
        print(DataBase_URL)
        return DataBase_URL

class EmailSettings(BaseSettings):
    MAIL_USERNAME:str
    MAIL_SERVER:str
    MAIL_PORT:int
    MAIL_FROM:str
    MAIL_PASS:str
    MAIL_FROM_NAME:str
    
    model_config=SettingsConfigDict(env_file='.env',extra='ignore')

emailobj=EmailSettings()