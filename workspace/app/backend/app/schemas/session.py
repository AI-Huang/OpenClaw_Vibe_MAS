from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.session import SessionStatus


class SessionBase(BaseModel):
    agent_id: str
    title: str = Field(default="New Session", max_length=255)


class SessionCreate(SessionBase):
    pass


class SessionUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    status: Optional[SessionStatus] = None


class SessionResponse(SessionBase):
    id: str
    status: SessionStatus
    created_at: datetime

    model_config = {"from_attributes": True}
