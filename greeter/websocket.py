"""WebSocket support for real-time greetings."""

from typing import List, Dict, Any
from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    """Manages WebSocket connections."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_info: Dict[WebSocket, Dict[str, Any]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_info[websocket] = {
            "client_id": client_id or f"client_{len(self.active_connections)}",
            "connected_at": datetime.now().isoformat(),
        }
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_info:
            del self.connection_info[websocket]
    
    async def send_personal(self, websocket: WebSocket, message: dict):
        """Send a message to a specific client."""
        await websocket.send_json(message)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    @property
    def connection_count(self) -> int:
        """Get the number of active connections."""
        return len(self.active_connections)
    
    def get_stats(self) -> dict:
        """Get WebSocket connection statistics."""
        return {
            "active_connections": self.connection_count,
            "clients": [
                info["client_id"] 
                for info in self.connection_info.values()
            ],
        }


# Global connection manager
manager = ConnectionManager()


async def greeting_handler(websocket: WebSocket, greeter_func):
    """
    Handle WebSocket greeting requests.
    
    Expected message format:
    {
        "action": "greet",
        "name": "Alice",
        "language": "en",
        "time_based": false
    }
    """
    client_id = None
    
    try:
        # Get client ID from query params or generate one
        client_id = websocket.query_params.get("client_id")
        await manager.connect(websocket, client_id)
        
        # Send welcome message
        await manager.send_personal(websocket, {
            "type": "connected",
            "message": "Connected to Greeter WebSocket",
            "client_id": manager.connection_info[websocket]["client_id"],
        })
        
        while True:
            # Receive message
            data = await websocket.receive_json()
            action = data.get("action")
            
            if action == "greet":
                # Generate greeting
                name = data.get("name", "World")
                language = data.get("language", "en")
                time_based = data.get("time_based", False)
                broadcast = data.get("broadcast", False)
                
                greeting = greeter_func(name, language, time_based)
                
                response = {
                    "type": "greeting",
                    "greeting": greeting,
                    "name": name,
                    "language": language,
                    "time_based": time_based,
                    "timestamp": datetime.now().isoformat(),
                }
                
                if broadcast:
                    # Broadcast to all clients
                    await manager.broadcast(response)
                else:
                    # Send only to this client
                    await manager.send_personal(websocket, response)
            
            elif action == "ping":
                await manager.send_personal(websocket, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat(),
                })
            
            elif action == "stats":
                await manager.send_personal(websocket, {
                    "type": "stats",
                    **manager.get_stats(),
                })
            
            else:
                await manager.send_personal(websocket, {
                    "type": "error",
                    "message": f"Unknown action: {action}",
                })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        # Notify others about disconnection
        await manager.broadcast({
            "type": "client_disconnected",
            "client_id": client_id,
            "active_connections": manager.connection_count,
        })
    except Exception as e:
        manager.disconnect(websocket)
        raise
