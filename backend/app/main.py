from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.config.settings import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="AI Interview Platform Backend",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

@app.get('/')
def root():
    return {'message': 'AI Interview Platform Backend is running!'}

@app.get("/llm-info")
async def llm_info():
    """Get information about current LLM provider"""
    try:
        from app.services.llm_service import llm_service
        info = llm_service.get_provider_info()
        return {
            "provider": info["provider"],
            "model": info["model"],
            "status": "connected"
        }
    except Exception as e:
        return {"error": "Failed to get LLM info", "details": str(e)}

@app.get("/test-llm")
async def test_llm():
    """Test endpoint for LLM connectivity"""
    try:
        from app.services.llm_service import llm_service
        provider_info = llm_service.get_provider_info()
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello! I am working correctly.' in one sentence."}
        ]
        result = await llm_service.generate_completion(messages=messages)
        return {
            "provider": provider_info["provider"],
            "model": provider_info["model"],
            "response": result,
            "status": "success"
        }
    except Exception as e:
        return {"error": "LLM request failed", "details": str(e)}