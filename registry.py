# Simple in-memory registry for available tools/agents
AGENT_REGISTRY = {
    "memory": {"type": "local", "endpoint": "/memory/add"},
    "file": {"type": "local", "endpoint": "/file/save"},
    "llm": {"type": "local", "endpoint": "/llm/prompt"},
    "groq": {"type": "local", "endpoint": "/groq/prompt"},
    # Add more as needed
}

def list_agents():
    return AGENT_REGISTRY

def register_agent(name, info):
    AGENT_REGISTRY[name] = info