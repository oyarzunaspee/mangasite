from fastapi import APIRouter, status, Cookie, Query
from api.v1.routes.manga.models import Page, Volume, Chapter
from .models import Character, FilterQueries
from fastapi_problem.error import ServerProblem
from beanie.operators import And
from operator import itemgetter
from typing import Annotated, Optional
import sentry_sdk
from config import settings


router = APIRouter(prefix="/filter", tags=["filter"])

# perform filtering
@router.get("/query")
async def perform_filter(
    queries: Annotated[FilterQueries, Query()]
    ):
    try:
        # check conditional fields for each tab
        queries.validate_tab()

        results = await queries.execute_query()
        if settings.ENV == "prod":
            sentry_sdk.logger.info(
                "Filter Query",
                attributes = queries.model_dump()
            )
        return {"status": status.HTTP_200_OK, "results": results}
    except Exception as e:
        raise ServerProblem(detail=e)

@router.get("/volume/{volume}/chapters")
async def get_volume_chapters(volume: int):
    try:
        chapters = await Page.find(And(
            Page.volume.counter == volume,
            Page.volume.bunkoban == False
        ), fetch_links=True).distinct("chapter")
        return {"status": status.HTTP_200_OK, "chapters": chapters}
    except Exception as e:
        raise ServerProblem(detail=e)


# get filter field data
@router.get("/populate")
async def filter_populate(
    token: Optional[str] = Cookie(default=None)
    ):
    try:
        exclude_none = { "$ne" : None }
        sagas = await Volume.distinct( "saga" , { "saga" : exclude_none } )
        arcs = await Chapter.distinct("arc", { "arc" : exclude_none })
        duels = await Chapter.distinct("duel", { "duel" : exclude_none })
        grouped_chars = await Character.get_groups()

        return {
            "status": status.HTTP_200_OK,
            "filters": {
                "saga": sagas,
                "arc": sorted(arcs, key=itemgetter("number")),
                "duel": duels,
                "groups": grouped_chars,
                "page": Page.Settings.page_filters
            }
        }
    except Exception as e:
        raise ServerProblem(detail=e)