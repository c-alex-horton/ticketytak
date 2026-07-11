from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from sqlalchemy.orm import selectinload

from app.database import get_session
from app.models.project import Project
from app.models.enums import Status
from app.models.ticket import Ticket

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def dashboard(request: Request, session: Session = Depends(get_session)):
    projects = session.exec(select(Project)).all()
    latest_tickets = session.exec(
        select(Ticket)
        .where(Ticket.status != Status.archived)
        .options(selectinload(Ticket.project))
        .order_by(Ticket.created_at.desc())
        .limit(5)
    ).all()

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "projects": projects,
            "latest_tickets": latest_tickets,
        },
    )
