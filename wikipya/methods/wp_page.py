from typing import TYPE_CHECKING, Literal

from ..models import Page
from .lib import find_tag

if TYPE_CHECKING:
    from ..clients import MediaWikiAbstract


async def wp_page(
    self: "MediaWikiAbstract",
    query: str,
    section: Literal[0] = 0,
    to_section: Literal[0] = 0,
    prop: str = "text",
) -> Page:
    if section != 0 or to_section != 0:
        raise NotImplementedError(
            "Wikipedia's REST API does not support section retriewing"
        )

    _, res = await self.get_html(
        self.url.cleaned +
        f"/api/rest_v1/page/mobile-html/{query}"
    )

    return Page(title=find_tag("title", res), text=res,
                tag_blocklist=self.tag_blocklist)
