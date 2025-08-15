from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import os
import requests

router = APIRouter()

class GroqRequest(BaseModel):
    prompt: str
    model: str = "mixtral-8x7b-32768"
    api_key: Optional[str] = None

@router.post("/groq/prompt")
def groq_prompt(req: GroqRequest):
    groq_url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {req.api_key or os.getenv('GROQ_API_KEY', '')}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": req.model,
        "messages": [{"role": "user", "content": req.prompt}],
        "temperature": 0.7
    }
    try:
        response = requests.post(groq_url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return {"success": True, "response": content}
    except Exception as e:
        return {"success": False, "error": str(e)}