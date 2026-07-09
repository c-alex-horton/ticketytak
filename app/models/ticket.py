from datetime import datetime
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship

from .enums import Priority, Status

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

    Worklogs: List["WorkLog"] = Relationship(back_populates="ticket")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)