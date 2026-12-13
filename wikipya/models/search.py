from msgspec import Struct, field
from typing import Optional

from .image import Image


# ====== Search ======
class SearchResult(Struct, frozen=True):
    title: str
    snippet: Optional[str] = None
    size: Optional[int] = None
    page_id: Optional[int] = field(name="pageid", default=None)


class SearchEntries(Struct, frozen=True):
    search: list[SearchResult]


class Search(Struct, frozen=True):
    query: SearchEntries


# ====== Search with description ======
class SearchResultWithDescription(Struct, frozen=True, kw_only=True):
    page_id: Optional[int] = field(name="pageid", default=None)
    title: str
    index: int
    thumbnail: Optional[Image] = None
    description: Optional[str] = None
    description_source: Optional[str] = field(
        name="descriptionsource", default=None
    )


class QueryPages(Struct, frozen=True):
    pages: list[SearchResultWithDescription]


class SearchWithDescription(Struct, frozen=True):
    query: QueryPages
