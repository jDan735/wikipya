from typing import Optional

from pydantic import BaseModel, Field

from .section import Section


class Page(BaseModel):
    title: str
    pageid: Optional[int] = None

    text: Optional[str]
    sections: Optional[list[Section]] = None

    tag_blocklist: Optional[list] = Field(None, repr=False)

    @property
    def parsed(self):
        from tghtml import TgHTML

        return TgHTML(self.text, self.tag_blocklist or []).parsed

    @property
    def fixed(self):
        print("Page.fixed is deprecated, please use .parsed!")
        return self.parsed

    @property
    def section_name(self):
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(self.text, "lxml")
        spans = soup.find_all("span")

        for span in spans:
            if span.text != "":
                return span.text

            elif not span["id"].startswith("."):
                return span["id"]

    def fetch_image(self):
        from selectolax.lexbor import LexborHTMLParser
        from .image import Image

        image = (
            LexborHTMLParser(self.text)
            .css_first("img")
            .attributes.get("srcset", "")
        )

        return Image(source=image.split(" ")[-2])
