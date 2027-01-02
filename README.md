<div align="center">
  <h1>📚 wikipya</h1>
  <h3>A simple async python library for search pages and images in wikis</h3>
</div><br>

## 🛠 Usage

Use `async with` to share one HTTP session across requests. The client closes
the session when you leave the block, even if a request raises an exception.

```python
import asyncio

from wikipya import Wikipya


async def main():
    async with Wikipya(lang="en") as wiki:
        results = await wiki.search("CMake")
        summary = await wiki.summary(results[0].title)
        print(summary.extract)


asyncio.run(main())
```

Inside the block you can also use `await wiki.opensearch("CMake")`, fetch a
page by title or ID with `await wiki.page("CMake")` or `await wiki.page(800543)`,
and look up an image with `await wiki.image("CMake")`.

## 🎉 Features
- Full async
- Support of other instances of MediaWiki
- Support cleaning of HTML with TgHTML
- Uses models by [pydantic](https://github.com/samuelcolvin/pydantic)

## 🚀 Install
To install, run this code:
```
pip install wikipya
```
