from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session

from app.database import get_session
from app.models.enums import Priority, Status
from app.models.ticket import TicketCreate, TicketUpdate
from app.services import projects as project_service
from app.services import tickets as ticket_service
from app.services import worklogs as worklog_service
from app.models.worklog import WorkLogCreate


router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)

templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def get_tickets(request: Request, session: Session = Depends(get_session)):
    tickets = ticket_service.get_tickets(session)

    return templates.TemplateResponse(
        request,
        "tickets.html",
        {"tickets": tickets},
    )


def new_ticket_context(session: Session, **extra):
    return {
        "projects": project_service.get_projects(session),
        "priorities": Priority,
        "statuses": Status,
        **extra,
    }


@router.get("/new")
def new_ticket(
    request: Request,
    project_id: int | None = None,
    session: Session = Depends(get_session),
):
    return templates.TemplateResponse(
        request,
        "new_ticket.html",
        new_ticket_context(
            session,
            form_data={"project_id": str(project_id) if project_id else ""},
        ),
    )


@router.get("/archived")
def get_archived_tickets(
    request: Request,
    session: Session = Depends(get_session),
):
    tickets = ticket_service.get_archived_tickets(session)

    return templates.TemplateResponse(
        request,
        "archived_tickets.html",
        {"tickets": tickets},
    )


@router.post("/new")
async def create_ticket(
    request: Request,
    session: Session = Depends(get_session),
):
    form = await request.form()
    form_data = {key: str(value) for key, value in form.items()}
    title = form_data.get("title", "").strip()

    try:
        project_id = int(form_data.get("project_id", ""))
        priority = Priority[form_data.get("priority", "")]
        ticket_status = Status[form_data.get("status", "")]
    except (KeyError, ValueError):
        error = "Choose a valid project, priority, and status."
    else:
        if not title:
            error = "Title is required."
        elif not ticket_service.project_exists(session, project_id):
            error = "The selected project does not exist."
        else:
            ticket = ticket_service.create_ticket(
                session,
                TicketCreate(
                    project_id=project_id,
                    title=title,
                    description=form_data.get("description", "").strip() or None,
                    priority=priority,
                    status=ticket_status,
                    category=form_data.get("category", "").strip() or None,
                ),
            )
            return RedirectResponse(
                url=f"/tickets/{ticket.id}",
                status_code=status.HTTP_303_SEE_OTHER,
            )

    return templates.TemplateResponse(
        request,
        "new_ticket.html",
        new_ticket_context(session, form_data=form_data, error=error),
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )


@router.get("/{ticket_id}")
def get_ticket(
    request: Request,
    ticket_id: int,
    session: Session = Depends(get_session),
):
    ticket = ticket_service.get_ticket(session, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    response = templates.TemplateResponse(
        request,
        "ticket.html",
        {
            "ticket": ticket,
            "priorities": Priority,
            "statuses": Status,
        },
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@router.post("/{ticket_id}")
async def update_ticket(
    request: Request,
    ticket_id: int,
    session: Session = Depends(get_session),
):
    ticket = ticket_service.get_ticket(session, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    form = await request.form()

    try:
        updated = TicketUpdate(
            status=Status[str(form.get("status"))],
            priority=Priority[str(form.get("priority"))],
        )
    except KeyError as error:
        raise HTTPException(status_code=422, detail="Invalid ticket status or priority") from error

    ticket_service.update_ticket(session, ticket_id, updated)

    return RedirectResponse(
        url=f"/tickets/{ticket_id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/{ticket_id}/worklogs")
async def create_worklog(
    request: Request,
    ticket_id: int,
    session: Session = Depends(get_session),
):
    ticket = ticket_service.get_ticket(session, ticket_id)

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    form = await request.form()
    text = str(form.get("text", "")).strip()

    if text:
        worklog_service.create_worklog(
            session,
            WorkLogCreate(ticket_id=ticket_id, text=text),
        )

    return RedirectResponse(
        url=f"/tickets/{ticket_id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )
