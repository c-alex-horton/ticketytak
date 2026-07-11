from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse
from sqlmodel import Session

from fastapi.templating import Jinja2Templates

from app.database import get_session
from app.models.project import Project, ProjectCreate
from app.services import projects as project_service
from app.services import tickets as ticket_service


router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)

templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def get_projects(request: Request, session: Session = Depends(get_session)):
    projects = project_service.get_projects(session)

    return templates.TemplateResponse(
        request,
        "projects.html",
        {"projects": projects},
    )


@router.get("/new")
def new_project(request: Request):
    return templates.TemplateResponse(
        request,
        "new_project.html",
        {"form_data": {}},
    )


@router.post("/new")
async def create_project(
    request: Request,
    session: Session = Depends(get_session),
):
    form = await request.form()
    form_data = {key: str(value) for key, value in form.items()}
    name = form_data.get("name", "").strip()
    prefix = form_data.get("prefix", "").strip().upper()
    form_data["prefix"] = prefix

    if not name:
        error = "Project name is required."
    elif not prefix:
        error = "Project prefix is required."
    else:
        project = project_service.create_project(
            session,
            ProjectCreate(
                name=name,
                prefix=prefix,
                description=form_data.get("description", "").strip() or None,
            ),
        )
        return RedirectResponse(
            url=f"/projects/{project.id}",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    return templates.TemplateResponse(
        request,
        "new_project.html",
        {"form_data": form_data, "error": error},
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )


@router.get("/{project_id}")
def get_project(request: Request, project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)

    return templates.TemplateResponse(
        request,
        "project.html",
        {
            "project": project,
            "tickets": ticket_service.get_tickets(session, project_id),
        }
    )
