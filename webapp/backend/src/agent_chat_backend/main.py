"""
FastAPI backend for the Claude Agent SDK chat demo.

Each WebSocket connection gets its own ClaudeSDKClient session (see
../../../10_streaming_client.py for the same pattern used standalone) so a
browser tab can hold a real multi-turn conversation - Claude remembers
earlier turns for the lifetime of the connection.
"""

import os

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
)
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")
MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-4-5-20250929")

app = FastAPI(title="Claude Agent SDK Chat Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "agent-chat-backend", "model": MODEL, "chat_ws": "/ws/chat"}


@app.websocket("/ws/chat")
async def chat(websocket: WebSocket) -> None:
    await websocket.accept()
    options = ClaudeAgentOptions(
        model=MODEL,
        allowed_tools=[],
        permission_mode="default",
    )
    try:
        async with ClaudeSDKClient(options=options) as client:
            while True:
                prompt = await websocket.receive_text()
                await client.query(prompt)
                async for message in client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                await websocket.send_json(
                                    {"type": "text", "text": block.text}
                                )
                    elif isinstance(message, ResultMessage):
                        await websocket.send_json(
                            {
                                "type": "result",
                                "num_turns": message.num_turns,
                                "total_cost_usd": message.total_cost_usd,
                            }
                        )
    except WebSocketDisconnect:
        pass
