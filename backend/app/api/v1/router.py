from fastapi import APIRouter
from app.api.v1.endpoints import chat, employees, sessions, voice

api_router = APIRouter()

# Include chat endpoints
api_router.include_router(
    chat.router,
    prefix="/chat",
    tags=["chat"]
)

# Include employee endpoints
api_router.include_router(
    employees.router,
    prefix="/employees",
    tags=["employees"]
)

# Include session endpoints
api_router.include_router(
    sessions.router,
    prefix="/sessions",
    tags=["sessions"]
)

# Include voice endpoints
api_router.include_router(
    voice.router,
    prefix="/voice",
    tags=["voice"]
)

# Health check endpoint
@api_router.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "AI Interview Platform"}
