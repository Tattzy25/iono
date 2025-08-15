from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import requests
import os
from registry import list_agents

router = APIRouter()

class OrchestratorRequest(BaseModel):
    tool: str
    prompt: str
    model: Optional[str] = None
    api_key: Optional[str] = None
    remote_url: Optional[str] = None  # For remote tool usage
    filename: Optional[str] = None  # For file operations
    content: Optional[str] = None   # For file operations
    message: Optional[str] = None   # For memory operations

@router.get("/agents/list")
def agents_list():
    return list_agents()

@router.post("/orchestrator/run")
def orchestrator_run(req: OrchestratorRequest):
    # If remote_url is provided, forward the request to remote server
    if req.remote_url:
        try:
            response = requests.post(f"{req.remote_url}/orchestrator/run", json=req.dict())
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    # Otherwise, route locally
    if req.tool == "groq":
        try:
            groq_url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {req.api_key or os.getenv('GROQ_API_KEY', '')}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": req.model or "mixtral-8x7b-32768",
                "messages": [{"role": "user", "content": req.prompt}],
                "temperature": 0.7
            }
            response = requests.post(groq_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return {"success": True, "response": content}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    elif req.tool == "llm" or req.tool == "ollama":
        try:
            ollama_url = "http://localhost:11434/api/generate"
            payload = {
                "model": req.model or "llama2",
                "prompt": req.prompt
            }
            response = requests.post(ollama_url, json=payload)
            response.raise_for_status()
            data = response.json()
            return {"success": True, "response": data.get("response", "")}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    elif req.tool == "file":
        if req.filename:
            try:
                if req.content is not None:  # Save file
                    with open(req.filename, "w") as f:
                        f.write(req.content)
                    return {"success": True, "filename": req.filename, "action": "saved"}
                else:  # Read file
                    with open(req.filename, "r") as f:
                        content = f.read()
                    return {"success": True, "filename": req.filename, "content": content, "action": "read"}
            except Exception as e:
                return {"success": False, "error": str(e)}
        else:
            return {"success": False, "error": "filename is required for file operations"}
    
    elif req.tool == "memory":
        # Simple in-memory storage for demonstration
        if not hasattr(orchestrator_run, 'memory_store'):
            orchestrator_run.memory_store = []
        
        if req.message or req.prompt:
            message = req.message or req.prompt
            orchestrator_run.memory_store.append(message)
            return {"success": True, "message": message, "action": "added"}
        else:
            return {"success": True, "messages": orchestrator_run.memory_store, "action": "retrieved"}
    
    else:
        return {"success": False, "error": f"Unknown tool: {req.tool}"}