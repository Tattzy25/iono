from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
import requests
import os
from typing import Optional, List
import tempfile

router = APIRouter()

class VoiceCloneRequest(BaseModel):
    name: str
    description: Optional[str] = None
    provider: str = "elevenlabs"  # "elevenlabs", "playai"
    labels: Optional[dict] = None

class VoiceTrainRequest(BaseModel):
    voice_id: str
    provider: str = "elevenlabs"
    training_text: Optional[str] = None

@router.post("/voice/clone")
async def clone_voice(name: str, description: str = None, provider: str = "elevenlabs", files: List[UploadFile] = File(...)):
    """
    Clone a voice using audio samples
    """
    try:
        if provider == "elevenlabs":
            return await clone_voice_elevenlabs(name, description, files)
        elif provider == "playai":
            return await clone_voice_playai(name, description, files)
        else:
            raise HTTPException(status_code=400, detail="Unsupported provider")
    except Exception as e:
        return {"success": False, "error": str(e)}

@router.post("/voice/clone-from-url")
def clone_voice_from_url(req: VoiceCloneRequest, sample_urls: List[str]):
    """
    Clone a voice from audio URLs
    """
    try:
        if req.provider == "elevenlabs":
            return clone_voice_elevenlabs_url(req, sample_urls)
        elif req.provider == "playai":
            return clone_voice_playai_url(req, sample_urls)
        else:
            raise HTTPException(status_code=400, detail="Unsupported provider")
    except Exception as e:
        return {"success": False, "error": str(e)}

async def clone_voice_elevenlabs(name: str, description: Optional[str], files: List[UploadFile]):
    """
    Clone voice using ElevenLabs API with uploaded files
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    url = "https://api.elevenlabs.io/v1/voices/add"
    
    headers = {"xi-api-key": api_key}
    
    # Prepare form data
    data = {"name": name}
    if description:
        data["description"] = description
    
    # Prepare files for upload
    files_data = []
    temp_files = []
    
    try:
        for i, file in enumerate(files):
            # Save uploaded file temporarily
            content = await file.read()
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}")
            temp_file.write(content)
            temp_file.close()
            temp_files.append(temp_file.name)
            
            # Add to files data
            files_data.append(("files", (f"sample_{i}.{file.filename.split('.')[-1]}", open(temp_file.name, "rb"), file.content_type)))
        
        response = requests.post(url, headers=headers, data=data, files=files_data)
        
        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "voice_id": result.get("voice_id"),
                "name": name,
                "provider": "elevenlabs",
                "message": "Voice cloned successfully"
            }
        else:
            return {"success": False, "error": f"ElevenLabs API error: {response.text}"}
    
    finally:
        # Clean up temporary files
        for temp_file_path in temp_files:
            try:
                os.unlink(temp_file_path)
            except:
                pass
        # Close any open file handles
        for _, file_tuple in files_data:
            if len(file_tuple) > 2 and hasattr(file_tuple[2], 'close'):
                file_tuple[2].close()

def clone_voice_elevenlabs_url(req: VoiceCloneRequest, sample_urls: List[str]):
    """
    Clone voice using ElevenLabs API with URLs
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    url = "https://api.elevenlabs.io/v1/voices/add"
    
    payload = {
        "name": req.name,
        "files": sample_urls
    }
    
    if req.description:
        payload["description"] = req.description
    
    if req.labels:
        payload["labels"] = req.labels
    
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        return {
            "success": True,
            "voice_id": result.get("voice_id"),
            "name": req.name,
            "provider": "elevenlabs",
            "message": "Voice cloned successfully from URLs"
        }
    else:
        return {"success": False, "error": f"ElevenLabs API error: {response.text}"}

