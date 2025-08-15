from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class MemoryItem(BaseModel):
    message: str

memory_store = []

@router.post("/memory/add")
def add_memory(item: MemoryItem):
    memory_store.append(item.message)
    return {"success": True, "message": item.message}

@router.get("/memory/all")
def get_memory():
    return {"messages": memory_store}