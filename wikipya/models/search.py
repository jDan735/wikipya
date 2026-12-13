from msgspec import Struct, field
from pydantic import BaseModel, Field, RootModel
from typing import Optional

from .image import Image


class SearchResult(Struct, frozen=True):
    title: str
    snippet: Optional[str] = None
    size: Optional[int] = None
    page_id: Optional[int] = field(name="pageid", default=None)

class SearchEntries(Struct, frozen=True):
    search: list[SearchResult]

class Search(Struct, frozen=True):
    query: SearchEntries


class SearchResultWithDescripion(BaseModel):
    page_id: Optional[int] = Field(None, alias="pageid")
    title: str
    index: int
    thumbnail: Optional[Image] = None
    description: Optional[str] = None
    description_source: Optional[str] = Field(None, alias="descriptionsource")


SearchWithDescription = RootModel[list[SearchResultWithDescripion]]
