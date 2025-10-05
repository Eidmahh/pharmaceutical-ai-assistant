#!/usr/bin/env python3
"""
FastAPI server for Hikma Pharmaceuticals Chatbot
Provides REST API endpoints for the React frontend
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import uvicorn
import sys
import os
import time
import uuid
from pathlib import Path
from datetime import datetime
import asyncio
import json
from loguru import logger

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / "src"))

try:
    from main import HikmaChatbot
except ImportError as e:
    logger.error(f"Failed to import HikmaChatbot: {e}")
    HikmaChatbot = None

# Initialize FastAPI app
app = FastAPI(
    title="Hikma Pharmaceuticals Chatbot API",
    description="Advanced pharmaceutical intelligence assistant API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global chatbot instance
chatbot_instance = None
conversations: Dict[str, List[Dict[str, Any]]] = {}

# Request/Response models
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="User message")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    include_reasoning: bool = Field(False, description="Include reasoning trace in response")
    max_retries: int = Field(2, description="Maximum retry attempts")

class ChatResponse(BaseModel):
    answer: str = Field(..., description="Chatbot response")
    conversation_id: str = Field(..., description="Conversation ID")
    confidence: float = Field(..., description="Response confidence score")
    query_type: str = Field(..., description="Type of query processed")
    sources: List[str] = Field(default_factory=list, description="Source documents used")
    reasoning: List[str] = Field(default_factory=list, description="Reasoning trace")
    response_time: float = Field(..., description="Response time in seconds")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class HealthResponse(BaseModel):
    status: str = Field(..., description="Service health status")
    timestamp: str = Field(..., description="Health check timestamp")
    version: str = Field(..., description="API version")
    chatbot_ready: bool = Field(..., description="Chatbot initialization status")
    uptime: float = Field(..., description="Service uptime in seconds")

class SystemStatusResponse(BaseModel):
    health: Dict[str, Any] = Field(..., description="System health information")
    conversation_summary: Dict[str, Any] = Field(..., description="Conversation statistics")
    performance_metrics: Dict[str, Any] = Field(..., description="Performance metrics")

# Global variables for tracking
start_time = time.time()
request_count = 0
total_response_time = 0.0

@app.on_event("startup")
async def startup_event():
    """Initialize the chatbot on startup"""
    global chatbot_instance
    
    logger.info("🚀 Starting Hikma Chatbot API server...")
    
    if HikmaChatbot is None:
        logger.error("❌ HikmaChatbot class not available")
        return
    
    try:
        # Initialize chatbot with configuration
        data_dir = os.getenv("HIKMA_DATA_DIR", "Data sets")
        model_name = os.getenv("HIKMA_MODEL", "llama3.1:8b")
        
        logger.info(f"📊 Initializing chatbot with data_dir='{data_dir}', model='{model_name}'")
        
        chatbot_instance = HikmaChatbot(data_dir, model_name=model_name)
        
        # Setup chatbot (this may take some time)
        success = chatbot_instance.setup()
        
        if success:
            logger.success("✅ Hikma Chatbot initialized successfully!")
        else:
            logger.error("❌ Failed to initialize Hikma Chatbot")
            chatbot_instance = None
    
    except Exception as e:
        logger.error(f"❌ Error initializing chatbot: {e}")
        chatbot_instance = None

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("👋 Shutting down Hikma Chatbot API server...")
    
    # Export conversations if needed
    if conversations:
        export_path = f"exports/conversations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs("exports", exist_ok=True)
        
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(conversations, f, indent=2, ensure_ascii=False, default=str)
            logger.info(f"💾 Conversations exported to {export_path}")
        except Exception as e:
            logger.error(f"❌ Failed to export conversations: {e}")

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Hikma Pharmaceuticals Chatbot API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    uptime = time.time() - start_time
    
    return HealthResponse(
        status="healthy" if chatbot_instance else "degraded",
        timestamp=datetime.now().isoformat(),
        version="1.0.0",
        chatbot_ready=chatbot_instance is not None,
        uptime=uptime
    )

@app.get("/status", response_model=SystemStatusResponse)
async def system_status():
    """Detailed system status endpoint"""
    global request_count, total_response_time
    
    # Calculate conversation statistics
    total_conversations = len(conversations)
    total_messages = sum(len(conv) for conv in conversations.values())
    avg_response_time = total_response_time / request_count if request_count > 0 else 0
    
    # Health information
    health_info = {
        "overall_health": "healthy" if chatbot_instance else "degraded",
        "components": {
            "chatbot": "healthy" if chatbot_instance else "not_initialized",
            "api": "healthy",
            "database": "healthy"  # Assuming file-based storage is working
        }
    }
    
    # Conversation summary
    conversation_summary = {
        "total_conversations": total_conversations,
        "total_messages": total_messages,
        "avg_response_time": avg_response_time,
        "session_duration": time.time() - start_time,
        "total_exchanges": request_count,
        "avg_confidence": 0.8,  # This would be calculated from actual responses
        "query_types": {}  # This would be populated from actual query types
    }
    
    # Performance metrics
    performance_metrics = {
        "uptime": time.time() - start_time,
        "request_count": request_count,
        "avg_response_time": avg_response_time,
        "memory_usage": "N/A",  # Could be implemented with psutil
        "cpu_usage": "N/A"
    }
    
    return SystemStatusResponse(
        health=health_info,
        conversation_summary=conversation_summary,
        performance_metrics=performance_metrics
    )

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, background_tasks: BackgroundTasks):
    """Main chat endpoint"""
    global chatbot_instance, request_count, total_response_time
    
    if not chatbot_instance:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not initialized. Please try again later."
        )
    
    start_time_request = time.time()
    request_count += 1
    
    # Generate or use existing conversation ID
    conversation_id = request.conversation_id or str(uuid.uuid4())
    
    # Initialize conversation if new
    if conversation_id not in conversations:
        conversations[conversation_id] = []
    
    try:
        # Get conversation context
        conversation_context = [
            msg["content"] for msg in conversations[conversation_id][-10:]  # Last 10 messages
        ]
        
        # Call the chatbot
        result = chatbot_instance.chat(
            request.message,
            include_reasoning=request.include_reasoning,
            max_retries=request.max_retries
        )
        
        response_time = time.time() - start_time_request
        total_response_time += response_time
        
        # Store conversation
        conversations[conversation_id].extend([
            {
                "role": "user",
                "content": request.message,
                "timestamp": datetime.now().isoformat()
            },
            {
                "role": "assistant",
                "content": result["answer"],
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "confidence": result.get("confidence", 0.0),
                    "query_type": result.get("query_type", "unknown"),
                    "response_time": response_time
                }
            }
        ])
        
        # Prepare response
        response = ChatResponse(
            answer=result["answer"],
            conversation_id=conversation_id,
            confidence=result.get("confidence", 0.0),
            query_type=result.get("query_type", "unknown"),
            sources=result.get("sources", []),
            reasoning=result.get("reasoning", []) if request.include_reasoning else [],
            response_time=response_time,
            metadata=result.get("metadata", {})
        )
        
        # Log successful request
        logger.info(f"✅ Chat request processed: {len(request.message)} chars, {response_time:.2f}s")
        
        return response
        
    except Exception as e:
        logger.error(f"❌ Error processing chat request: {e}")
        
        # Return error response
        error_response = ChatResponse(
            answer="I apologize, but I encountered an error processing your request. Please try again.",
            conversation_id=conversation_id,
            confidence=0.0,
            query_type="error",
            sources=[],
            reasoning=[f"Error: {str(e)}"] if request.include_reasoning else [],
            response_time=time.time() - start_time_request,
            metadata={"error": True, "error_message": str(e)}
        )
        
        return error_response

@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation history"""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "conversation_id": conversation_id,
        "messages": conversations[conversation_id],
        "message_count": len(conversations[conversation_id])
    }

@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation"""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    del conversations[conversation_id]
    return {"message": "Conversation deleted successfully"}

@app.post("/reset")
async def reset_chatbot():
    """Reset the chatbot (clear conversations)"""
    global conversations, chatbot_instance
    
    conversations.clear()
    
    if chatbot_instance:
        try:
            chatbot_instance.reset_conversation()
            logger.info("🔄 Chatbot reset successfully")
            return {"message": "Chatbot reset successfully"}
        except Exception as e:
            logger.error(f"❌ Error resetting chatbot: {e}")
            raise HTTPException(status_code=500, detail="Failed to reset chatbot")
    else:
        raise HTTPException(status_code=503, detail="Chatbot not initialized")

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"❌ Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
            "timestamp": datetime.now().isoformat()
        }
    )

def main():
    """Run the API server"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Hikma Chatbot API Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    parser.add_argument("--log-level", default="info", help="Log level")
    
    args = parser.parse_args()
    
    logger.info(f"🚀 Starting Hikma Chatbot API on {args.host}:{args.port}")
    
    uvicorn.run(
        "api_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level=args.log_level,
        access_log=True
    )

if __name__ == "__main__":
    main()
