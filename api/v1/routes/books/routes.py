from fastapi import APIRouter, status, Cookie, Depends
from .models import Book, BookProjection, BookPage, CustomParams
from beanie import PydanticObjectId
from api.v1.routes.auth.decorators import auth_user
from fastapi_problem.error import ServerProblem
from fastapi_pagination import Page, paginate, set_page


router = APIRouter(prefix="/books", tags=["books"])

# list of books
@router.get("")
async def get_books():
    try:

        books = await Book.get_books()

        return {"status": status.HTTP_200_OK, "books": books}
    except Exception as e:
        raise ServerProblem(detail=e)

# book detail
@router.get("/{book_id}")
async def get_book(
    book_id: str
):
    try:
        book = await Book.find_one(Book.id == PydanticObjectId(book_id)).project(BookProjection)

        return {"status": status.HTTP_200_OK, "book": book}
    except Exception as e:
        raise ServerProblem(detail=e)

# book pages
@router.get("/{book_id}/pages")
async def get_book(
    book_id: str,
    page_params: CustomParams = Depends()
):
    try:
        set_page(Page[BookPage])

        book = await Book.get(book_id)
        paginated = paginate(book.pages, page_params)
        return {"status": status.HTTP_200_OK, "pages": paginated.items}
    except Exception as e:
        raise ServerProblem(detail=e)