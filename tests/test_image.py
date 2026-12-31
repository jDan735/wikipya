from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock

from wikipya.exceptions import NotFound
from wikipya.methods import image
from wikipya.models import Image


class ImageTests(IsolatedAsyncioTestCase):
    async def test_file_thumbnail(self):
        info = {
            "url": "original.jpg", "width": 1200, "height": 800,
            "thumburl": "thumb.jpg", "thumbwidth": 300, "thumbheight": 200,
        }
        client = AsyncMock()
        client.get.return_value = None, {"query": {"pages": [{"imageinfo": [info]}]}}

        result = await image(client, "file:Example.jpg", pithumbsize=300)

        client.get.assert_awaited_once_with(
            titles="file:Example.jpg", prop="imageinfo", iiprop="url|size",
            iiurlwidth=300,
        )
        self.assertEqual(result, Image("thumb.jpg", 300, 200))

    async def test_file_without_thumbnail(self):
        info = {"url": "small.jpg", "width": 80, "height": 60}
        client = AsyncMock()
        client.get.return_value = None, {"query": {"pages": [{"imageinfo": [info]}]}}
        result = await image(client, "File:Small.jpg")
        self.assertEqual(result, Image("small.jpg", 80, 60))

    async def test_missing_file(self):
        client = AsyncMock()
        client.get.return_value = None, {"query": {"pages": [{"missing": True}]}}
        with self.assertRaises(NotFound):
            await image(client, "File:Missing.jpg")

    async def test_page_thumbnail(self):
        client = AsyncMock()
        page = {"thumbnail": {"source": "page.jpg", "width": 60, "height": 40}}
        client.get.return_value = None, {"query": {"pages": [page]}}
        self.assertEqual(await image(client, "Example"), Image("page.jpg", 60, 40))
        self.assertEqual(client.get.await_args.kwargs["prop"], "pageimages")
