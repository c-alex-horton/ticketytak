from sqlmodel import Session, select

from app.models.project import Project, ProjectCreate, ProjectUpdate


def get_projects(session: Session) -> list[Project]:
    return session.exec(select(Project)).all()


def get_project(session: Session, project_id: int) -> Project | None:
    return session.get(Project, project_id)


def create_project(session: Session, project: ProjectCreate) -> Project:
    db_project = Project.model_validate(project)

    session.add(db_project)
    session.commit()
    session.refresh(db_project)

    return db_project


def update_project(
    session: Session,
    project_id: int,
    project_update: ProjectUpdate,
) -> Project | None:
    db_project = session.get(Project, project_id)

    if db_project is None:
        return None

    update_data = project_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_project, key, value)

    session.add(db_project)
    session.commit()
    session.refresh(db_project)

    return db_project


def delete_project(session: Session, project_id: int) -> bool:
    project = session.get(Project, project_id)

    if project is None:
        return False

    session.delete(project)
    session.commit()

    return True
