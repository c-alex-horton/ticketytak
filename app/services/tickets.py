from datetime import datetime

from sqlalchemy.orm import selectinload
from sqlmodel import Session, func, select

from app.models.project import Project
from app.models.enums import Status
from app.models.ticket import Ticket, TicketCreate, TicketUpdate


def get_tickets(session: Session, project_id: int | None = None) -> list[Ticket]:
    statement = (
        select(Ticket)
        .where(Ticket.status != Status.archived)
        .options(selectinload(Ticket.project))
    )

    if project_id is not None:
        statement = statement.where(Ticket.project_id == project_id)

    return session.exec(statement).all()


def get_archived_tickets(session: Session) -> list[Ticket]:
    statement = (
        select(Ticket)
        .where(Ticket.status == Status.archived)
        .options(selectinload(Ticket.project))
    )
    return session.exec(statement).all()


def get_ticket(session: Session, ticket_id: int) -> Ticket | None:
    statement = (
        select(Ticket)
        .where(Ticket.id == ticket_id)
        .options(
            selectinload(Ticket.project),
            selectinload(Ticket.worklogs),
        )
    )
    return session.exec(statement).first()


def project_exists(session: Session, project_id: int) -> bool:
    return session.get(Project, project_id) is not None


def create_ticket(session: Session, ticket: TicketCreate) -> Ticket:
    statement = select(func.max(Ticket.ticket_number)).where(
        Ticket.project_id == ticket.project_id
    )
    current_max = session.exec(statement).one()
    db_ticket = Ticket(
        **ticket.model_dump(),
        ticket_number=(current_max or 0) + 1,
    )

    session.add(db_ticket)
    session.commit()
    session.refresh(db_ticket)

    return db_ticket


def update_ticket(
    session: Session,
    ticket_id: int,
    ticket_update: TicketUpdate,
) -> Ticket | None:
    db_ticket = get_ticket(session, ticket_id)

    if db_ticket is None:
        return None

    for field, value in ticket_update.model_dump(exclude_unset=True).items():
        setattr(db_ticket, field, value)

    db_ticket.updated_at = datetime.utcnow()
    session.add(db_ticket)
    session.commit()
    session.refresh(db_ticket)

    return db_ticket


def delete_ticket(session: Session, ticket_id: int) -> bool:
    ticket = get_ticket(session, ticket_id)

    if ticket is None:
        return False

    session.delete(ticket)
    session.commit()

    return True
