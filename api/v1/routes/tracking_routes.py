# backend/api/v1/routes/tracking_routes.py

from fastapi import APIRouter, WebSocket
from server import handle_live_tracking

router = APIRouter()


@router.websocket("/ws/live-location")
async def live_tracking(ws: WebSocket):
    await handle_live_tracking(ws)