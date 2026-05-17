import asyncio
import socket
from aiohttp import web

from aegis.config.settings import Settings
from aegis.crawler.crawler import AsyncCrawler
from aegis.crawler.scope import Scope


async def index(request: web.Request) -> web.Response:
    return web.Response(text="<title>Home</title><a href='/next?x=1'>next</a>", content_type="text/html")


async def next_page(request: web.Request) -> web.Response:
    return web.Response(text="<title>Next</title>", content_type="text/html")


async def _run_crawler_case() -> None:
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/next", next_page)
    runner = web.AppRunner(app)
    await runner.setup()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    site = web.TCPSite(runner, "127.0.0.1", port)
    await site.start()
    try:
        url = f"http://127.0.0.1:{port}/"
        settings = Settings(concurrency=2, rate_limit_per_second=20, max_depth=1, max_pages=5, respect_robots_txt=False)
        pages = await AsyncCrawler(settings, Scope.from_target(url)).crawl(url)
        assert {page.title for page in pages} >= {"Home", "Next"}
    finally:
        await runner.cleanup()


def test_crawler_follows_in_scope_links() -> None:
    asyncio.run(_run_crawler_case())
