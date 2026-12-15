from fastapi import APIRouter, status, Cookie
from .models import Book, BookPageUpdateFields, BookChapter
from api.v1.routes.auth.decorators import auth_user
from fastapi_problem.error import ServerProblem
from typing import Optional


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

        book = await Book.get(book_id)

        return {"status": status.HTTP_200_OK, "book": book}
    except Exception as e:
        raise ServerProblem(detail=e)

from typing import Annotated
from typing import List
from fastapi import Form

# book edit
@router.get("/{book_id}")
async def get_book(
    book_id: str,
    pages: Annotated[List[int], Form()]
):
    try:

        book = await Book.get(book_id)

        return {"status": status.HTTP_200_OK, "book": book}
    except Exception as e:
        raise ServerProblem(detail=e)

# update page data
@router.post("/{book_id}/pages/update")
async def update_pages(
    book_id: str,
    fields: BookPageUpdateFields
):
    try:
        book = await Book.get(book_id)

        updated_fields = fields.get_filled_fields()
        if len(updated_fields) > 0:
            await book.update_pages(updated_fields, fields)
            return {"status": status.HTTP_200_OK, "book": book}
    except Exception as e:
        raise ServerProblem(detail=e)

# create chapter data
@router.post("/{book_id}/update")
async def create_chapters(
    book_id: str,
    data: BookChapter
):
    try:
        book = await Book.get(book_id)
        await book.update_chapter(data.model_dump())
        
        return {"status": status.HTTP_200_OK}
    except Exception as e:
        raise ServerProblem(detail=e)