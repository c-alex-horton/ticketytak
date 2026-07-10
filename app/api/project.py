from fastapi import APIRouter, HTTPException
from sqlmodel import Session

from app.database import engine
from app.models.project import Project, ProjectCreate, ProjectUpdate
from app.services import projects as project_service

router = APIRouter(
    prefix="/api/projects",
    tags=["Projects"],
)


@router.get("/", response_model=list[Project])
def get_projects():
    with Session(engine) as session:
        return project_service.get_projects(session)


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: int):
    with Session(engine) as session:
        project = project_service.get_project(session, project_id)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project


@router.post("/", response_model=Project, status_code=201)
def create_project(project: ProjectCreate):
    with Session(engine) as session:
        return project_service.create_project(session, project)


@router.put("/{project_id}", response_model=Project)
def update_project(project_id: int, updated: ProjectUpdate):
    with Session(engine) as session:
        project = project_service.update_project(session, project_id, updated)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project


@router.delete("/{project_id}")
def delete_project(project_id: int):
    with Session(engine) as session:
        deleted = project_service.delete_project(session, project_id)

        if not deleted:
            raise HTTPException(status_code=404, detail="Project not found")

        return {"message": "Project deleted"}
