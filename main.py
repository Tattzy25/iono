from fastapi import FastAPI
from agents.memory_agent import router as memory_router
from agents.file_agent import router as file_router
from agents.llm_agent import router as llm_router
from agents.groq_agent import router as groq_router
from agents.orchestrator_agent import router as orchestrator_router
from agents.neon_agent import router as neon_router
from agents.supabase_agent import router as supabase_router
from agents.stt_agent import router as stt_router
from agents.tts_agent import router as tts_router
from agents.translate_agent import router as translate_router
from agents.voice_clone_agent import router as voice_clone_router
from agents.vision_agent import router as vision_router

app = FastAPI(title="MCP Agent Hub", description="Multi-Agent Platform with Voice Processing", version="1.0.0")

# Core agents
app.include_router(memory_router)
app.include_router(file_router)
app.include_router(llm_router)
app.include_router(groq_router)
app.include_router(orchestrator_router)

# Database agents
app.include_router(neon_router)
app.include_router(supabase_router)

# Voice processing agents
app.include_router(stt_router)
app.include_router(tts_router)
app.include_router(translate_router)
app.include_router(voice_clone_router)

# Vision processing agents
app.include_router(vision_router)

@app.get("/")
def read_root():
    return {
        "status": "MCP Agent Hub Running",
        "version": "1.0.0",
        "agents": {
            "core": ["memory", "file", "llm", "groq", "orchestrator"],
            "database": ["neon", "supabase"],
            "voice_processing": ["stt", "tts", "translate", "voice_clone"],
            "vision_processing": ["vision"]
        },
        "endpoints": {
            "docs": "/docs",
            "health_checks": ["/stt/health", "/tts/health", "/translate/health", "/voice/health", "/vision/health"]
        }
    }
