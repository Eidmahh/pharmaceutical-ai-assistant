#!/usr/bin/env python3
"""
Simplified FastAPI server for testing the React frontend
This version works without the full chatbot dependencies
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
import uvicorn
import time
import uuid
from datetime import datetime
import random

# Initialize FastAPI app
app = FastAPI(
    title="Hikma Pharmaceuticals Chatbot API (Test Mode)",
    description="Simplified API for testing the React frontend",
    version="1.0.0-test",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for testing
conversations: Dict[str, List[Dict[str, Any]]] = {}
start_time = time.time()
request_count = 0

# Request/Response models
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    include_reasoning: bool = False
    max_retries: int = 2

class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    confidence: float
    query_type: str
    sources: List[str] = []
    reasoning: List[str] = []
    response_time: float
    metadata: Dict[str, Any] = {}

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str
    chatbot_ready: bool
    uptime: float

# Sample responses for testing
SAMPLE_RESPONSES = {
    "greeting": [
        "Hello! I'm your Hikma Pharmaceuticals AI assistant. How can I help you today?",
        "Welcome to Hikma! I'm here to assist you with pharmaceutical information and inquiries.",
        "Hi there! I'm ready to help you with questions about Hikma's products and services."
    ],
    "product": [
        "Hikma offers over 800 high-quality pharmaceutical products across multiple therapeutic areas including oncology, pain management, and critical care.",
        "Our product portfolio includes generics, injectables, and branded pharmaceuticals. What specific product information are you looking for?",
        "We specialize in injectable medicines, generic pharmaceuticals, and branded products for the MENA region."
    ],
    "company": [
        "Hikma Pharmaceuticals was founded in 1978 and is headquartered in London, UK. We're a global pharmaceutical company with operations across North America, MENA, and Europe.",
        "With nearly 50 years of experience, Hikma has grown to become a leading pharmaceutical company with over 8,000 employees worldwide.",
        "Hikma's mission is to provide high-quality, affordable medicines to patients who need them most."
    ],
    "medical": [
        "For specific medical information, please consult with a healthcare provider. I can provide general pharmaceutical information about our products.",
        "⚠️ Medical Disclaimer: This information is for educational purposes only. Always consult with a healthcare provider for medical advice.",
        "I can help with general product information, but for medical advice, please speak with a qualified healthcare professional."
    ],
    "shipment": [
        "For shipment tracking, please provide your tracking number. Our logistics team ensures timely delivery of pharmaceutical products worldwide.",
        "Hikma maintains a robust supply chain network to ensure reliable delivery of medicines to healthcare providers.",
        "📦 Shipment information: Please provide your tracking number for specific shipment details."
    ],
    "default": [
        "Thank you for your question about Hikma Pharmaceuticals. Could you please provide more specific details about what you're looking for?",
        "I'm here to help with information about Hikma's products, services, and company information. What would you like to know?",
        "How can I assist you with Hikma Pharmaceuticals today? I can help with product information, company details, and general inquiries."
    ]
}

def get_response_category(message: str) -> str:
    """Determine response category based on message content"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings']):
        return "greeting"
    elif any(word in message_lower for word in ['product', 'medicine', 'drug', 'pharmaceutical']):
        return "product"
    elif any(word in message_lower for word in ['company', 'hikma', 'about', 'history']):
        return "company"
    elif any(word in message_lower for word in ['medical', 'dosage', 'side effect', 'treatment']):
        return "medical"
    elif any(word in message_lower for word in ['shipment', 'tracking', 'delivery', 'ship']):
        return "shipment"
    else:
        return "default"

