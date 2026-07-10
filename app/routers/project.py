from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select

from app.database import engine
from app.models.project import Project, ProjectCreate

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


@router.get("/", response_model=list[Project])
def get_projects():
    with Session(engine) as session:
        return session.exec(select(Project)).all()


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project


@router.post("/", response_model=Project, status_code=201)
def create_project(project: ProjectCreate):
    with Session(engine) as session:
        db_project = Project.model_validate(project)

        session.add(db_project)
        session.commit()
        session.refresh(db_project)

        return db_project


@router.put("/{project_id}", response_model=Project)
def update_project(project_id: int, updated: ProjectCreate):
    with Session(engine) as session:
        project = session.get(Project, project_id)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        project.name = updated.name
        project.prefix = updated.prefix
        project.description = updated.description

        session.add(project)
        session.commit()
        session.refresh(project)

        return project


@router.delete("/{project_id}")
def delete_project(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        session.delete(project)
        session.commit()

        return {"message": "Project deleted"}