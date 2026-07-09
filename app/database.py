from sqlmodel import SQLModel, Session, create_engine

from app.models.project import Project
from app.models.ticket import Ticket
from app.models.worklog import WorkLog

DATABASE_URL = "sqlite:///data/tickets.db"

engine = create_engine(
    DATABASE_URL,
    echo=True,
)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session