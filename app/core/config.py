from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_URL: str = "https://november7-730026606190.europe-west1.run.app/messages"
    
    class Config:
        env_file = ".env"

settings = Settings()
