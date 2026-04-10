"""
manager.py — WebSocket connection manager for real-time listing broadcasts
"""

import json
from typing import List, Dict, Any
from fastapi import WebSocket


class ConnectionManager:
    """
    Manages active WebSocket connections.
    Broadcasts new listing events to all connected clients.
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WS] Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"[WS] Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, event_type: str, data: Dict[str, Any]):
        """Send a JSON event to all connected clients."""
        payload = json.dumps({"event": event_type, "data": data}, default=str)
        dead = []
        for connection in self.active_connections:
            try:
                await connection.send_text(payload)
            except Exception:
                dead.append(connection)
        for conn in dead:
            self.disconnect(conn)

    async def send_personal(self, websocket: WebSocket, event_type: str, data: Dict[str, Any]):
        """Send a JSON event to a single client."""
        payload = json.dumps({"event": event_type, "data": data}, default=str)
        try:
            await websocket.send_text(payload)
        except Exception:
            self.disconnect(websocket)


# Singleton instance shared across routes
manager = ConnectionManager()
