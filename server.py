"""
FastAPI Backend Server for Breeth AI
Nanochat-inspired architecture with ExtendScript function calling
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import os
from dotenv import load_dotenv
from memory import vector_store, cache

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Breeth AI Backend",
    description="AI-powered assistant for Adobe Premiere Pro automation",
    version="1.0.0"
)

# Enable CORS for CEP panel
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your CEP panel origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq agent
try:
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))
    from groq_agent import GroqAgent
    agent = GroqAgent()
    agent_type = "groq"
    print("✅ Initialized Groq Agent (FREE & FAST)")
except Exception as e:
    print(f"❌ Failed to initialize Groq agent: {e}")
    print("⚠️  Make sure GROQ_API_KEY is set in .env")
    raise

# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    extendscript_commands: List[str]
    metadata: Dict[str, Any]

class HealthResponse(BaseModel):
    status: str
    agent_type: str
    functions_available: int

# Routes
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    from function_registry import registry
    
    return HealthResponse(
        status="healthy",
        agent_type=agent_type,
        functions_available=len(registry.functions)
    )

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint that processes user messages and returns
    AI response along with ExtendScript commands to execute
    """
    try:
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Process message with Groq agent
        context_dict = request.context or {}
        response_text, extendscript_commands = agent.process_message(
            user_message=request.message,
            conversation_id=conversation_id,
            context=context_dict
        )
        
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_id,
            extendscript_commands=extendscript_commands,
            metadata={
                "agent_type": agent_type,
                "commands_count": len(extendscript_commands),
                "has_context": context_dict is not None
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear-conversation/{conversation_id}")
async def clear_conversation(conversation_id: str):
    """Clear a conversation history"""
    try:
        if hasattr(agent, 'clear_conversation'):
            agent.clear_conversation(conversation_id)
        return {"status": "success", "message": f"Cleared conversation {conversation_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/functions")
async def list_functions():
    """List all available Premiere Pro functions"""
    from function_registry import registry
    
    functions = []
    for func in registry.functions.values():
        functions.append({
            "name": func.name,
            "category": func.category.value,
            "description": func.description,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.type,
                    "description": p.description,
                    "required": p.required
                }
                for p in func.parameters
            ],
            "examples": func.examples
        })
    
    return {
        "total": len(functions),
        "functions": functions
    }

@app.get("/functions/search")
async def search_functions(query: str):
    """Search for functions by query"""
    from function_registry import registry
    
    results = registry.search_functions(query)
    
    return {
        "query": query,
        "results": [
            {
                "name": func.name,
                "description": func.description,
                "category": func.category.value,
                "examples": func.examples
            }
            for func in results
        ]
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Breeth AI Backend",
        "version": "1.0.0",
        "status": "running",
        "agent_type": agent_type,
        "features": ["Groq AI", "Pinecone Memory", "SQLite Cache", "UXP Integration"],
        "docs": "/docs"
    }

@app.get("/memory/stats")
async def get_memory_stats():
    """Get memory system statistics"""
    try:
        cache_stats = cache.get_stats()
        vector_stats = vector_store.get_stats()
        return {
            "status": "success",
            "cache": cache_stats,
            "vector_store": vector_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/store-success")
async def store_success(
    user_request: str,
    commands: List[str],
    result: str,
    context: Optional[Dict[str, Any]] = None
):
    """Store successful command execution in Pinecone for learning"""
    try:
        vector_store.store_success(user_request, commands, result, context)
        print(f"✅ Stored success in Pinecone: {user_request[:50]}...")
        return {
            "status": "success",
            "message": "Success pattern stored in vector database"
        }
    except Exception as e:
        print(f"⚠️ Failed to store success: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@app.post("/feedback")
async def submit_feedback(
    conversation_id: str,
    user_request: str,
    response: str,
    commands: List[str],
    rating: Optional[int] = None,
    feedback: Optional[str] = None
):
    """Submit user feedback to improve future responses"""
    try:
        cache.store_feedback(
            conversation_id=conversation_id,
            user_request=user_request,
            response=response,
            commands=commands,
            rating=rating,
            feedback=feedback
        )
        
        # If rating is good, also store in vector store
        if rating and rating >= 4:
            vector_store.store_success(user_request, commands, response)
        
        return {
            "status": "success",
            "message": "Feedback stored successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/memory/cache")
async def clear_old_cache(days: int = 30):
    """Clear cache entries older than specified days"""
    try:
        deleted = cache.clear_old_entries(days)
        return {
            "status": "success",
            "deleted_entries": deleted,
            "message": f"Cleared cache older than {days} days"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Breeth AI Backend Server...")
    print(f"📊 Agent Type: {agent_type}")
    print("📝 API Documentation: http://127.0.0.1:8000/docs")
    print("🏥 Health Check: http://127.0.0.1:8000/health")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )

