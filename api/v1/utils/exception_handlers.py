from fastapi_problem.error import StatusProblem, Problem, NotFoundProblem
from fastapi_problem.handler import (
    ExceptionHandler,
    add_exception_handler,
    new_exception_handler,
)
from starlette.exceptions import HTTPException
from starlette.requests import Request
import httpx
import os
from dotenv import load_dotenv

load_dotenv()

REDIRECT_URL = os.getenv("REDIRECT_URL")

class NotFoundError(StatusProblem):
    
    status = 404
        
    free_card = {}

def http_exception_handler(
    eh: ExceptionHandler,
    request: Request,
    exc: HTTPException,
) -> Problem:
    if exc.status_code == 404:
        try:
            r = httpx.get(REDIRECT_URL)
            return Problem(
                title="Not Found",
                free_card=r.json()["data"],
                status=404,
                type_="not-found",
            )
        except:
            return Problem(
                    title=exc.detail,
                    status=exc.status_code,
                )

    return Problem(
        title=exc.detail,
        status=exc.status_code,
    )