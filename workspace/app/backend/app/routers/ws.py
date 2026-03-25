from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.collab_service import collab_service

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/agents/{agent_id}")
async def ws_agent(agent_id: str, ws: WebSocket):
    """Real-time push for a specific agent's status changes."""
    await collab_service.connect_agent(agent_id, ws)
    try:
        while True:
            # Keep alive – clients may send pings
            data = await ws.receive_text()
    except WebSocketDisconnect:
        collab_service.disconnect_agent(agent_id, ws)


@router.websocket("/ws/sessions/{session_id}")
async def ws_session(session_id: str, ws: WebSocket):
    """Real-time message stream for a session."""
    await collab_service.connect_session(session_id, ws)
    try:
        while True:
            data = await ws.receive_text()
    except WebSocketDisconnect:
        collab_service.disconnect_session(session_id, ws)
