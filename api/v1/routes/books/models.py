from pydantic import BaseModel, computed_field
from beanie import Document, Link
from beanie.odm.operators.update.array import Push
from typing import List, Optional
from enum import Enum
from dotenv import load_dotenv
import os
from api.v1.routes.filter.models import Character

load_dotenv()

URL = os.getenv('STORE_URL')


class BookType(str, Enum):
    art = "artbook"
    guide = "guidebook"

class BookPage(BaseModel):
    number: int
    link: str
    full_link: str | None = None
    double: bool = False
    full_illust: bool = False
    book_cover: bool = False
    chapter_cover: bool = False
    design_sheet: bool = False
    index: bool = False
    interview: bool = False

    @computed_field(return_type=str)
    def get_full_link(self):
        return f"{URL}{self.link}"


class BookSection(BaseModel):
    number: int
    title: str | None = None
    range: tuple[int, int] | None

class BookChapter(BaseModel):
    number: int
    title: str
    jpn: str | None = None
    range: tuple[int, int]
    sections: List[BookSection] = []

class PostBookSection(BaseModel):
    number: int
    title: str | None = None
    start: int
    end: int

class PostBookChapter(BaseModel):
    number: int
    title: str
    jpn: str | None = None
    start: int
    end: int
    sections: List[PostBookSection] = []

class BookPageUpdateFields(BaseModel):
    double: List[int] | None = None
    full_illust: List[int] | None = None
    book_cover: List[int] | None = None
    chapter_cover: List[int] | None = None
    design_sheet: List[int] | None = None
    index: List[int] | None = None
    interview: List[int] | None = None

    def get_filled_fields(self):
        return [field for field in type(self).model_fields if getattr(self, field) != [0]]

class Book(Document):
    type: BookType
    title: str
    short: str
    jpn: str
    publisher: str
    author: Optional[str] = None
    year: int
    chapters: List[BookChapter] | None = None
    pages: List[BookPage]

    class Settings:
        name = "books"

    @classmethod
    async def get_books(cls):
        books = await cls.find().sort("+year").aggregate([{
            "$project": {
                "_id": {"$toString": "$_id"},
                "short": 1,
                "jpn": 1,
                "publisher": 1,
                "year": 1,
                "title": 1,
                "type": 1,
                "cover": {
                    "$concat": [
                        URL,
                        { "$arrayElemAt": ["$pages.link", 0] }
                    ]
                },
                "samples": {
                    "$map": {
                        "input": {
                            "$concatArrays": [
                                {
                                    "$map": {
                                        "input": {
                                            "$slice": [
                                                {
                                                    "$sortArray": {
                                                        "input": {
                                                            "$map": {
                                                                "input": {
                                                                    "$range": [
                                                                        1,
                                                                        {"$size": "$pages"}
                                                                    ]
                                                                },
                                                                "as": "i",
                                                                "in": {
                                                                    "index": "$$i",
                                                                    "random": {"$rand": {}}
                                                                }
                                                            }
                                                        },
                                                        "sortBy": {"random": 1}
                                                    }
                                                },
                                                2
                                            ]
                                        },
                                        "as": "item",
                                        "in": {
                                            "$arrayElemAt": [
                                                "$pages",
                                                "$$item.index"
                                            ]
                                        }
                                    }
                                }
                            ]
                        },
                        "as": "page",
                        "in": {
                            "$concat": [
                                URL,
                                "$$page.link"
                            ]
                        }
                    }
                }
            }
        }]).to_list()
        return books

    async def update_pages(self, updated_fields, fields):
        for field in updated_fields:
            field_value = getattr(fields, field)
            await self.update(
                    {
                        "$set": {
                            f"pages.$[page].{field}": True
                        }
                    },
                    array_filters=[
                        {"page.number": {"$in": field_value}}
                    ],
                )
    async def update_chapter(self, data):
        new_chapter = BookChapter(**data)

        await self.upsert(
            Push(
                {
                    self.sections: new_chapter
                }
            )
        )
