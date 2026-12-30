from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from api_router import api_router
from routers.main_page_router import router as main_page_router

app = FastAPI(
    title='Турагентство "Кредитный рай"'
)

static_dir = Path("static")
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

app.include_router(api_router, tags=["TOURS"])
app.include_router(main_page_router, tags=["PAGES"])
