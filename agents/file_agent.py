from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class FileItem(BaseModel):
    filename: str
    content: Optional[str] = None

@router.post("/file/save")
def save_file(item: FileItem):
    try:
        with open(item.filename, "w") as f:
            f.write(item.content or "")
        return {"success": True, "filename": item.filename}
    except Exception as e:
        return {"success": False, "error": str(e)}

@router.post("/file/read")
def read_file(item: FileItem):
    try:
        with open(item.filename, "r") as f:
            content = f.read()
        return {"success": True, "filename": item.filename, "content": content}
    except Exception as e:
        return {"success": False, "error": str(e)}