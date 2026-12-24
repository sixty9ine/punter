from __future__ import annotations
import random
import time
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from app.config import settings

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


class BrowserManager:
    """Async Playwright manager. Use as 'async with BrowserManager() as bm:'."""

    def __init__(self) -> None:
        self._playwright = None
        self._browser: Browser | None = None

    async def __aenter__(self) -> "BrowserManager":
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=settings.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
                "--no-sandbox",
                "--disable-setuid-sandbox",
            ],
        )
        return self

    async def __aexit__(self, *_) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def new_page(self) -> Page:
        context: BrowserContext = await self._browser.new_context(
            user_agent=_USER_AGENT,
            viewport={"width": 1280, "height": 800},
            locale="en-NG",
            timezone_id="Africa/Lagos",
            extra_http_headers={
                "Accept-Language": "en-NG,en;q=0.9,en-US;q=0.8",
            },
        )
        page = await context.new_page()

        try:
            from playwright_stealth import stealth_async  # type: ignore
            await stealth_async(page)
        except ImportError:
            pass

        return page

    @staticmethod
    def human_delay(min_ms: int = 500, max_ms: int = 1500) -> None:
        time.sleep(random.randint(min_ms, max_ms) / 1000)
