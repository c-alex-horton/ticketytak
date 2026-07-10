from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import create_db_and_tables
from app.routers.project import router as project_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield
    # shutdown logic goes here later if needed


app = FastAPI(lifespan=lifespan)

app.include_router(project_router)