from msgspec import Struct, field, json
from ..models import SearchWithDescription, SearchResultWithDescription
from ..exceptions import NotFound

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..clients import MediaWikiAbstract


async def search_with_description(
    self: "MediaWikiAbstract", query: str, limit: int = -1, pithumbsize: int = 200
) -> list[SearchResultWithDescription]:
    _, res = await self.get(
        generator="prefixsearch",
        prop="pageprops|pageimages|description",
        redirects="",
        ppprop="displaytitle",
        piprop="thumbnail",
        pithumbsize=pithumbsize,
        plimit=limit,
        gpssearch=query,
        gpsnamespace=0,
        gpslimit=limit,
        type=SearchWithDescription,
    )

    results = sorted(res.query.pages, key=lambda x: x.index)

    if len(results) == 0:
        raise NotFound("Search can't find anything on your request")
    else:
        return results
