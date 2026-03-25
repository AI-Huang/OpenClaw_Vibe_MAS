import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from app.core.database import get_db
from app.schemas.session import SessionCreate, SessionResponse
from app.models.session import Session as SessionModel, SessionStatus
from app.models.agent import Agent

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


def _get_or_404(session_id: str, db: DBSession) -> SessionModel:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id!r} not found")
    return session


@router.post("", response_model=SessionResponse, status_code=201)
def create_session(data: SessionCreate, db: DBSession = Depends(get_db)):
    # Validate agent exists
    agent = db.query(Agent).filter(Agent.id == data.agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent {data.agent_id!r} not found")
    session = SessionModel(
        id=str(uuid.uuid4()),
        agent_id=data.agent_id,
        title=data.title,
        status=SessionStatus.active,
        created_at=datetime.now(timezone.utc),
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: DBSession = Depends(get_db)):
    return _get_or_404(session_id, db)
