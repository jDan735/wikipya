import os
from unittest import IsolatedAsyncioTestCase

from tests.clients import clients, Params

from wikipya import Wikipya
from parameterized import parameterized


IGNORE_WIKIPEDIA = os.environ.get("DONT_IGNORE_WIKIPEDIA", "0") != "1"
WIKIPEDIA = (
    dict(input=[clients[0]])
    if not IGNORE_WIKIPEDIA else
    dict(input=[], skip_on_empty=True)
)

if IGNORE_WIKIPEDIA:
    clients = clients[1:]


class Test(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        for client in clients:
            client[0].open()

    async def asyncTearDown(self):
        for client in clients:
            await client[0].close()

    @parameterized.expand(clients)
    def test_https(self, client: Wikipya, params: Params):
        """Check HTTPS usage instead of HTTP. Ignore with ALLOW_HTTP"""
        is_https_used = client.url.base_url.startswith("https://")
        assert params.allow_http or is_https_used

    @parameterized.expand(clients)
    async def test_search(self, client: Wikipya, params: Params):
        results = await client.search(
            params.search_query,
            limit=params.search_limit,
        )
        assert len(results) == params.search_limit

    @parameterized.expand([clients[1 - IGNORE_WIKIPEDIA]])
    async def test_search_with_description(self, client: Wikipya, params: Params):
        results = await client.search_with_description(
            "марипоза", limit=params.search_limit
        )

        assert results[0].title == "Военная база Марипоза"
        assert len(results) == params.search_limit

    @parameterized.expand(clients)
    async def test_opensearch(self, client: Wikipya, params: Params):
        results = await client.opensearch(params.search_query, params.search_limit)
        assert len(results) == params.search_limit

    @parameterized.expand(**WIKIPEDIA)
    async def test_get_page_name(self, client: Wikipya, params: Params):
        name = await client.get_page_name(8000432)
        assert name == "Патрик Тёрнер"

    @parameterized.expand(**WIKIPEDIA)
    async def test_page(self, client: Wikipya, params: Params):
        page = await client.page("Патрик Тёрнер")
        assert page.title == "Тёрнер, Патрик"

    @parameterized.expand(**WIKIPEDIA)
    async def test_summary(self, client: Wikipya, params: Params):
        await client.summary("Патрик Тёрнер")

    @parameterized.expand(clients)
    async def test_image(self, client: Wikipya, params: Params):
        if params.image_query is None:
            return

        image = await client.image(params.image_query)

        if params.check_image_res:
            assert image.width > 0
            assert image.height > 0

    @parameterized.expand(clients)
    async def test_check_page(self, client: Wikipya, params: Params):
        page_id, title = await client.check_page(params.search_query)
        assert page_id == params.search_query_id

    @parameterized.expand([clients[1 - IGNORE_WIKIPEDIA]])
    async def test_fetch_all(self, client: Wikipya, params: Params):
        await client.fetch_all("Марипоза")

    @parameterized.expand([clients[4 - IGNORE_WIKIPEDIA]])
    async def test_inline_image_fetch(self, client: Wikipya, params: Params):
        page = await client.page("blood")
        image = page.fetch_image()

        self.assertEqual(
            image.source,
            "/images/thumb/2/2c/Blood_artwork.jpg/440px-Blood_artwork.jpg"
        )
