from typing import TYPE_CHECKING, Literal

from ..models import Page
from .lib import find_tag

if TYPE_CHECKING:
    from ..clients import MediaWikiAbstract


async def wp_page(
    self: "MediaWikiAbstract",
    query: str,
    section: int = 0,
    to_section: int = 0,
    prop: Literal["text"] = "text",
) -> Page:
    if not self.HTML_CACHE:
        _, self.HTML_CACHE = (
            await self.get_html(f"/api/rest_v1/page/mobile-html/{query}")
        )

    try:
        from selectolax.lexbor import LexborHTMLParser

        soup = LexborHTMLParser(self.HTML_CACHE)
        section = soup.css("section")[section].html
    except ImportError:
        print("Selectolax isn't installed, default to all page")
        section = self.HTML_CACHE

    return Page(title=find_tag("title", self.HTML_CACHE), text=section,
                tag_blocklist=self.tag_blocklist)
