from functools import cached_property
from typing import Optional

from msgspec import Struct, field
from .image import Image

Redirect = str


def to_key(x: str) -> str:
    return x.title().replace(" ", "_")


class Suggestion(Struct, frozen=True, kw_only=True):
    page_id: int = field(name="pageid")
    image: Optional[Image] = None

    key_: Optional[str] = field(default=None)
    title: str

    description: Optional[str] = None

    @cached_property
    def key(self) -> str:
        if self.key_:
            return self.key_

        return to_key(self.title)


QuickSearchResults = list[Suggestion]
