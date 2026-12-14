from fastapi import FastAPI
import uvicorn
from connection import lifespan
from api.v1.routes import router
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from fastapi_problem.handler import add_exception_handler
from api.v1.utils.exception_handlers import not_found_exception
import sentry_sdk
import os
from dotenv import load_dotenv
from config import settings

load_dotenv()

if settings.ENV == "prod":
    sentry_sdk.init(
        dsn= os.getenv("SENTRY_DSN")
    )


app = FastAPI(lifespan=lifespan)

origins = [os.getenv("FRONTEND_URL")]

# middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"]
)
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY"), same_site="none", https_only=True )

# exceptions
add_exception_handler(app, not_found_exception)

# router
app.include_router(router)


if __name__ == "__main__":
    uvicorn.run("main:app", ssl_keyfile="path/to/key.pem", ssl_certfile="path/to/cert.pem")