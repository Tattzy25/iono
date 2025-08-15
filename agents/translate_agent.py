from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
import requests
import os
from typing import Optional, List
import base64

router = APIRouter()

class TranslateRequest(BaseModel):
    text: str
    target_language: str
    source_language: Optional[str] = None
    provider: str = "deepl"  # "deepl", "openai", "groq"
    formality: Optional[str] = None  # "formal", "informal" (DeepL specific)

class MultimodalTranslateRequest(BaseModel):
    target_language: str
    source_language: Optional[str] = None
    provider: str = "openai"  # For multimodal, primarily OpenAI GPT-4V
    context: Optional[str] = None

@router.post("/translate/text")
def translate_text(req: TranslateRequest):
    """
    Translate text using various providers
    """
    try:
        if req.provider == "deepl":
            return translate_deepl(req)
        elif req.provider == "openai":
            return translate_openai(req)
        elif req.provider == "groq":
            return translate_groq(req)
        else:
            raise HTTPException(status_code=400, detail="Unsupported provider")
    except Exception as e:
        return {"success": False, "error": str(e)}

@router.post("/translate/image")
async def translate_image(file: UploadFile = File(...), target_language: str = "en", source_language: Optional[str] = None, provider: str = "openai"):
    """
    Translate text in images using multimodal AI
    """
    try:
        if provider == "openai":
            return await translate_image_openai(file, target_language, source_language)
        else:
            raise HTTPException(status_code=400, detail="Only OpenAI supported for image translation")
    except Exception as e:
        return {"success": False, "error": str(e)}

def translate_deepl(req: TranslateRequest):
    """
    Translate using DeepL API
    """
    api_key = os.getenv("DEEPL_API_KEY")
    if not api_key:
        return {"success": False, "error": "DeepL API key not found"}
    
    # DeepL API endpoint (use appropriate endpoint based on your plan)
    url = "https://api-free.deepl.com/v2/translate"  # or "https://api.deepl.com/v2/translate" for pro
    
    data = {
        "auth_key": api_key,
        "text": req.text,
        "target_lang": req.target_language.upper()
    }
    
    if req.source_language:
        data["source_lang"] = req.source_language.upper()
    
    if req.formality:
        data["formality"] = req.formality
    
    response = requests.post(url, data=data)
    
    if response.status_code == 200:
        result = response.json()
        translations = result.get("translations", [])
        if translations:
            return {
                "success": True,
                "translated_text": translations[0]["text"],
                "detected_source_language": translations[0].get("detected_source_language"),
                "provider": "deepl"
            }
        else:
            return {"success": False, "error": "No translation returned"}
    else:
        return {"success": False, "error": f"DeepL API error: {response.text}"}

def translate_openai(req: TranslateRequest):
    """
    Translate using OpenAI GPT models
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "OpenAI API key not found"}
    
    url = "https://api.openai.com/v1/chat/completions"
    
    system_prompt = f"You are a professional translator. Translate the following text to {req.target_language}. Only return the translated text, nothing else."
    if req.source_language:
        system_prompt += f" The source language is {req.source_language}."
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "gpt-4",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.text}
        ],
        "max_tokens": 1000,
        "temperature": 0.1
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        translated_text = result["choices"][0]["message"]["content"].strip()
        return {
            "success": True,
            "translated_text": translated_text,
            "provider": "openai"
        }
    else:
        return {"success": False, "error": f"OpenAI API error: {response.text}"}

def translate_groq(req: TranslateRequest):
    """
    Translate using GROQ API
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return {"success": False, "error": "GROQ API key not found"}
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    system_prompt = f"You are a professional translator. Translate the following text to {req.target_language}. Only return the translated text, nothing else."
    if req.source_language:
        system_prompt += f" The source language is {req.source_language}."
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama3-70b-8192",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.text}
        ],
        "max_tokens": 1000,
        "temperature": 0.1
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        translated_text = result["choices"][0]["message"]["content"].strip()
        return {
            "success": True,
            "translated_text": translated_text,
            "provider": "groq"
        }
    else:
        return {"success": False, "error": f"GROQ API error: {response.text}"}

async def translate_image_openai(file: UploadFile, target_language: str, source_language: Optional[str] = None):
    """
    Translate text in images using OpenAI GPT-4V
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {"success": False, "error": "OpenAI API key not found"}
    
    # Read and encode image
    content = await file.read()
    base64_image = base64.b64encode(content).decode('utf-8')
    
    url = "https://api.openai.com/v1/chat/completions"
    
    prompt = f"Extract and translate all text in this image to {target_language}. Return only the translated text, preserving the original structure and formatting as much as possible."
    if source_language:
        prompt += f" The source language is {source_language}."
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "gpt-4-vision-preview",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 1000
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        translated_text = result["choices"][0]["message"]["content"].strip()
        return {
            "success": True,
            "translated_text": translated_text,
            "provider": "openai",
            "type": "image_translation"
        }
    else:
        return {"success": False, "error": f"OpenAI API error: {response.text}"}

@router.get("/translate/languages/{provider}")
def get_supported_languages(provider: str):
    """
    Get supported languages for a specific provider
    """
    if provider == "deepl":
        return get_deepl_languages()
    elif provider in ["openai", "groq"]:
        return {
            "success": True,
            "languages": [
                {"code": "en", "name": "English"},
                {"code": "es", "name": "Spanish"},
                {"code": "fr", "name": "French"},
                {"code": "de", "name": "German"},
                {"code": "it", "name": "Italian"},
                {"code": "pt", "name": "Portuguese"},
                {"code": "ru", "name": "Russian"},
                {"code": "ja", "name": "Japanese"},
                {"code": "ko", "name": "Korean"},
                {"code": "zh", "name": "Chinese"},
                # Add more languages as needed
            ],
            "note": "AI models support many languages, this is a subset"
        }
    else:
        raise HTTPException(status_code=400, detail="Unsupported provider")

def get_deepl_languages():
    """
    Get supported languages from DeepL API
    """
    api_key = os.getenv("DEEPL_API_KEY")
    if not api_key:
        return {"success": False, "error": "DeepL API key not found"}
    
    url = "https://api-free.deepl.com/v2/languages"
    response = requests.get(url, params={"auth_key": api_key})
    
    if response.status_code == 200:
        languages = response.json()
        return {
            "success": True,
            "languages": [{
                "code": lang["language"],
                "name": lang["name"]
            } for lang in languages]
        }
    else:
        return {"success": False, "error": f"DeepL API error: {response.text}"}

@router.get("/translate/health")
def health_check():
    """Health check endpoint for translation agent"""
    return {
        "status": "healthy",
        "agent": "translate_agent",
        "supported_providers": ["deepl", "openai", "groq"],
        "features": ["text_translation", "image_translation", "multimodal"],
        "description": "Translation agent with text and image support"
    }

@router.get("/translate/providers")
def get_providers():
    """Get available translation providers and their status"""
    providers = {
        "deepl": {
            "available": bool(os.getenv("DEEPL_API_KEY")),
            "features": ["high_quality", "formality_control", "fast"],
            "description": "DeepL professional translation"
        },
        "openai": {
            "available": bool(os.getenv("OPENAI_API_KEY")),
            "features": ["multimodal", "context_aware", "image_translation"],
            "description": "OpenAI GPT-4 with vision capabilities"
        },
        "groq": {
            "available": bool(os.getenv("GROQ_API_KEY")),
            "features": ["fast_inference", "context_aware"],
            "description": "GROQ fast LLM translation"
        }
    }
    return {"providers": providers}