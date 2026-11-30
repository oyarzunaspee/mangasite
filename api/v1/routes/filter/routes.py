from fastapi import APIRouter, status, Cookie, Query
from api.v1.routes.auth.decorators import auth_user
from api.v1.routes.manga.models import Page, Volume, Chapter
from api.v1.routes.manga.pipeline import PipelineDoc
from .models import Character, FilterQueries
from fastapi_problem.error import ServerProblem, BadRequestProblem
from beanie.operators import Or, In, And
from operator import itemgetter
from typing import Annotated, Optional
from api.v1.routes.filter.models import Tab


router = APIRouter(prefix="/filter", tags=["filter"])

@router.get("/query")
async def perform_filter(
    queries: Annotated[FilterQueries, Query()]
    ):
    try:
        # check conditional fields for each tab
        queries.validate_tab()

        results = await queries.execute_query()
        return {"status": status.HTTP_200_OK, "results": results}
    except Exception as e:
        raise ServerProblem(detail=e)

@router.get("/volume/{volume}")
async def get_volume_chapters(volume: int):
    try:
        chapters = await Page.find(And(
            Page.volume.counter == volume,
            Page.volume.bunkoban == False
        ), fetch_links=True).distinct("chapter")
        return {"status": status.HTTP_200_OK, "chapters": chapters}
    except Exception as e:
        raise ServerProblem(detail=e)


@router.get("")
@auth_user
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