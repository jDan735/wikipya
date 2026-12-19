from msgspec import Struct, field


class Section(Struct):
    title: str = field(name="line")
    number: str
    index: int
    level: str
    from_title: str = field(name="fromtitle")
    bytes_offset: int = field(name="byteoffset")
