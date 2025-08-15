from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import psycopg2
import os
import json
from typing import List, Optional
from datetime import datetime

router = APIRouter()

class MemoryRecord(BaseModel):
    message: str
    agent_id: Optional[str] = "default"
    metadata: Optional[dict] = None

class MemoryResponse(BaseModel):
    id: int
    message: str
    agent_id: str
    metadata: Optional[dict]
    created_at: datetime

def get_connection():
    """Get database connection from environment variable or settings"""
    conn_str = os.getenv("NEON_CONNECTION_STRING")
    if not conn_str:
        # Fallback to loading from settings file
        try:
            import json
            with open("settings/api_keys.json", "r") as f:
                keys = json.load(f)
                conn_str = keys.get("neon", {}).get("connection_string")
        except:
            pass
    
    if not conn_str or conn_str == "YOUR_NEON_CONNECTION_STRING":
        raise HTTPException(status_code=500, detail="Neon connection string not configured")
    
    return psycopg2.connect(conn_str)

def init_database():
    """Initialize database tables if they don't exist"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS agent_memory (
                        id SERIAL PRIMARY KEY,
                        agent_id VARCHAR(255) NOT NULL,
                        message TEXT NOT NULL,
                        metadata JSONB,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                conn.commit()
    except Exception as e:
        print(f"Database initialization error: {e}")

@router.post("/neon/save")
def save_memory(record: MemoryRecord):
    """Save memory record to Neon database"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO agent_memory (agent_id, message, metadata) VALUES (%s, %s, %s) RETURNING id",
                    (record.agent_id, record.message, json.dumps(record.metadata) if record.metadata else None)
                )
                record_id = cur.fetchone()[0]
                conn.commit()
        return {"success": True, "id": record_id, "message": "Memory saved successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save memory: {str(e)}")

@router.get("/neon/all")
def get_all_memory(agent_id: Optional[str] = None, limit: int = 100):
    """Get all memory records, optionally filtered by agent_id"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                if agent_id:
                    cur.execute(
                        "SELECT id, agent_id, message, metadata, created_at FROM agent_memory WHERE agent_id = %s ORDER BY created_at DESC LIMIT %s",
                        (agent_id, limit)
                    )
                else:
                    cur.execute(
                        "SELECT id, agent_id, message, metadata, created_at FROM agent_memory ORDER BY created_at DESC LIMIT %s",
                        (limit,)
                    )
                rows = cur.fetchall()
        
        memories = []
        for row in rows:
            memories.append({
                "id": row[0],
                "agent_id": row[1],
                "message": row[2],
                "metadata": json.loads(row[3]) if row[3] else None,
                "created_at": row[4].isoformat()
            })
        
        return {"memories": memories, "count": len(memories)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memories: {str(e)}")

@router.get("/neon/memory/{memory_id}")
def get_memory_by_id(memory_id: int):
    """Get specific memory record by ID"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, agent_id, message, metadata, created_at FROM agent_memory WHERE id = %s",
                    (memory_id,)
                )
                row = cur.fetchone()
                
                if not row:
                    raise HTTPException(status_code=404, detail="Memory not found")
                
                return {
                    "id": row[0],
                    "agent_id": row[1],
                    "message": row[2],
                    "metadata": json.loads(row[3]) if row[3] else None,
                    "created_at": row[4].isoformat()
                }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve memory: {str(e)}")

@router.delete("/neon/memory/{memory_id}")
def delete_memory(memory_id: int):
    """Delete specific memory record"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM agent_memory WHERE id = %s RETURNING id", (memory_id,))
                deleted_id = cur.fetchone()
                
                if not deleted_id:
                    raise HTTPException(status_code=404, detail="Memory not found")
                
                conn.commit()
        return {"success": True, "message": f"Memory {memory_id} deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete memory: {str(e)}")

@router.post("/neon/init")
def initialize_database():
    """Initialize database tables"""
    try:
        init_database()
        return {"success": True, "message": "Database initialized successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize database: {str(e)}")

@router.get("/neon/health")
def health_check():
    """Check database connection health"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"status": "healthy", "database": "neon", "connection": "active"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database unhealthy: {str(e)}")

# Initialize database on module import
try:
    init_database()
except:
    pass  # Ignore initialization errors on import