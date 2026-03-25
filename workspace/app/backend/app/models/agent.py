import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Enum, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base


class AgentStatus(str, enum.Enum):
    idle = "idle"
    running = "running"
    error = "error"


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    system_prompt = Column(Text, nullable=True)
    workspace = Column(String(512), nullable=True)
    model = Column(String(100), nullable=False, default="gpt-4")
    api_base_url = Column(String(512), nullable=True)
    api_key = Column(String(512), nullable=True)
    status = Column(Enum(AgentStatus), nullable=False, default=AgentStatus.idle)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    sessions = relationship("Session", back_populates="agent", cascade="all, delete-orphan")
