from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
import os
from typing import Optional

router = APIRouter()

class TTSRequest(BaseModel):
    text: str
    voice_id: str = "default"
    provider: str = "elevenlabs"  # "elevenlabs", "playai", "groq"
    model: Optional[str] = None
    speed: Optional[float] = 1.0
    stability: Optional[float] = 0.5
    similarity_boost: Optional[float] = 0.5

@router.post("/tts/speak")
def tts_speak(req: TTSRequest):
    """
    Convert text to speech using various providers
    """
    try:
        if req.provider == "elevenlabs":
            return tts_elevenlabs(req)
        elif req.provider == "playai":
            return tts_playai(req)
        elif req.provider == "groq":
            return tts_groq(req)
        else:
            raise HTTPException(status_code=400, detail="Unsupported provider")
    except Exception as e:
        return {"success": False, "error": str(e)}

def tts_elevenlabs(req: TTSRequest):
    """
    Text-to-Speech using ElevenLabs API
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    # Use default voice if not specified
    voice_id = req.voice_id if req.voice_id != "default" else "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    
    payload = {
        "text": req.text,
        "model_id": req.model or "eleven_monolingual_v1",
        "voice_settings": {
            "stability": req.stability,
            "similarity_boost": req.similarity_boost,
            "style": 0.0,
            "use_speaker_boost": True
        }
    }
    
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        # Return audio data as base64 or save to file
        import base64
        audio_base64 = base64.b64encode(response.content).decode('utf-8')
        return {
            "success": True, 
            "audio_base64": audio_base64,
            "provider": "elevenlabs",
            "voice_id": voice_id
        }
    else:
        return {"success": False, "error": f"ElevenLabs API error: {response.text}"}

def tts_playai(req: TTSRequest):
    """
    Text-to-Speech using PlayAI API
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    url = "https://api.play.ai/api/v1/tts"
    
    payload = {
        "text": req.text,
        "voice": req.voice_id if req.voice_id != "default" else "s3://voice-cloning-zero-shot/d9ff78ba-d016-47f6-b0ef-dd630f59414e/female-cs/manifest.json",
        "output_format": "mp3",
        "speed": req.speed,
        "sample_rate": 24000
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        return {
            "success": True, 
            "audio_url": result.get("output", {}).get("url"),
            "provider": "playai",
            "voice_id": req.voice_id
        }
    else:
        return {"success": False, "error": f"PlayAI API error: {response.text}"}

def tts_groq(req: TTSRequest):
    """
    Text-to-Speech using GROQ API (if available)
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return {"success": False, "error": "GROQ API key not found"}
    
    # Note: GROQ primarily focuses on LLM inference, TTS may not be available
    # This is a placeholder for future GROQ TTS capabilities
    return {"success": False, "error": "GROQ TTS not yet available"}

@router.get("/tts/voices/{provider}")
def get_voices(provider: str):
    """
    Get available voices for a specific provider
    """
    if provider == "elevenlabs":
        return get_elevenlabs_voices()
    elif provider == "playai":
        return get_playai_voices()
    elif provider == "groq":
        return {"voices": [], "message": "GROQ TTS not available"}
    else:
        raise HTTPException(status_code=400, detail="Unsupported provider")

def get_elevenlabs_voices():
    """
    Get available ElevenLabs voices
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {"xi-api-key": api_key}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        voices = response.json().get("voices", [])
        return {
            "success": True,
            "voices": [{
                "voice_id": voice["voice_id"],
                "name": voice["name"],
                "category": voice.get("category", "unknown")
            } for voice in voices]
        }
    else:
        return {"success": False, "error": f"ElevenLabs API error: {response.text}"}

def get_playai_voices():
    """
    Get available PlayAI voices
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    # PlayAI voice listing endpoint (adjust based on actual API)
    return {
        "success": True,
        "voices": [
            {"voice_id": "default", "name": "Default Female", "category": "standard"},
            # Add more voices based on PlayAI documentation
        ]
    }

@router.get("/tts/health")
def health_check():
    """Health check endpoint for TTS agent"""
    return {
        "status": "healthy",
        "agent": "tts_agent",
        "supported_providers": ["elevenlabs", "playai", "groq"],
        "description": "Text-to-Speech agent with multiple provider support"
    }

@router.get("/tts/providers")
def get_providers():
    """Get available TTS providers and their status"""
    providers = {
        "elevenlabs": {
            "available": bool(os.getenv("ELEVENLABS_API_KEY")),
            "features": ["voice_cloning", "custom_voices", "high_quality"],
            "description": "ElevenLabs TTS with voice cloning"
        },
        "playai": {
            "available": bool(os.getenv("PLAYAI_API_KEY")),
            "features": ["real_time", "custom_voices"],
            "description": "PlayAI real-time TTS"
        },
        "groq": {
            "available": bool(os.getenv("GROQ_API_KEY")),
            "features": [],
            "description": "GROQ TTS (future support)"
        }
    }
    return {"providers": providers}