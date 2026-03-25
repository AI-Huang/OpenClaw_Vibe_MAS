from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field
from app.models.agent import AgentStatus


class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    workspace: Optional[str] = None
    model: str = Field(default="gpt-4", max_length=100)
    api_base_url: Optional[str] = None
    api_key: Optional[str] = None


class AgentCreate(AgentBase):
    pass


class AgentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    workspace: Optional[str] = None
    model: Optional[str] = Field(None, max_length=100)
    api_base_url: Optional[str] = None
    api_key: Optional[str] = None
    status: Optional[AgentStatus] = None


class AgentResponse(AgentBase):
    id: str
    status: AgentStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
