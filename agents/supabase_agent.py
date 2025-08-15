from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
import json
from typing import List, Optional, Dict, Any
from datetime import datetime

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = None

router = APIRouter()

class MemoryRecord(BaseModel):
    message: str
    agent_id: Optional[str] = "default"
    metadata: Optional[dict] = None

class UserAuth(BaseModel):
    email: str
    password: str

class FileUpload(BaseModel):
    file_name: str
    file_content: str  # base64 encoded
    bucket: str = "agent-files"

def get_supabase_client() -> Client:
    """Get Supabase client from environment variables or settings"""
    if not create_client:
        raise HTTPException(status_code=500, detail="Supabase client not installed. Run: pip install supabase")
    
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")
    
    if not url or not key:
        # Fallback to loading from settings file
        try:
            with open("settings/api_keys.json", "r") as f:
                keys = json.load(f)
                supabase_config = keys.get("supabase", {})
                url = supabase_config.get("url")
                key = supabase_config.get("anon_key")
        except:
            pass
    
    if not url or not key or url == "https://your-project.supabase.co":
        raise HTTPException(status_code=500, detail="Supabase credentials not configured")
    
    return create_client(url, key)

@router.post("/supabase/save")
def save_memory(record: MemoryRecord):
    """Save memory record to Supabase"""
    try:
        supabase = get_supabase_client()
        
        data = {
            "agent_id": record.agent_id,
            "message": record.message,
            "metadata": record.metadata,
            "created_at": datetime.utcnow().isoformat()
        }
        
        result = supabase.table("agent_memory").insert(data).execute()
        
        if result.data:
            return {"success": True, "id": result.data[0]["id"], "message": "Memory saved successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to save memory")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save memory: {str(e)}")

@router.get("/supabase/all")
def get_all_memory(agent_id: Optional[str] = None, limit: int = 100):
    """Get all memory records from Supabase"""
    try:
        supabase = get_supabase_client()
        
        query = supabase.table("agent_memory").select("*").order("created_at", desc=True).limit(limit)
        
        if agent_id:
            query = query.eq("agent_id", agent_id)
        
        result = query.execute()
        
        return {"memories": result.data, "count": len(result.data)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memories: {str(e)}")

@router.get("/supabase/memory/{memory_id}")
def get_memory_by_id(memory_id: int):
    """Get specific memory record by ID"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.table("agent_memory").select("*").eq("id", memory_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Memory not found")
        
        return result.data[0]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory: {str(e)}")

@router.delete("/supabase/memory/{memory_id}")
def delete_memory(memory_id: int):
    """Delete specific memory record"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.table("agent_memory").delete().eq("id", memory_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Memory not found")
        
        return {"success": True, "message": f"Memory {memory_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete memory: {str(e)}")

@router.post("/supabase/auth/signup")
def signup_user(user: UserAuth):
    """Sign up a new user"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.auth.sign_up({
            "email": user.email,
            "password": user.password
        })
        
        if result.user:
            return {
                "success": True,
                "user_id": result.user.id,
                "email": result.user.email,
                "message": "User created successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to create user")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Signup failed: {str(e)}")

@router.post("/supabase/auth/signin")
def signin_user(user: UserAuth):
    """Sign in an existing user"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.auth.sign_in_with_password({
            "email": user.email,
            "password": user.password
        })
        
        if result.user:
            return {
                "success": True,
                "user_id": result.user.id,
                "email": result.user.email,
                "access_token": result.session.access_token,
                "message": "Signed in successfully"
            }
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Signin failed: {str(e)}")

@router.post("/supabase/storage/upload")
def upload_file(file_data: FileUpload):
    """Upload file to Supabase storage"""
    try:
        supabase = get_supabase_client()
        
        import base64
        file_bytes = base64.b64decode(file_data.file_content)
        
        result = supabase.storage.from_(file_data.bucket).upload(
            file_data.file_name,
            file_bytes
        )
        
        if result:
            # Get public URL
            public_url = supabase.storage.from_(file_data.bucket).get_public_url(file_data.file_name)
            
            return {
                "success": True,
                "file_name": file_data.file_name,
                "public_url": public_url,
                "message": "File uploaded successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to upload file")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@router.get("/supabase/storage/list/{bucket}")
def list_files(bucket: str):
    """List files in a storage bucket"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.storage.from_(bucket).list()
        
        return {"files": result, "bucket": bucket}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")

@router.delete("/supabase/storage/delete/{bucket}/{file_name}")
def delete_file(bucket: str, file_name: str):
    """Delete file from storage"""
    try:
        supabase = get_supabase_client()
        
        result = supabase.storage.from_(bucket).remove([file_name])
        
        return {
            "success": True,
            "message": f"File {file_name} deleted from {bucket}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")

@router.post("/supabase/realtime/subscribe")
def setup_realtime():
    """Setup realtime subscription (returns configuration)"""
    try:
        supabase = get_supabase_client()
        
        # Return configuration for client-side realtime setup
        return {
            "success": True,
            "message": "Realtime configuration ready",
            "instructions": "Use Supabase client-side SDK for realtime subscriptions",
            "example": {
                "table": "agent_memory",
                "event": "*",  # INSERT, UPDATE, DELETE, or *
                "schema": "public"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Realtime setup failed: {str(e)}")

@router.get("/supabase/health")
def health_check():
    """Check Supabase connection health"""
    try:
        supabase = get_supabase_client()
        
        # Test connection by querying a simple table or making a basic request
        result = supabase.table("agent_memory").select("id").limit(1).execute()
        
        return {
            "status": "healthy",
            "database": "supabase",
            "connection": "active",
            "features": ["database", "auth", "storage", "realtime"]
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "supabase",
            "connection": "failed",
            "error": str(e)
        }

@router.post("/supabase/init")
def initialize_database():
    """Initialize Supabase tables (SQL to run manually)"""
    sql_commands = """
    -- Create agent_memory table
    CREATE TABLE IF NOT EXISTS agent_memory (
        id SERIAL PRIMARY KEY,
        agent_id VARCHAR(255) NOT NULL,
        message TEXT NOT NULL,
        metadata JSONB,
        created_at TIMESTAMP DEFAULT NOW()
    );
    
    -- Create storage bucket
    INSERT INTO storage.buckets (id, name, public) 
    VALUES ('agent-files', 'agent-files', true)
    ON CONFLICT (id) DO NOTHING;
    
    -- Enable RLS (Row Level Security)
    ALTER TABLE agent_memory ENABLE ROW LEVEL SECURITY;
    
    -- Create policy for authenticated users
    CREATE POLICY "Users can manage their own memories" ON agent_memory
        FOR ALL USING (auth.uid()::text = agent_id OR agent_id = 'default');
    """
    
    return {
        "success": True,
        "message": "Run these SQL commands in your Supabase SQL editor",
        "sql_commands": sql_commands
    }