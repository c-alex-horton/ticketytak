from datetime import datetime
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship

from .enums import Priority, Status
from .project import Project
from .worklog import WorkLog


class TicketCreate(SQLModel):
    project_id: int
    title: str
    description: Optional[str] = None
    priority: Priority = Field(default=Priority.medium)
    status: Status = Field(default=Status.open)
    category: Optional[str] = None


class TicketUpdate(SQLModel):
    project_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Priority] = None
    status: Optional[Status] = None
    category: Optional[str] = None


class Ticket(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="tickets")
    ticket_number: int
    
    title: str
    description: Optional[str] = None
    
    priority: Priority = Field(default=Priority.medium)
    status: Status = Field(default=Status.open)

    category: Optional[str] = None

    worklogs: List["WorkLog"] = Relationship()
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TicketWithWorklogs(SQLModel):
    id: Optional[int]
    project_id: int
    ticket_number: int
    title: str
    description: Optional[str] = None
    priority: Priority
    status: Status
    category: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    worklogs: List[WorkLog] = Field(default_factory=list)
