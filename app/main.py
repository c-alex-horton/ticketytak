from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles


from app.database import create_db_and_tables
from app.api.project import router as api_project_router
from app.api.ticket import router as ticket_router
from app.api.worklog import router as worklog_router
from app.web.dashboard import router as dashboard_router
from app.web.project import router as web_project_router
from app.web.ticket import router as web_ticket_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield
    # shutdown logic goes here later if needed

templates = Jinja2Templates(directory="app/templates")


app = FastAPI(lifespan=lifespan)


@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(dashboard_router)
app.include_router(web_project_router)
app.include_router(web_ticket_router)

app.include_router(api_project_router)
app.include_router(ticket_router)
app.include_router(worklog_router)
