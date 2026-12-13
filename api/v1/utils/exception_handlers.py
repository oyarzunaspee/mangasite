from fastapi_problem.error import StatusProblem, Problem, NotFoundProblem
from fastapi_problem.handler import (
    ExceptionHandler,
    new_exception_handler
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
            data = r.json()["data"][0]

            free_card = {}

            card_fields = ["name", "level", "desc", "atk", "def", "archetype"]
            for field in card_fields:
                free_card[f"{field}"] = data[f"{field}"]

            free_card["type"] = data["humanReadableCardType"]
            free_card["price"] = data["card_prices"][0]
            free_card["card"] = data["card_images"][0]["image_url"]
            
            return Problem(
                title="Not Found",
                free_card=free_card,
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

not_found_exception = new_exception_handler(
    unhandled_wrappers={
        "404": NotFoundError,
    },
    http_exception_handler=http_exception_handler,
)