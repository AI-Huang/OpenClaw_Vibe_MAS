import uuid
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from app.core.database import get_db
from app.schemas.message import MessageCreate, MessageResponse
from app.models.message import Message
from app.models.session import Session as SessionModel
from app.services.collab_service import collab_service
import asyncio

router = APIRouter(prefix="/api/sessions", tags=["messages"])


def _get_session_or_404(session_id: str, db: DBSession) -> SessionModel:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id!r} not found")
    return session


@router.get("/{session_id}/messages", response_model=List[MessageResponse])
def get_messages(session_id: str, db: DBSession = Depends(get_db)):
    _get_session_or_404(session_id, db)
    msgs = db.query(Message).filter(Message.session_id == session_id).order_by(Message.created_at).all()
    return msgs


@router.post("/{session_id}/messages", response_model=MessageResponse, status_code=201)
async def send_message(session_id: str, data: MessageCreate, db: DBSession = Depends(get_db)):
    session = _get_session_or_404(session_id, db)
    msg = Message(
        id=str(uuid.uuid4()),
        session_id=session_id,
        role=data.role,
        content=data.content,
        from_agent_id=data.from_agent_id,
        created_at=datetime.now(timezone.utc),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    # Broadcast to session subscribers
    await collab_service.broadcast_session(session_id, {
        "type": "message",
        "data": {
            "id": msg.id,
            "session_id": msg.session_id,
            "role": msg.role.value,
            "content": msg.content,
            "from_agent_id": msg.from_agent_id,
            "created_at": msg.created_at.isoformat(),
        }
    })
    return msg