async def clone_voice_playai(name: str, description: Optional[str], files: List[UploadFile]):
    """
    Clone voice using PlayAI API
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    # PlayAI voice cloning endpoint (adjust based on actual API)
    url = "https://api.play.ai/api/v1/voices/clone"
    
    headers = {"Authorization": f"Bearer {api_key}"}
    
    # Prepare form data for PlayAI
    data = {"name": name}
    if description:
        data["description"] = description
    
    # Handle file uploads for PlayAI
    files_data = []
    temp_files = []
    
    try:
        for i, file in enumerate(files):
            content = await file.read()
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}")
            temp_file.write(content)
            temp_file.close()
            temp_files.append(temp_file.name)
            
            files_data.append(("audio_files", (f"sample_{i}.{file.filename.split('.')[-1]}", open(temp_file.name, "rb"), file.content_type)))
        
        response = requests.post(url, headers=headers, data=data, files=files_data)
        
        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "voice_id": result.get("id") or result.get("voice_id"),
                "name": name,
                "provider": "playai",
                "message": "Voice cloned successfully with PlayAI"
            }
        else:
            return {"success": False, "error": f"PlayAI API error: {response.text}"}
    
    finally:
        # Clean up temporary files
        for temp_file_path in temp_files:
            try:
                os.unlink(temp_file_path)
            except:
                pass
        for _, file_tuple in files_data:
            if len(file_tuple) > 2 and hasattr(file_tuple[2], 'close'):
                file_tuple[2].close()

def clone_voice_playai_url(req: VoiceCloneRequest, sample_urls: List[str]):
    """
    Clone voice using PlayAI API with URLs
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    url = "https://api.play.ai/api/v1/voices/clone"
    
    payload = {
        "name": req.name,
        "audio_urls": sample_urls
    }
    
    if req.description:
        payload["description"] = req.description
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        return {
            "success": True,
            "voice_id": result.get("id") or result.get("voice_id"),
            "name": req.name,
            "provider": "playai",
            "message": "Voice cloned successfully from URLs"
        }
    else:
        return {"success": False, "error": f"PlayAI API error: {response.text}"}

@router.get("/voice/list/{provider}")
def list_cloned_voices(provider: str):
    """
    List all cloned voices for a provider
    """
    if provider == "elevenlabs":
        return list_elevenlabs_voices()
    elif provider == "playai":
        return list_playai_voices()
    else:
        raise HTTPException(status_code=400, detail="Unsupported provider")

def list_elevenlabs_voices():
    """
    List ElevenLabs voices
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    url = "https://api.elevenlabs.io/v1/voices"
    headers = {"xi-api-key": api_key}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        voices = result.get("voices", [])
        return {
            "success": True,
            "voices": [{
                "voice_id": voice["voice_id"],
                "name": voice["name"],
                "category": voice.get("category", "cloned"),
                "description": voice.get("description", ""),
                "preview_url": voice.get("preview_url")
            } for voice in voices],
            "provider": "elevenlabs"
        }
    else:
        return {"success": False, "error": f"ElevenLabs API error: {response.text}"}

def list_playai_voices():
    """
    List PlayAI voices
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    url = "https://api.play.ai/api/v1/voices"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        return {
            "success": True,
            "voices": result.get("voices", []),
            "provider": "playai"
        }
    else:
        return {"success": False, "error": f"PlayAI API error: {response.text}"}

@router.delete("/voice/{voice_id}/{provider}")
def delete_voice(voice_id: str, provider: str):
    """
    Delete a cloned voice
    """
    if provider == "elevenlabs":
        return delete_elevenlabs_voice(voice_id)
    elif provider == "playai":
        return delete_playai_voice(voice_id)
    else:
        raise HTTPException(status_code=400, detail="Unsupported provider")

def delete_elevenlabs_voice(voice_id: str):
    """
    Delete ElevenLabs voice
    """
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return {"success": False, "error": "ElevenLabs API key not found"}
    
    url = f"https://api.elevenlabs.io/v1/voices/{voice_id}"
    headers = {"xi-api-key": api_key}
    
    response = requests.delete(url, headers=headers)
    
    if response.status_code == 200:
        return {"success": True, "message": "Voice deleted successfully"}
    else:
        return {"success": False, "error": f"ElevenLabs API error: {response.text}"}

def delete_playai_voice(voice_id: str):
    """
    Delete PlayAI voice
    """
    api_key = os.getenv("PLAYAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "PlayAI API key not found"}
    
    url = f"https://api.play.ai/api/v1/voices/{voice_id}"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    response = requests.delete(url, headers=headers)
    
    if response.status_code == 200:
        return {"success": True, "message": "Voice deleted successfully"}
    else:
        return {"success": False, "error": f"PlayAI API error: {response.text}"}

@router.get("/voice/health")
def health_check():
    """Health check endpoint for voice cloning agent"""
    return {
        "status": "healthy",
        "agent": "voice_clone_agent",
        "supported_providers": ["elevenlabs", "playai"],
        "features": ["voice_cloning", "voice_management", "file_upload", "url_cloning"],
        "description": "Voice cloning agent with multiple provider support"
    }

@router.get("/voice/providers")
def get_providers():
    """Get available voice cloning providers and their status"""
    providers = {
        "elevenlabs": {
            "available": bool(os.getenv("ELEVENLABS_API_KEY")),
            "features": ["high_quality_cloning", "instant_cloning", "voice_design"],
            "description": "ElevenLabs professional voice cloning"
        },
        "playai": {
            "available": bool(os.getenv("PLAYAI_API_KEY")),
            "features": ["real_time_cloning", "custom_training"],
            "description": "PlayAI voice cloning and synthesis"
        }
    }
    return {"providers": providers}