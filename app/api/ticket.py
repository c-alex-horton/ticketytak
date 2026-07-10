from fastapi import APIRouter, HTTPException
from sqlmodel import Session

from app.database import engine
from app.models.ticket import Ticket, TicketCreate, TicketUpdate, TicketWithWorklogs
from app.services import tickets as ticket_service

router = APIRouter(
    prefix="/api/tickets",
    tags=["Tickets"],
)


@router.get("/", response_model=list[Ticket])
def get_tickets(project_id: int | None = None):
    with Session(engine) as session:
        return ticket_service.get_tickets(session, project_id)


@router.get("/{ticket_id}", response_model=TicketWithWorklogs)
def get_ticket(ticket_id: int):
    with Session(engine) as session:
        ticket = ticket_service.get_ticket(session, ticket_id)

        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        return TicketWithWorklogs(
            **ticket.model_dump(),
            worklogs=ticket.worklogs,
        )


@router.post("/", response_model=Ticket, status_code=201)
def create_ticket(ticket: TicketCreate):
    with Session(engine) as session:
        if not ticket_service.project_exists(session, ticket.project_id):
            raise HTTPException(status_code=404, detail="Project not found")

        return ticket_service.create_ticket(session, ticket)


@router.put("/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: int, updated: TicketUpdate):
    with Session(engine) as session:
        ticket = ticket_service.get_ticket(session, ticket_id)

        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")

        changes = updated.model_dump(exclude_unset=True)
        if "project_id" in changes and not ticket_service.project_exists(
            session, changes["project_id"]
        ):
            raise HTTPException(status_code=404, detail="Project not found")

        return ticket_service.update_ticket(session, ticket_id, updated)


@router.delete("/{ticket_id}")
def delete_ticket(ticket_id: int):
    with Session(engine) as session:
        if not ticket_service.delete_ticket(session, ticket_id):
            raise HTTPException(status_code=404, detail="Ticket not found")

        return {"message": "Ticket deleted"}
