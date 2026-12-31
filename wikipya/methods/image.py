from ..models import Image
from ..exceptions import NotFound


from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..clients import MediaWikiAbstract


async def image(
    self: "MediaWikiAbstract", titles: str, pithumbsize: int = 1000
) -> Image:
    is_file = titles.lower().startswith("file:")
    if is_file:
        _, json = await self.get(
            titles=titles, prop="imageinfo", iiprop="url|size", iiurlwidth=pithumbsize
        )
    else:
        _, json = await self.get(
            titles=titles,
            prop="pageimages",
            pilicense="any",
            pithumbsize=pithumbsize,
            piprop="thumbnail",
        )

    try:
        page = json["query"]["pages"][-1]
        if not is_file:
            return Image(**page["thumbnail"])

        info = page["imageinfo"][0]
        if "thumburl" in info:
            return Image(
                info["thumburl"], info.get("thumbwidth"), info.get("thumbheight")
            )
        return Image(info["url"], info.get("width"), info.get("height"))
    except (AttributeError, IndexError, KeyError) as e:
        raise NotFound("Not found image") from e
