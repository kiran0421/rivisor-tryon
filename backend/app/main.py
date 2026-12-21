from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .db import Base, engine
from .providers import get_provider
from .routers import merchant, shopper

Base.metadata.create_all(engine)

app = FastAPI(title="RIVISOR Virtual Try-On", version="0.1.0")
app.include_router(merchant.router)
app.include_router(shopper.router)

PREFIX = config.BASE_PATH.rstrip("/")


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "base_path": config.BASE_PATH, "ai": await get_provider().health()}


if PREFIX:
    @app.get(PREFIX, include_in_schema=False)
    def _slash():
        return RedirectResponse(config.BASE_PATH)

app.mount(f"{PREFIX}/media", StaticFiles(directory=config.MEDIA_DIR), name="media")

if config.FRONTEND_DIST.is_dir():
    app.mount(PREFIX or "/", StaticFiles(directory=config.FRONTEND_DIST, html=True), name="app")
else:
    @app.get(config.BASE_PATH, include_in_schema=False)
    def _no_build():
        return JSONResponse({"error": "frontend not built: run `npm run build` in frontend/"}, 503)
