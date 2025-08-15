from fastapi import APIRouter
from pydantic import BaseModel
import requests

router = APIRouter()

class LLMRequest(BaseModel):
    prompt: str
    model: str = "llama2"

@router.post("/llm/prompt")
def llm_prompt(req: LLMRequest):
    ollama_url = "http://localhost:11434/api/generate"
    payload = {
        "model": req.model,
        "prompt": req.prompt
    }
    try:
        response = requests.post(ollama_url, json=payload)
        response.raise_for_status()
        data = response.json()
        return {"success": True, "response": data.get("response", "")}
    except Exception as e:
        return {"success": False, "error": str(e)}