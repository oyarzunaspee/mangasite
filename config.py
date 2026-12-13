import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ENV: str
    DEBUG: bool
    DB: str
    INIT: str
    STORE_URL: str
    FRONTEND_URL: str
    TWITTER_CLIENT_ID: str
    TWITTER_CLIENT_SECRET: str
    TWITTER_CALLBACK_URL: str
    REDIRECT_URL: str
    CLOUDFLARE_TOKEN_ID: str
    CLOUDFLARE_TOKEN_KEY: str
    CLOUDFLARE_URL: str
    SENTRY_DSN: str
    class Config:
        env_file = f".env.{os.getenv("ENV", "dev")}"
settings = Settings()