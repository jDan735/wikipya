from ..exceptions import NotFound
from ..models.search import Search, SearchResult

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..clients import MediaWikiAbstract


async def search(
    self: "MediaWikiAbstract",
    query: str,
    limit: int = 1,
    prop: str = "snippet",
) -> list[SearchResult]:
    _, res = await self.get(
        list="search",
        srsearch=query,
        srlimit=limit,
        srprop=prop,
        type=Search,
    )

    if len(results := res.query.search) == 0:
        raise NotFound("Search can't find anything on your request")
    else:
        return results
