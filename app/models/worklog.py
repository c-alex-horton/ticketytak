from datetime import datetime
from typing import Optional, List

from sqlmodel import SQLModel, Field


class WorkLogCreate(SQLModel):
    ticket_id: int
    text: str


class WorkLogUpdate(SQLModel):
    ticket_id: Optional[int] = None
    text: Optional[str] = None


class WorkLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ticket_id: int = Field(foreign_key="ticket.id")
    
    text: str
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
