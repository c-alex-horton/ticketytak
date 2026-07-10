from sqlmodel import Session, select

from app.models.ticket import Ticket
from app.models.worklog import WorkLog, WorkLogCreate, WorkLogUpdate


def get_worklogs(session: Session, ticket_id: int | None = None) -> list[WorkLog]:
    statement = select(WorkLog)

    if ticket_id is not None:
        statement = statement.where(WorkLog.ticket_id == ticket_id)

    return session.exec(statement).all()


def get_worklog(session: Session, worklog_id: int) -> WorkLog | None:
    return session.get(WorkLog, worklog_id)


def ticket_exists(session: Session, ticket_id: int) -> bool:
    return session.get(Ticket, ticket_id) is not None


def create_worklog(session: Session, worklog: WorkLogCreate) -> WorkLog:
    db_worklog = WorkLog.model_validate(worklog)
    session.add(db_worklog)
    session.commit()
    session.refresh(db_worklog)

    return db_worklog


def update_worklog(
    session: Session,
    worklog_id: int,
    worklog_update: WorkLogUpdate,
) -> WorkLog | None:
    db_worklog = get_worklog(session, worklog_id)

    if db_worklog is None:
        return None

    for field, value in worklog_update.model_dump(exclude_unset=True).items():
        setattr(db_worklog, field, value)

    session.add(db_worklog)
    session.commit()
    session.refresh(db_worklog)

    return db_worklog


def delete_worklog(session: Session, worklog_id: int) -> bool:
    worklog = get_worklog(session, worklog_id)

    if worklog is None:
        return False

    session.delete(worklog)
    session.commit()

    return True
