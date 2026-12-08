from pydantic import BaseModel, computed_field
from beanie import Document, Link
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
    full_page: bool = False
    volume_cover: bool = False
    chapter_cover: bool = False
    design_sheet: bool = False

    @computed_field(return_type=str)
    def get_full_link(self):
        return f"{URL}{self.link}"

class SectionCharacter(BaseModel):
    order: int
    character: Link[Character]
    range: tuple[int, int]

class BookSection(BaseModel):
    order: int
    title: str | None = None
    range: tuple[int, int] | None
    characters: List[SectionCharacter] | None = None

class BookChapter(BaseModel):
    order: int
    title: str
    jpn: str | None = None
    range: tuple[int, int]
    sections: List[BookSection]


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