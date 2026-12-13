from msgspec import Struct
from typing import Optional


class Image(Struct, frozen=True):
    source: str
    width: Optional[int] = None
    height: Optional[int] = None

