"""
CollabService: Route messages between agents via WebSocket connections.
Maintains a registry of active connections (agents & sessions) and
broadcasts messages to the appropriate subscribers.
"""

from typing import Dict, Set
from fastapi import WebSocket
import asyncio


class CollabService:
    def __init__(self):
        # agent_id -> set of websocket connections
        self.agent_connections: Dict[str, Set[WebSocket]] = {}
        # session_id -> set of websocket connections
        self.session_connections: Dict[str, Set[WebSocket]] = {}

    # ---------- Agent WS ----------

    async def connect_agent(self, agent_id: str, ws: WebSocket):
        await ws.accept()
        self.agent_connections.setdefault(agent_id, set()).add(ws)

    def disconnect_agent(self, agent_id: str, ws: WebSocket):
        conns = self.agent_connections.get(agent_id, set())
        conns.discard(ws)
        if not conns:
            self.agent_connections.pop(agent_id, None)

    async def broadcast_agent(self, agent_id: str, data: dict):
        conns = list(self.agent_connections.get(agent_id, []))
        dead = []
        for ws in conns:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect_agent(agent_id, ws)

    # ---------- Session WS ----------

    async def connect_session(self, session_id: str, ws: WebSocket):
        await ws.accept()
        self.session_connections.setdefault(session_id, set()).add(ws)

    def disconnect_session(self, session_id: str, ws: WebSocket):
        conns = self.session_connections.get(session_id, set())
        conns.discard(ws)
        if not conns:
            self.session_connections.pop(session_id, None)

    async def broadcast_session(self, session_id: str, data: dict):
        conns = list(self.session_connections.get(session_id, []))
        dead = []
        for ws in conns:
            try:
                await ws.send_json(data)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect_session(session_id, ws)


# Singleton instance shared across app
collab_service = CollabService()