def generate_mock_response(message: str, include_reasoning: bool = False) -> Dict[str, Any]:
    """Generate a mock response for testing"""
    category = get_response_category(message)
    response_text = random.choice(SAMPLE_RESPONSES[category])
    
    # Add Arabic response for Arabic messages
    if any(char in message for char in 'أبتثجحخدذرزسشصضطظعغفقكلمنهوي'):
        arabic_responses = {
            "greeting": "مرحباً! أنا مساعدك الافتراضي في شركة حكمة للأدوية. كيف يمكنني مساعدتك اليوم؟",
            "product": "تقدم حكمة أكثر من 800 منتج دوائي عالي الجودة في مختلف المجالات العلاجية.",
            "company": "تأسست شركة حكمة للأدوية عام 1978 ومقرها الرئيسي في لندن، المملكة المتحدة.",
            "default": "شكراً لسؤالك حول شركة حكمة للأدوية. كيف يمكنني مساعدتك؟"
        }
        response_text = arabic_responses.get(category, arabic_responses["default"])
    
    # Simulate processing time
    response_time = random.uniform(0.5, 2.0)
    
    result = {
        "answer": response_text,
        "confidence": random.uniform(0.7, 0.95),
        "query_type": category,
        "sources": [
            "Hikma Product Catalog 2024",
            "Company Information Database",
            "Pharmaceutical Guidelines"
        ][:random.randint(1, 3)],
        "response_time": response_time,
        "metadata": {
            "model": "test-mode",
            "category": category,
            "test_mode": True
        }
    }
    
    if include_reasoning:
        result["reasoning"] = [
            f"1. Analyzed query type: {category}",
            f"2. Selected appropriate response template",
            f"3. Generated response with {result['confidence']:.1%} confidence",
            f"4. Processing completed in {response_time:.2f} seconds"
        ]
    
    return result

@app.get("/")
async def root():
    return {
        "message": "Hikma Pharmaceuticals Chatbot API (Test Mode)",
        "version": "1.0.0-test",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "note": "This is a simplified test server for frontend development"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    uptime = time.time() - start_time
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version="1.0.0-test",
        chatbot_ready=True,
        uptime=uptime
    )

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    global request_count
    request_count += 1
    
    # Generate or use existing conversation ID
    conversation_id = request.conversation_id or str(uuid.uuid4())
    
    # Initialize conversation if new
    if conversation_id not in conversations:
        conversations[conversation_id] = []
    
    # Simulate processing delay
    await asyncio.sleep(random.uniform(0.5, 1.5))
    
    # Generate mock response
    result = generate_mock_response(request.message, request.include_reasoning)
    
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
            "metadata": result["metadata"]
        }
    ])
    
    return ChatResponse(
        answer=result["answer"],
        conversation_id=conversation_id,
        confidence=result["confidence"],
        query_type=result["query_type"],
        sources=result["sources"],
        reasoning=result.get("reasoning", []),
        response_time=result["response_time"],
        metadata=result["metadata"]
    )

@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "conversation_id": conversation_id,
        "messages": conversations[conversation_id],
        "message_count": len(conversations[conversation_id])
    }

@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    del conversations[conversation_id]
    return {"message": "Conversation deleted successfully"}

@app.post("/reset")
async def reset_chatbot():
    global conversations
    conversations.clear()
    return {"message": "Chatbot reset successfully"}

@app.get("/status")
async def system_status():
    return {
        "health": {
            "overall_health": "healthy",
            "components": {
                "api": "healthy",
                "test_mode": "active"
            }
        },
        "conversation_summary": {
            "total_conversations": len(conversations),
            "total_messages": sum(len(conv) for conv in conversations.values()),
            "avg_response_time": 1.2,
            "session_duration": time.time() - start_time,
            "total_exchanges": request_count,
            "avg_confidence": 0.85,
            "query_types": {"greeting": 20, "product": 35, "company": 25, "medical": 15, "other": 5}
        },
        "performance_metrics": {
            "uptime": time.time() - start_time,
            "request_count": request_count,
            "avg_response_time": 1.2,
            "test_mode": True
        }
    }

if __name__ == "__main__":
    import asyncio
    import argparse
    
    parser = argparse.ArgumentParser(description="Hikma Chatbot Test API Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    
    args = parser.parse_args()
    
    print(f"🚀 Starting Hikma Test API on {args.host}:{args.port}")
    print("📝 This is a simplified test server for frontend development")
    print("🌐 API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "simple_api_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )
