"""
main.py — FastAPI application entry point
"""

import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.database import engine, Base
from app.routes import listings, users
from app.routes import auth as auth_router
from app.websocket.manager import manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[startup] Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("[startup] Database ready.")
    yield
    print("[shutdown] Goodbye.")


app = FastAPI(
    title="Surplus Food Redistribution Platform",
    description="AI + NLP powered platform to connect food donors with NGOs and restaurants.",
    version="2.0.0",
    lifespan=lifespan,
)

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(listings.router)
app.include_router(users.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Surplus Food Platform API v2 running."}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy", "version": "2.0.0"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        await manager.send_personal(websocket, "connected", {
            "message": "Connected to real-time feed"
        })
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await manager.send_personal(websocket, "pong", {})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )
