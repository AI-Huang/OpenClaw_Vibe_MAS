from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session as DBSession
from typing import List
from app.core.database import get_db
from app.schemas.agent import AgentCreate, AgentUpdate, AgentResponse
from app.schemas import PaginatedResponse
from app.schemas.session import SessionResponse
from app.services import agent_service
from app.models.session import Session as SessionModel

router = APIRouter(prefix="/api/agents", tags=["agents"])


def _get_or_404(agent_id: str, db: DBSession):
    agent = agent_service.get_agent(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent {agent_id!r} not found")
    return agent


@router.get("", response_model=PaginatedResponse[AgentResponse])
def list_agents(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: DBSession = Depends(get_db),
):
    total, items = agent_service.get_agents(db, page=page, size=size)
    return PaginatedResponse(total=total, page=page, size=size, items=items)


@router.post("", response_model=AgentResponse, status_code=201)
def create_agent(data: AgentCreate, db: DBSession = Depends(get_db)):
    return agent_service.create_agent(db, data)


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(agent_id: str, db: DBSession = Depends(get_db)):
    return _get_or_404(agent_id, db)


@router.put("/{agent_id}", response_model=AgentResponse)
def update_agent(agent_id: str, data: AgentUpdate, db: DBSession = Depends(get_db)):
    agent = _get_or_404(agent_id, db)
    return agent_service.update_agent(db, agent, data)


@router.delete("/{agent_id}", status_code=204)
def delete_agent(agent_id: str, db: DBSession = Depends(get_db)):
    agent = _get_or_404(agent_id, db)
    agent_service.delete_agent(db, agent)


@router.get("/{agent_id}/sessions", response_model=List[SessionResponse])
def get_agent_sessions(agent_id: str, db: DBSession = Depends(get_db)):
    _get_or_404(agent_id, db)
    sessions = db.query(SessionModel).filter(SessionModel.agent_id == agent_id).all()
    return sessions
