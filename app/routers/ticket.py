from datetime import datetime

from fastapi import APIRouter, HTTPException
from sqlmodel import Session, func, select

from app.database import engine
from app.models.project import Project
from app.models.ticket import Ticket, TicketCreate, TicketUpdate

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)


def get_next_ticket_number(session: Session, project_id: int) -> int:
    statement = select(func.max(Ticket.ticket_number)).where(Ticket.project_id == project_id)
    current_max = session.exec(statement).one()
    return (current_max or 0) + 1


def require_project(session: Session, project_id: int) -> Project:
    project = session.get(Project, project_id)

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@router.get("/", response_model=list[Ticket])
def get_tickets(project_id: int | None = None):
    with Session(engine) as session:
        statement = select(Ticket)

        if project_id is not None:
            statement = statement.where(Ticket.project_id == project_id)

        return session.exec(statement).all()


@router.get("/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: int):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)

        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        return ticket


@router.post("/", response_model=Ticket, status_code=201)
def create_ticket(ticket: TicketCreate):
    with Session(engine) as session:
        require_project(session, ticket.project_id)

        db_ticket = Ticket(
            **ticket.model_dump(),
            ticket_number=get_next_ticket_number(session, ticket.project_id),
        )

        session.add(db_ticket)
        session.commit()
        session.refresh(db_ticket)

        return db_ticket


@router.put("/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: int, updated: TicketUpdate):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)

        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        changes = updated.model_dump(exclude_unset=True)

        if "project_id" in changes:
            require_project(session, changes["project_id"])

        for field, value in changes.items():
            setattr(ticket, field, value)

        ticket.updated_at = datetime.utcnow()

        session.add(ticket)
        session.commit()
        session.refresh(ticket)

        return ticket


@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: int):
    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)

        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        session.delete(ticket)
        session.commit()

        return {"message": "Ticket deleted"}
