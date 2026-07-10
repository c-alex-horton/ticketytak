from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select

from app.database import engine
from app.models.ticket import Ticket
from app.models.worklog import WorkLog, WorkLogCreate, WorkLogUpdate

router = APIRouter(
    prefix="/worklogs",
    tags=["WorkLogs"],
)


def require_ticket(session: Session, ticket_id: int) -> Ticket:
    ticket = session.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket


@router.get("/", response_model=list[WorkLog])
def get_worklogs(ticket_id: int | None = None):
    with Session(engine) as session:
        statement = select(WorkLog)

        if ticket_id is not None:
            statement = statement.where(WorkLog.ticket_id == ticket_id)

        return session.exec(statement).all()


@router.get("/{worklog_id}", response_model=WorkLog)
def get_worklog(worklog_id: int):
    with Session(engine) as session:
        worklog = session.get(WorkLog, worklog_id)

        if not worklog:
            raise HTTPException(status_code=404, detail="WorkLog not found")

        return worklog


@router.post("/", response_model=WorkLog, status_code=201)
def create_worklog(worklog: WorkLogCreate):
    with Session(engine) as session:
        require_ticket(session, worklog.ticket_id)

        db_worklog = WorkLog.model_validate(worklog)

        session.add(db_worklog)
        session.commit()
        session.refresh(db_worklog)

        return db_worklog


@router.put("/{worklog_id}", response_model=WorkLog)
def update_worklog(worklog_id: int, updated: WorkLogUpdate):
    with Session(engine) as session:
        worklog = session.get(WorkLog, worklog_id)

        if not worklog:
            raise HTTPException(status_code=404, detail="WorkLog not found")

        changes = updated.model_dump(exclude_unset=True)

        if "ticket_id" in changes:
            require_ticket(session, changes["ticket_id"])

        for field, value in changes.items():
            setattr(worklog, field, value)

        session.add(worklog)
        session.commit()
        session.refresh(worklog)

        return worklog


@router.delete("/{worklog_id}")
def delete_worklog(worklog_id: int):
    with Session(engine) as session:
        worklog = session.get(WorkLog, worklog_id)

        if not worklog:
            raise HTTPException(status_code=404, detail="WorkLog not found")

        session.delete(worklog)
        session.commit()

        return {"message": "WorkLog deleted"}
