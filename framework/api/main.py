"""API Layer (§5.9). FastAPI app: REST + WebSocket streaming, auth, rate limit.

Controllers are thin — they translate HTTP <-> domain commands and stream
domain events back out. No business logic lives here.
"""
from __future__ import annotations

from fastapi import FastAPI, WebSocket
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Aegis", version="0.1.0")


class ChatRequest(BaseModel):
    bot: str
    session_id: str
    message: str
    stream: bool = True


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/v1/chat")
async def chat(req: ChatRequest):
    """Dispatch a message to a bot. Streams tokens via SSE when stream=True.

    Middleware (auth -> rbac -> rate limit -> tracing) runs ahead of this
    handler; see framework/api/middleware/.
    """
    async def token_stream():
        # orchestrator.dispatch(...) yields tokens; wired in Phase 1.
        yield b"data: [not yet implemented]\n\n"

    if req.stream:
        return StreamingResponse(token_stream(), media_type="text/event-stream")
    return {"detail": "non-streaming response — Phase 1 target"}


@app.websocket("/v1/ws")
async def ws_chat(ws: WebSocket) -> None:
    """Bidirectional chat: supports cancellation and live tool-status events."""
    await ws.accept()
    await ws.send_json({"type": "ready"})
    await ws.close()
