from __future__ import annotations

try:
    import httpx

    http_client = "httpx"
except ModuleNotFoundError:
    import aiohttp

    http_client = "aiohttp"

from typing import Any, Optional
from msgspec import Struct, field

from .models import MediawikiUrl
from .constants import TAG_BLOCKLIST, DEFAULT_PARAMS
from .exceptions import ParseError

from msgspec import DecodeError, json

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (iPad; CPU OS 12_2 like Mac OS X) AppleWebKit/605.1.15"
        " (KHTML, like Gecko) Mobile/15E148"
    ),
    "Accept-Encoding": "gzip",
}


class HttpxClient(Struct):
    url: MediawikiUrl
    timeout: Optional[int] = 5

    tag_blocklist: tuple[str, ...] = field(default=TAG_BLOCKLIST)
    default_params: dict[str, str | int] = field(
        default_factory=lambda: DEFAULT_PARAMS)

    client: Any | None = None
    automatic_session_open: bool = True
    automatic_session_close: bool = True

    fetch_image_from_page: bool = False

    def __post_init__(self) -> None:
        if self.automatic_session_open:
            self.open()

    def open(self) -> None:
        self.client = httpx.AsyncClient(
            timeout=self.timeout,
            headers=HEADERS,
            http2=True,
        )

    def _is_closed(self) -> bool:
        return self.client is None or self.client.is_closed

    async def get(
        self, url: Optional[str] = None, type: Any = Any, **params: Any
    ) -> tuple[httpx.Response, Any]:
        if url and not url.startswith("http"):
            url = self.url.cleaned + url

        res: httpx.Response = await self.client.get(
            str(url or self.url),
            params={**self.default_params, **params},
            follow_redirects=True,
        )

        try:
            _: Any = json.decode(res.text, type=type)
        except DecodeError:
            raise ValueError("Broken input (not json?)\n" + res.text)

        if isinstance(_, dict) and (error := _.get("error")):
            raise ParseError(f"{error['code']}: {error['info']}")

        return res, _

    async def close(self) -> None:
        if not self._is_closed():
            await self.client.aclose()

    async def get_html(self, url: Optional[str] = None, **params: Any):
        return await self.client.get(
            str(url or self.url), params=params, follow_redirects=True
        )


class AiohttpClient(Struct):
    url: MediawikiUrl
    timeout: Optional[int] = 5

    tag_blocklist: tuple[str, ...] = field(default=TAG_BLOCKLIST)
    default_params: dict[str, str | int] = field(
        default_factory=lambda: DEFAULT_PARAMS)

    session: Optional[Any] = None
    automatic_session_open: bool = True
    automatic_session_close: bool = True

    fetch_image_from_page: bool = False

    def __post_init__(self) -> None:
        if self.automatic_session_open:
            self.open()

    def open(self) -> None:
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(self.timeout),
            headers=HEADERS,
        )

    def _is_closed(self) -> bool:
        return self.session is None or self.session.closed

    async def get(
        self,
        url: Optional[str] = None,
        close_me: bool = True,
        type: Any = Any,
        raw: bool = False,
        **params: Any
    ) -> tuple[aiohttp.Response, Any]:
        if url and not url.startswith("http"):
            url = self.url.cleaned + url

        res: aiohttp.Response = await self.session.get(
            str(url or self.url),
            params={**self.default_params, **params},
            allow_redirects=True,
        )

        text = await res.text()

        try:
            _: Any = json.decode(text, type=type)
        except DecodeError:
            try:
                _ = json.decode(text)
            except Exception:
                raise ValueError(text)

        if not raw and isinstance(_, dict) and (error := _.get("error")):
            raise ParseError(f"{error['code']}: {error['info']}")

        if self.automatic_session_close:
            await self.session.close()

        return res, _

    async def close(self):
        await self.session.close()

    async def get_html(
        self, url: Optional[str] = None, close_me: bool = True, **params: Any
    ) -> tuple[aiohttp.Response, Any]:
        if url and not url.startswith("http"):
            url = self.url.cleaned + url

        res: aiohttp.Response = await self.session.get(
            str(url or self.url),
            params={**self.default_params, **params},
            allow_redirects=True,
        )

        _: Any = await res.text()

        if self.automatic_session_close:
            await self.session.close()

        return res, _


class BaseClient(HttpxClient if http_client == "httpx" else AiohttpClient, dict=True):
    # Keep context state out of the public msgspec fields.
    _context_depth = 0

    async def __aenter__(self):
        if self._context_depth == 0:
            if self._is_closed():
                self.open()
            self._previous_auto_close = self.automatic_session_close
            self.automatic_session_close = False
        self._context_depth += 1
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        self._context_depth -= 1
        if self._context_depth == 0:
            self.automatic_session_close = self._previous_auto_close
            await self.close()


class MediaWiki(BaseClient):
    from .methods import (
        fetch_all,
        check_page,
        get_page_name,
        image,
        opensearch,
        page,
        search,
        sections,
        search_with_description,
    )


class Wikipedia(MediaWiki):
    from .methods import wp_summary as summary
    from .methods import wp_search
    from .methods import wp_page as page


class Fandom(MediaWiki):
    from .methods import (
        fandom_search,
        fandom_facade_search as search,
    )


class MediaWikiAbstract(BaseClient):
    from .methods import (
        fetch_all,
        get_page_name,
        image,
        opensearch,
        page,
        search,
        search as legacy_search,
        wp_summary as summary,
        sections,
        search_with_description,
        fandom_search,
    )
