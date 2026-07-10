from datetime import datetime
from typing import Optional, List

from sqlmodel import SQLModel, Field, Relationship

class ProjectCreate(SQLModel):
    name: str
    prefix: str
    description: Optional[str] = None


class ProjectUpdate(SQLModel):
    name: Optional[str] = None
    prefix: Optional[str] = None
    description: Optional[str] = None

class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    prefix: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    tickets: List["Ticket"] = Relationship(back_populates="project")
