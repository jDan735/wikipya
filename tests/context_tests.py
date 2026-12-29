from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from aiohttp import web
from aiohttp.test_utils import TestServer

from wikipya import Wikipya
from wikipya.clients import Wikipedia
from wikipya.models import MediawikiUrl, OpenSearchResult, Page


def session(wiki):
    return wiki.session if hasattr(wiki, "session") else wiki.client


def closed(client):
    return client.closed if hasattr(client, "closed") else client.is_closed


class ContextTests(IsolatedAsyncioTestCase):
    async def test_search_then_summary(self):
        async def search(request):
            return web.json_response({"query": {"search": [{"title": "Test"}]}})

        async def summary(request):
            return web.json_response({
                "title": "Test", "pageid": 1, "extract": "Example",
                "extract_html": "<p>Example</p>",
                "content_urls": {"desktop": {"page": "https://example.org/Test"}},
            })

        app = web.Application()
        app.router.add_get("/api.php", search)
        app.router.add_get("/api/rest_v1/page/summary/Test", summary)
        async with TestServer(app) as server:
            wiki = Wikipedia(MediawikiUrl(str(server.make_url("/api.php"))))
            original = session(wiki)
            async with wiki as client:
                self.assertIs(client, wiki)
                results = await client.search("Test")
                page = await client.summary(results[0].title)
                self.assertEqual(page.extract, "Example")
                self.assertIs(session(client), original)
                self.assertFalse(closed(original))
            self.assertTrue(closed(original))
            self.assertTrue(wiki.automatic_session_close)

    async def test_close_on_error_and_reopen(self):
        wiki = Wikipya(params={
            "automatic_session_open": False, "automatic_session_close": False,
        })
        with self.assertRaisesRegex(RuntimeError, "example"):
            async with wiki:
                original = session(wiki)
                self.assertFalse(closed(original))
                raise RuntimeError("example")

        self.assertTrue(closed(original))
        self.assertFalse(wiki.automatic_session_close)
        async with wiki:
            self.assertFalse(closed(session(wiki)))
        self.assertTrue(closed(session(wiki)))

    async def test_fetch_all_keeps_outer_session_open(self):
        async with Wikipya() as wiki:
            with (
                patch.object(Wikipedia, "check_page", return_value=(1, "Test")),
                patch.object(Wikipedia, "opensearch", return_value=[
                    OpenSearchResult("Test")
                ]),
                patch.object(Wikipedia, "page", return_value=Page(
                    title="Test", text=""
                )),
                patch.object(Wikipedia, "image", return_value=None),
            ):
                async with wiki:
                    await wiki.fetch_all("Test")
                    self.assertFalse(closed(session(wiki)))
                self.assertFalse(closed(session(wiki)))
        self.assertTrue(closed(session(wiki)))
