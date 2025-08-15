from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
import requests
import os
import tempfile
import aiofiles
from typing import Optional

router = APIRouter()

class STTRequest(BaseModel):
    provider: str = "openai"  # "openai", "groq", "elevenlabs"
    language: Optional[str] = None
    model: Optional[str] = None

@router.post("/stt/transcribe")
async def transcribe_audio(file: UploadFile = File(...), provider: str = "openai", language: Optional[str] = None):
    """
    Transcribe audio using various providers (OpenAI Whisper, GROQ, ElevenLabs)
    """
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        if provider == "openai":
            return await transcribe_openai_whisper(temp_file_path, language)
        elif provider == "groq":
            return await transcribe_groq(temp_file_path, language)
        elif provider == "elevenlabs":
            return await transcribe_elevenlabs(temp_file_path, language)
        else:
            raise HTTPException(status_code=400, detail="Unsupported provider")
            
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        # Clean up temp file
        if 'temp_file_path' in locals():
            os.unlink(temp_file_path)

async def transcribe_openai_whisper(file_path: str, language: Optional[str] = None):
    """
    Transcribe using OpenAI Whisper API
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "OpenAI API key not found"}
    
    url = "https://api.openai.com/v1/audio/transcriptions"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    data = {"model": "whisper-1"}
    if language:
        data["language"] = language
    
    with open(file_path, "rb") as audio_file:
        files = {"file": audio_file}
        response = requests.post(url, headers=headers, data=data, files=files)
    
    if response.status_code == 200:
        result = response.json()
        return {"success": True, "transcript": result.get("text", ""), "provider": "openai"}
    else:
        return {"success": False, "error": f"OpenAI API error: {response.text}"}

async def transcribe_groq(file_path: str, language: Optional[str] = None):
    """
    Transcribe using GROQ API
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return {"success": False, "error": "GROQ API key not found"}
    
    url = "https://api.groq.com/openai/v1/audio/transcriptions"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    data = {"model": "whisper-large-v3"}
    if language:
        data["language"] = language
    
    with open(file_path, "rb") as audio_file:
        files = {"file": audio_file}
        response = requests.post(url, headers=headers, data=data, files=files)
    
    if response.status_code == 200:
        result = response.json()
        return {"success": True, "transcript": result.get("text", ""), "provider": "groq"}
    else:
        return {"success": False, "error": f"GROQ API error: {response.text}"}

async def transcribe_elevenlabs(file_path: str, language: Optional[str] = None):
    """
    Transcribe using ElevenLabs API (if they have STT capabilities)
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    # Note: ElevenLabs primarily focuses on TTS, but including for completeness
    # You may need to adjust this based on their actual STT API if available
    return {"success": False, "error": "ElevenLabs STT not yet implemented"}

@router.get("/stt/health")
def health_check():
    """Health check endpoint for STT agent"""
    return {
        "status": "healthy",
        "agent": "stt_agent",
        "supported_providers": ["openai", "groq", "elevenlabs"],
        "description": "Speech-to-Text agent with multiple provider support"
    }

@router.get("/stt/providers")
def get_providers():
    """Get available STT providers and their status"""
    providers = {
        "openai": {
            "available": bool(os.getenv("OPENAI_API_KEY")),
            "models": ["whisper-1"],
            "description": "OpenAI Whisper API"
        },
        "groq": {
            "available": bool(os.getenv("GROQ_API_KEY")),
            "models": ["whisper-large-v3"],
            "description": "GROQ Whisper API"
        },
        "elevenlabs": {
            "available": bool(os.getenv("ELEVENLABS_API_KEY")),
            "models": [],
            "description": "ElevenLabs STT (if available)"
        }
    }
    return {"providers": providers}