from fastapi import APIRouter, HTTPException
from sqlmodel import Session

from app.database import engine
from app.models.worklog import WorkLog, WorkLogCreate, WorkLogUpdate
from app.services import worklogs as worklog_service

router = APIRouter(
    prefix="/api/worklogs",
    tags=["WorkLogs"],
)


@router.get("/", response_model=list[WorkLog])
def get_worklogs(ticket_id: int | None = None):
    with Session(engine) as session:
        return worklog_service.get_worklogs(session, ticket_id)


@router.get("/{worklog_id}", response_model=WorkLog)
def get_worklog(worklog_id: int):
    with Session(engine) as session:
        worklog = worklog_service.get_worklog(session, worklog_id)

        if not worklog:
            raise HTTPException(status_code=404, detail="WorkLog not found")

        return worklog


@router.post("/", response_model=WorkLog, status_code=201)
def create_worklog(worklog: WorkLogCreate):
    with Session(engine) as session:
        if not worklog_service.ticket_exists(session, worklog.ticket_id):
            raise HTTPException(status_code=404, detail="Ticket not found")

        return worklog_service.create_worklog(session, worklog)


@router.put("/{worklog_id}", response_model=WorkLog)
def update_worklog(worklog_id: int, updated: WorkLogUpdate):
    with Session(engine) as session:
        worklog = worklog_service.get_worklog(session, worklog_id)

        if not worklog:
            raise HTTPException(status_code=404, detail="WorkLog not found")

        changes = updated.model_dump(exclude_unset=True)
        if "ticket_id" in changes and not worklog_service.ticket_exists(
            session, changes["ticket_id"]
        ):
            raise HTTPException(status_code=404, detail="Ticket not found")

        return worklog_service.update_worklog(session, worklog_id, updated)


@router.delete("/{worklog_id}")
def delete_worklog(worklog_id: int):
    with Session(engine) as session:
        if not worklog_service.delete_worklog(session, worklog_id):
            raise HTTPException(status_code=404, detail="WorkLog not found")

        return {"message": "WorkLog deleted"}
