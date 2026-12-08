from fastapi import APIRouter, status
from .models import Page, IndividualPages, Chapter
from beanie.operators import Or
from fastapi_problem.error import ServerProblem
from .pipeline import PipelineDoc
from api.v1.utils.logs import logger
from .models import VolumeCover


router = APIRouter(prefix="/manga", tags=["manga"])


# volumes by bunkoban
@router.get("/volumes")
async def get_volumes(
    bunkoban: bool = False
):
    try:
        pipeline = PipelineDoc(bunkoban=bunkoban).build_pipeline()
        volumes = await Page.query_volumes(pipeline)

        return {"status": status.HTTP_200_OK, "volumes": volumes}
    except Exception as e:
        raise ServerProblem(detail=e)

# volume covers
@router.get("/volumes/covers")
async def get_volume_covers(
    bunkoban: bool = False
):
    try:
        covers = await Page.get_volume_covers(bunkoban=bunkoban)

        return {"status": status.HTTP_200_OK, "covers": covers}
    except Exception as e:
        raise ServerProblem(detail=e)

# pages by chapter
@router.get("/chapter/{chapter_number}/pages")
async def get_pages(
    chapter_number: int,
    bunkoban: bool = False
):
    try:
        pages = await Page.find(
            Page.volume.bunkoban == bunkoban,
            Page.chapter.number == chapter_number,
            fetch_links=True
        ).sort(+Page.number).project(IndividualPages).to_list()

        next_limit = await Chapter.find().sort(-Chapter.number).first_or_none()

        logger.info("Chapter pages requested")

        return {"status": status.HTTP_200_OK, "pages": pages, "next_limit": next_limit.number}
    except Exception as e:
        raise ServerProblem(detail=e)


# individual bunkoban comparison
@router.get("/chapter/{chapter_number}/compare")
async def compare_bunkoban(
    chapter_number: int, 
    bunkoban: bool = False
):
    try:
        pages = await Page.find(
            Page.chapter.number == chapter_number, 
            Page.volume.bunkoban == (not bunkoban),
            Or(
                Page.content == True,
                Page.chapter_cover == True
            ),
            fetch_links=True
        ).sort(+Page.number).project(IndividualPages).to_list()

        request_pages = Page.find(
            Page.volume.bunkoban == bunkoban,
            Page.chapter.number == chapter_number,
            Or(
                Page.chapter_cover == True,
                Page.content == True
            ),
            fetch_links=True
        )
        
        start = await request_pages.sort(+Page.number).first_or_none()
        end = await request_pages.sort(-Page.number).first_or_none()


        return {"status": status.HTTP_200_OK, "pages": pages, "page_range": [start.number, end.number]}
    except Exception as e:
        raise ServerProblem(detail=e)