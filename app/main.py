import logging
import pathlib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

logging.basicConfig(level=logging.INFO)
from fastapi.staticfiles import StaticFiles
from app.api.routes import router

app = FastAPI(title="Punter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(router, prefix="/book-bet")
app.include_router(router, prefix="/slider")


@app.get("/book-bet", include_in_schema=False)
async def _redirect_book_bet():
    return RedirectResponse(url="/book-bet/", status_code=301)


# Slider UI (new punter/) — must be mounted before the root mount
_slider = pathlib.Path(__file__).parent.parent / "new punter"
if _slider.exists():
    app.mount("/book-bet", StaticFiles(directory=str(_slider), html=True), name="book-bet")
    app.mount("/slider", StaticFiles(directory=str(_slider), html=True), name="slider")

    @app.middleware("http")
    async def _no_cache_slider(request, call_next):
        # The slider's HTML and JS change often. A cached copy of an older app.js can
        # stop the page from rendering, so browsers must revalidate every time.
        response = await call_next(request)
        if request.url.path.startswith(("/slider", "/book-bet")) and "/api/" not in request.url.path:
            response.headers["Cache-Control"] = "no-cache"
        return response

# Serve the frontend — must be mounted last
_frontend = pathlib.Path(__file__).parent.parent / "frontend"
if _frontend.exists():
    app.mount("/", StaticFiles(directory=str(_frontend), html=True), name="static")
