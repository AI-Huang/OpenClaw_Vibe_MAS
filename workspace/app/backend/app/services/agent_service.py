import uuid
from typing import Optional, List
from datetime import datetime, timezone
from sqlalchemy.orm import Session as DBSession
from app.models.agent import Agent, AgentStatus
from app.schemas.agent import AgentCreate, AgentUpdate


def get_agent(db: DBSession, agent_id: str) -> Optional[Agent]:
    return db.query(Agent).filter(Agent.id == agent_id).first()


def get_agents(db: DBSession, page: int = 1, size: int = 20):
    offset = (page - 1) * size
    total = db.query(Agent).count()
    items = db.query(Agent).offset(offset).limit(size).all()
    return total, items


def create_agent(db: DBSession, data: AgentCreate) -> Agent:
    agent = Agent(
        id=str(uuid.uuid4()),
        name=data.name,
        description=data.description,
        system_prompt=data.system_prompt,
        workspace=data.workspace,
        model=data.model,
        status=AgentStatus.idle,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


def update_agent(db: DBSession, agent: Agent, data: AgentUpdate) -> Agent:
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(agent, key, value)
    agent.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(agent)
    return agent


def delete_agent(db: DBSession, agent: Agent) -> None:
    db.delete(agent)
    db.commit()
