from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.message import MessageRole


class MessageBase(BaseModel):
    role: MessageRole
    content: str = Field(..., min_length=1)
    from_agent_id: Optional[str] = None


class MessageCreate(MessageBase):
    pass


class MessageResponse(MessageBase):
    id: str
    session_id: str
    created_at: datetime

    model_config = {"from_attributes": True}
