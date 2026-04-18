from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class NoteCreate(BaseModel):
    
    title: str
    context: str


class NoteResponse(BaseModel):
    
    id: int
    title: str
    context: str
    owner_id: int
    date_created: datetime
    date_updated: Optional[datetime]

    class Config:
        from_attributes = True


class NoteListResponse(BaseModel):

    total: int
    limit: int
    offset: int
    data: List[NoteResponse]

    
    class Config:
        from_attributes = True


class NoteUpdate(BaseModel):

    title: Optional[str] = None
    context: Optional[str] = None

