import uuid
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from app.core.database import get_db
from app.models.message import Message, MessageRole
from app.models.session import Session as SessionModel
from app.models.agent import Agent
from app.schemas.message import MessageCreate, MessageResponse
from app.services.collab_service import collab_service
from app.services.llm_service import chat_completion

router = APIRouter(prefix="/api/sessions", tags=["messages"])


def _get_session_or_404(session_id: str, db: DBSession) -> SessionModel:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id!r} not found")
    return session


def _broadcast(session_id: str, msg: Message):
    import asyncio
    data = {
        "type": "message",
        "data": {
            "id": msg.id,
            "session_id": msg.session_id,
            "role": msg.role.value if hasattr(msg.role, "value") else msg.role,
            "content": msg.content,
            "from_agent_id": msg.from_agent_id,
            "created_at": msg.created_at.isoformat(),
        },
    }
    asyncio.create_task(collab_service.broadcast_session(session_id, data))


@router.get("/{session_id}/messages", response_model=List[MessageResponse])
def get_messages(session_id: str, db: DBSession = Depends(get_db)):
    _get_session_or_404(session_id, db)
    return (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at)
        .all()
    )


@router.post("/{session_id}/messages", response_model=MessageResponse, status_code=201)
async def send_message(
    session_id: str, data: MessageCreate, db: DBSession = Depends(get_db)
):
    session = _get_session_or_404(session_id, db)

    # 1. 保存用户消息
    user_msg = Message(
        id=str(uuid.uuid4()),
        session_id=session_id,
        role=data.role,
        content=data.content,
        from_agent_id=data.from_agent_id,
        created_at=datetime.now(timezone.utc),
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    # 广播用户消息
    await collab_service.broadcast_session(
        session_id,
        {
            "type": "message",
            "data": {
                "id": user_msg.id,
                "session_id": user_msg.session_id,
                "role": user_msg.role.value if hasattr(user_msg.role, "value") else user_msg.role,
                "content": user_msg.content,
                "from_agent_id": user_msg.from_agent_id,
                "created_at": user_msg.created_at.isoformat(),
            },
        },
    )

    # 2. 如果是 user 消息，调用 LLM 生成回复
    if data.role == MessageRole.user:
        agent: Agent = db.query(Agent).filter(Agent.id == session.agent_id).first()
        if agent:
            # 构建 messages 历史（system prompt + 历史消息）
            history = (
                db.query(Message)
                .filter(Message.session_id == session_id)
                .order_by(Message.created_at)
                .all()
            )
            llm_messages = []
            if agent.system_prompt:
                llm_messages.append({"role": "system", "content": agent.system_prompt})
            for m in history:
                role = m.role.value if hasattr(m.role, "value") else m.role
                if role in ("user", "assistant"):
                    llm_messages.append({"role": role, "content": m.content})

            try:
                reply_content = await chat_completion(
                    model=agent.model,
                    messages=llm_messages,
                    api_base_url=agent.api_base_url,
                    api_key=agent.api_key,
                )
            except Exception as e:
                reply_content = f"[LLM 调用失败: {str(e)}]"

            # 保存 assistant 回复
            ai_msg = Message(
                id=str(uuid.uuid4()),
                session_id=session_id,
                role=MessageRole.assistant,
                content=reply_content,
                from_agent_id=None,
                created_at=datetime.now(timezone.utc),
            )
            db.add(ai_msg)
            db.commit()
            db.refresh(ai_msg)

            # 广播 assistant 回复
            await collab_service.broadcast_session(
                session_id,
                {
                    "type": "message",
                    "data": {
                        "id": ai_msg.id,
                        "session_id": ai_msg.session_id,
                        "role": "assistant",
                        "content": ai_msg.content,
                        "from_agent_id": ai_msg.from_agent_id,
                        "created_at": ai_msg.created_at.isoformat(),
                    },
                },
            )

    return user_msg
