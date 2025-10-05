"""
Main Application Orchestrator for Hikma Pharmaceuticals Chatbot
Integrates all components: data ingestion, RAG, and multi-agent system
"""

import os
from pathlib import Path
import logging
from typing import Dict, List, Optional, Any
from langchain_ollama import ChatOllama
from langchain.schema import Document
from loguru import logger
import json
import time
from datetime import datetime

from data_ingestion import AdvancedDataIngestion, DocumentChunk
from agents import MultiAgentOrchestrator
from advanced_rag import AdvancedRAGPipeline

class HikmaChatbot:
    """Main chatbot orchestrator with advanced capabilities"""
    
    def __init__(
        self, 
        data_dir: str, 
        persist_dir: str = "./chroma_db",
        model_name: str = "llama3.1:8b"
    ):
        self.data_dir = Path(data_dir)
        self.persist_dir = Path(persist_dir)
        self.model_name = model_name
        
        # Ensure directories exist
        self.persist_dir.mkdir(exist_ok=True)
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Core components
        self.ingestion = None
        self.rag_pipeline = None
        self.agent_system = None
        self.datasets = {}
        
        # Conversation management
        self.conversation_history = []
        self.session_metadata = {
            "session_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "start_time": datetime.now(),
            "total_queries": 0,
            "avg_response_time": 0.0
        }
        
        logger.info(f"HikmaChatbot initialized with model: {model_name}")
    
    def _initialize_llm(self) -> ChatOllama:
        """Initialize the language model"""
        try:
            llm = ChatOllama(
                model=self.model_name,
                temperature=0.1,  # Low temperature for factual accuracy
                num_ctx=8192,     # Large context window
                num_predict=512,  # Reasonable response length
                top_p=0.9,
                top_k=40
            )
            
            # Test the connection
            test_response = llm.invoke("Hello")
            logger.success(f"LLM initialized successfully: {self.model_name}")
            return llm
            
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            logger.warning("Make sure Ollama is running and the model is installed:")
            logger.warning(f"ollama pull {self.model_name}")
            raise
    
    def setup(self, force_rebuild: bool = False) -> bool:
        """Initialize all components with comprehensive setup"""
        try:
            logger.info("🚀 Starting Hikma Chatbot Setup...")
            setup_start = time.time()
            
            # Phase 1: Data Ingestion
            logger.info("📊 Phase 1: Advanced data ingestion...")
            self.ingestion = AdvancedDataIngestion(str(self.data_dir))
            
            # Check for cached processed data
            processed_data_path = self.persist_dir / "processed_documents.json"
            
            if processed_data_path.exists() and not force_rebuild:
                logger.info("Loading cached processed documents...")
                documents = self._load_cached_documents(processed_data_path)
                self.datasets = self.ingestion.load_medical_datasets()
            else:
                logger.info("Processing all data sources...")
                doc_chunks = self.ingestion.process_all_data()
                self.datasets = self.ingestion.datasets
                
                # Convert to LangChain documents
                documents = [
                    Document(page_content=chunk.content, metadata=chunk.metadata)
                    for chunk in doc_chunks
                ]
                
                # Cache the processed documents
                self._cache_processed_documents(doc_chunks, processed_data_path)
            
            logger.success(f"✅ Data ingestion complete: {len(documents)} documents")
            
            # Phase 2: Build Advanced RAG Pipeline
            logger.info("🔍 Phase 2: Building advanced RAG pipeline...")
            self.rag_pipeline = AdvancedRAGPipeline(
                documents, 
                persist_dir=str(self.persist_dir / "rag_store")
            )
            
            logger.success("✅ RAG pipeline ready")
            
            # Phase 3: Initialize Multi-Agent System
            logger.info("🤖 Phase 3: Initializing multi-agent system...")
            self.agent_system = MultiAgentOrchestrator(
                self.llm, 
                self.rag_pipeline.retriever,
                self.datasets
            )
            
            logger.success("✅ Multi-agent system ready")
            
            # Phase 4: System Health Check
            logger.info("🔧 Phase 4: System health check...")
            health_status = self._health_check()
            
            if health_status["overall_health"] == "healthy":
                setup_time = time.time() - setup_start
                logger.success(f"🎉 Setup complete in {setup_time:.2f} seconds!")
                
                # Log system statistics
                self._log_system_stats()
                return True
            else:
                logger.error("❌ System health check failed")
                logger.error(f"Issues: {health_status['issues']}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Setup failed: {e}")
            return False
    
    def _load_cached_documents(self, cache_path: Path) -> List[Document]:
        """Load cached processed documents"""
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cached_data = json.load(f)
            
            documents = []
            for item in cached_data:
                doc = Document(
                    page_content=item['content'],
                    metadata=item['metadata']
                )
                documents.append(doc)
            
            logger.info(f"Loaded {len(documents)} cached documents")
            return documents
            
        except Exception as e:
            logger.error(f"Failed to load cached documents: {e}")
            return []
    
    def _cache_processed_documents(self, doc_chunks: List[DocumentChunk], cache_path: Path):
        """Cache processed documents for faster startup"""
        try:
            cache_data = []
            for chunk in doc_chunks:
                cache_data.append({
                    'content': chunk.content,
                    'metadata': chunk.metadata,
                    'chunk_id': chunk.chunk_id
                })
            
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Cached {len(doc_chunks)} processed documents")
            
        except Exception as e:
            logger.error(f"Failed to cache documents: {e}")
    
    def _health_check(self) -> Dict[str, Any]:
        """Comprehensive system health check"""
        health_status = {
            "overall_health": "healthy",
            "issues": [],
            "components": {}
        }
        
        # Check LLM
        try:
            test_response = self.llm.invoke("Test")
            health_status["components"]["llm"] = "healthy"
        except Exception as e:
            health_status["components"]["llm"] = "unhealthy"
            health_status["issues"].append(f"LLM error: {e}")
        
        # Check RAG pipeline
        try:
            test_results = self.rag_pipeline.retrieve_with_context("test query", top_k=1)
            health_status["components"]["rag"] = "healthy"
        except Exception as e:
            health_status["components"]["rag"] = "unhealthy"
            health_status["issues"].append(f"RAG error: {e}")
        
        # Check agent system
        try:
            # Simple test without full execution
            if self.agent_system and self.agent_system.graph:
                health_status["components"]["agents"] = "healthy"
            else:
                raise Exception("Agent system not properly initialized")
        except Exception as e:
            health_status["components"]["agents"] = "unhealthy"
            health_status["issues"].append(f"Agent system error: {e}")
        
        # Check datasets
        if self.datasets:
            health_status["components"]["datasets"] = f"healthy ({len(self.datasets)} datasets)"
        else:
            health_status["components"]["datasets"] = "no datasets loaded"
            health_status["issues"].append("No datasets available")
        
        # Overall health assessment
        if health_status["issues"]:
            health_status["overall_health"] = "degraded" if len(health_status["issues"]) < 3 else "unhealthy"
        
        return health_status
    
    def _log_system_stats(self):
        """Log comprehensive system statistics"""
        stats = {
            "documents": len(self.rag_pipeline.retriever.documents),
            "datasets": len(self.datasets),
            "model": self.model_name,
            "session_id": self.session_metadata["session_id"]
        }
        
        # Get retriever stats
        if hasattr(self.rag_pipeline.retriever, 'get_document_stats'):
            retriever_stats = self.rag_pipeline.retriever.get_document_stats()
            stats.update(retriever_stats)
        
        logger.info("📊 System Statistics:")
        for key, value in stats.items():
            logger.info(f"  • {key}: {value}")
    
    def chat(
        self, 
        user_input: str, 
        include_reasoning: bool = False,
        max_retries: int = 2
    ) -> Dict[str, Any]:
        """Main chat interface with enhanced error handling"""
        start_time = time.time()
        
        try:
            # Input validation
            if not user_input or not user_input.strip():
                return self._create_error_response("Empty query provided")
            
            user_input = user_input.strip()
            
            # Update conversation history
            self.conversation_history.append({
                "role": "user", 
                "content": user_input,
                "timestamp": datetime.now().isoformat()
            })
            
            # Extract conversation context
            conversation_context = [
                msg["content"] for msg in self.conversation_history[-6:]
                if msg["role"] == "user"
            ][:-1]  # Exclude current query
            
            # Execute multi-agent workflow with retries
            result = None
            last_error = None
            
            for attempt in range(max_retries + 1):
                try:
                    result = self.agent_system.run(
                        user_input, 
                        conversation_context=conversation_context
                    )
                    break
                except Exception as e:
                    last_error = e
                    if attempt < max_retries:
                        logger.warning(f"Attempt {attempt + 1} failed, retrying: {e}")
                        time.sleep(1)
                    else:
                        logger.error(f"All attempts failed: {e}")
            
            if result is None:
                return self._create_error_response(f"Failed after {max_retries + 1} attempts: {last_error}")
            
            # Process response
            response_time = time.time() - start_time
            
            # Update conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": result["answer"],
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "confidence": result["confidence"],
                    "query_type": result.get("query_type", "unknown"),
                    "response_time": response_time,
                    "sources_count": len(result.get("sources", []))
                }
            })
            
            # Update session metadata
            self.session_metadata["total_queries"] += 1
            self.session_metadata["avg_response_time"] = (
                (self.session_metadata["avg_response_time"] * (self.session_metadata["total_queries"] - 1) + response_time) /
                self.session_metadata["total_queries"]
            )
            
            # Prepare enhanced response
            enhanced_result = {
                **result,
                "response_time": response_time,
                "session_info": {
                    "query_count": self.session_metadata["total_queries"],
                    "avg_response_time": self.session_metadata["avg_response_time"]
                }
            }
            
            # Add reasoning if requested
            if not include_reasoning and "reasoning" in enhanced_result:
                del enhanced_result["reasoning"]
            
            logger.info(f"Query processed in {response_time:.2f}s with confidence {result['confidence']:.2%}")
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return self._create_error_response(str(e))
    
    def _create_error_response(self, error_message: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            "answer": f"I apologize, but I encountered an error: {error_message}. Please try rephrasing your question or contact support.",
            "confidence": 0.0,
            "sources": [],
            "reasoning": [f"Error: {error_message}"],
            "query_type": "error",
            "response_time": 0.0,
            "metadata": {"error": True, "error_message": error_message}
        }
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary of current conversation"""
        user_queries = [msg for msg in self.conversation_history if msg["role"] == "user"]
        assistant_responses = [msg for msg in self.conversation_history if msg["role"] == "assistant"]
        
        query_types = {}
        total_confidence = 0.0
        confidence_count = 0
        
        for response in assistant_responses:
            if "metadata" in response:
                query_type = response["metadata"].get("query_type", "unknown")
                query_types[query_type] = query_types.get(query_type, 0) + 1
                
                confidence = response["metadata"].get("confidence", 0)
                if confidence > 0:
                    total_confidence += confidence
                    confidence_count += 1
        
        return {
            "session_id": self.session_metadata["session_id"],
            "total_exchanges": len(user_queries),
            "avg_confidence": total_confidence / confidence_count if confidence_count > 0 else 0,
            "query_types": query_types,
            "avg_response_time": self.session_metadata["avg_response_time"],
            "session_duration": (datetime.now() - self.session_metadata["start_time"]).total_seconds()
        }
    
    def export_conversation(self, filepath: Optional[str] = None) -> str:
        """Export conversation history to JSON"""
        if filepath is None:
            filepath = f"conversation_{self.session_metadata['session_id']}.json"
        
        export_data = {
            "session_metadata": {
                **self.session_metadata,
                "start_time": self.session_metadata["start_time"].isoformat(),
                "export_time": datetime.now().isoformat()
            },
            "conversation_history": self.conversation_history,
            "summary": self.get_conversation_summary()
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.success(f"Conversation exported to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return ""
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
        self.session_metadata = {
            "session_id": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "start_time": datetime.now(),
            "total_queries": 0,
            "avg_response_time": 0.0
        }
        logger.info("Conversation history reset")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "health": self._health_check(),
            "session": self.session_metadata,
            "conversation_summary": self.get_conversation_summary(),
            "system_stats": {
                "documents": len(self.rag_pipeline.retriever.documents) if self.rag_pipeline else 0,
                "datasets": len(self.datasets),
                "model": self.model_name
            }
        }


# CLI Interface
def main():
    """Command-line interface for the chatbot"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║  🏥 HikmaBot - Advanced Pharmaceutical Intelligence Assistant ║
    ║  Powered by Multi-Agent RAG Architecture                     ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Get configuration
    data_dir = input("📁 Enter data directory path [Data sets]: ").strip() or "Data sets"
    model_name = input("🤖 Enter Ollama model name [llama3.1:8b]: ").strip() or "llama3.1:8b"
    
    # Initialize chatbot
    print("\n🚀 Initializing HikmaBot...")
    bot = HikmaChatbot(data_dir, model_name=model_name)
    
    if not bot.setup():
        print("❌ Setup failed. Please check the logs and try again.")
        return
    
    print("\n✅ HikmaBot is ready!")
    print("💡 Commands: 'exit' to quit, 'export' to save conversation, 'status' for system info, 'reset' to clear history\n")
    
    try:
        while True:
            user_input = input("🧑 You: ").strip()
            
            if not user_input:
                continue
            elif user_input.lower() == 'exit':
                print("👋 Thank you for using HikmaBot! Goodbye!")
                break
            elif user_input.lower() == 'export':
                filepath = bot.export_conversation()
                print(f"✅ Conversation exported to: {filepath}")
                continue
            elif user_input.lower() == 'status':
                status = bot.get_system_status()
                print(f"\n📊 System Status:")
                print(f"  • Health: {status['health']['overall_health']}")
                print(f"  • Total Queries: {status['conversation_summary']['total_exchanges']}")
                print(f"  • Avg Response Time: {status['session']['avg_response_time']:.2f}s")
                print(f"  • Documents: {status['system_stats']['documents']}")
                continue
            elif user_input.lower() == 'reset':
                bot.reset_conversation()
                print("🔄 Conversation history cleared")
                continue
            elif user_input.lower().startswith('help'):
                print("""
🆘 HikmaBot Help:
  • Ask about Hikma products, medicines, side effects
  • Track shipments (format: SHIPXXX)
  • Compare products or get company information
  • Commands: exit, export, status, reset, help
                """)
                continue
            
            # Process query
            print("🤔 Thinking...")
            result = bot.chat(user_input, include_reasoning=False)
            
            # Display response
            print(f"\n🤖 HikmaBot: {result['answer']}")
            print(f"\n📊 Confidence: {result['confidence']:.1%} | "
                  f"Type: {result.get('query_type', 'unknown')} | "
                  f"Time: {result.get('response_time', 0):.2f}s")
            
            if result.get('sources'):
                print(f"📚 Sources: {', '.join(result['sources'][:3])}")
                if len(result['sources']) > 3:
                    print(f"    ... and {len(result['sources']) - 3} more")
            
            # Optional: Show reasoning
            show_reasoning = input("\n🧠 Show reasoning trace? (y/n): ").lower().strip()
            if show_reasoning == 'y' and result.get('reasoning'):
                print("\n🔍 Reasoning Trace:")
                for i, step in enumerate(result['reasoning'], 1):
                    print(f"  {i}. {step}")
            
            print()  # Empty line for readability
            
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        logger.error(f"CLI error: {e}")
        print(f"❌ An error occurred: {e}")


if __name__ == "__main__":
    main()
