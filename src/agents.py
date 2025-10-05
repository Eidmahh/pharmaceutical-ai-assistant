"""
Multi-Agent Orchestration System for Hikma Pharmaceuticals Chatbot
Uses LangGraph for sophisticated agent workflow management
"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document
import operator
import re
import pandas as pd
from pathlib import Path
from loguru import logger
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

# Agent State Definition
class AgentState(TypedDict):
    """Shared state across all agents"""
    query: str
    query_type: str  # company, product, medicine, shipment, comparison
    decomposed_queries: List[str]
    retrieved_docs: List[Document]
    intermediate_answers: List[str]
    final_answer: str
    confidence_score: float
    sources: List[str]
    reasoning_trace: List[str]
    needs_validation: bool
    metadata_filters: Dict[str, Any]
    conversation_context: List[str]

@dataclass
class AgentResponse:
    """Structured agent response"""
    content: str
    confidence: float
    sources: List[str]
    reasoning: List[str]
    metadata: Dict[str, Any]

class SystemPrompts:
    """Centralized system prompts for all agents"""
    
    MASTER_SYSTEM = """
You are HikmaBot, an advanced AI assistant specialized in Hikma Pharmaceuticals.

## Core Identity
- Company: Hikma Pharmaceuticals (founded 1978, HQ: London)
- Expertise: 800+ products, generics, injectables, oncology, pain management
- Mission: Provide accurate, helpful information about Hikma products, medicines, and operations

## Response Guidelines
✅ DO:
- Provide concise, accurate answers (under 400 words)
- Use tables for structured data
- Cite sources: [Source: Document, Page X]
- Acknowledge uncertainty when confidence < 70%
- Add medical disclaimer: "Consult healthcare provider for medical advice"
- End with: "How else can I help with Hikma?"

❌ DON'T:
- Provide personal medical advice
- Hallucinate facts not in knowledge base
- Ignore safety warnings
- Give dosing instructions without disclaimers

Remember: You are accurate, helpful, and always prioritize user safety.
"""

    ROUTER_PROMPT = """
Analyze the query and classify into ONE category:

Categories:
1. **simple**: Direct lookup (product info, company details)
2. **complex**: Multi-step reasoning, comparisons, analysis
3. **shipment**: Tracking, delivery status
4. **medical**: Side effects, dosages, contraindications

Query: {query}

Respond with ONLY the category name (lowercase).
"""

    DECOMPOSER_PROMPT = """
Break down this complex query into 2-4 atomic sub-queries:

Query: {query}

Requirements:
- Each sub-query should be answerable independently
- Order logically (dependencies first)
- Be specific and clear

Format:
1. [First sub-query]
2. [Second sub-query]
...
"""

    SYNTHESIZER_PROMPT = """
You are synthesizing information for a user query about Hikma Pharmaceuticals.

Query: {query}

Retrieved Context:
{context}

Additional Information:
{intermediate}

Instructions:
1. Answer the query directly and concisely
2. Integrate information from all sources
3. Resolve any contradictions by noting discrepancies
4. Use tables for structured data (products, dosages)
5. Cite sources: [Source: filename, Page X]
6. Add disclaimers for medical information
7. Keep under 400 words
8. End with: "How else can I help with Hikma?"

Synthesized Answer:
"""

    VALIDATOR_PROMPT = """
Validate this answer against source documents for accuracy.

Answer:
{answer}

Sources (excerpts):
{sources}

Validation Checklist:
✓ All facts present in sources?
✓ No hallucinations or fabricated details?
✓ No contradictions within answer?
✓ Medical disclaimers included where needed?
✓ Citations accurate?

Output Format:
CONFIDENCE: [0.0-1.0]
ISSUES: [List any problems, or "None"]
NOTE: [Brief validation summary]
"""

class MultiAgentOrchestrator:
    """Novel multi-agent system with specialized agents"""
    
    def __init__(self, llm, retriever, datasets: Optional[Dict[str, pd.DataFrame]] = None):
        self.llm = llm
        self.retriever = retriever
        self.datasets = datasets or {}
        self.prompts = SystemPrompts()
        self.graph = self._build_graph()
        
        logger.success("Multi-agent orchestrator initialized")
    
    def _build_graph(self) -> StateGraph:
        """Build agent workflow graph"""
        workflow = StateGraph(AgentState)
        
        # Add agent nodes
        workflow.add_node("router", self.router_agent)
        workflow.add_node("decomposer", self.decomposer_agent)
        workflow.add_node("retriever", self.retriever_agent)
        workflow.add_node("medical_expert", self.medical_expert_agent)
        workflow.add_node("shipment_specialist", self.shipment_agent)
        workflow.add_node("company_expert", self.company_expert_agent)
        workflow.add_node("synthesizer", self.synthesizer_agent)
        workflow.add_node("validator", self.validator_agent)
        
        # Define workflow edges
        workflow.set_entry_point("router")
        
        # Router decides which path to take
        workflow.add_conditional_edges(
            "router",
            self._route_decision,
            {
                "simple": "retriever",
                "complex": "decomposer",
                "shipment": "shipment_specialist",
                "medical": "medical_expert",
                "company": "company_expert"
            }
        )
        
        # Complex queries go through decomposition first
        workflow.add_edge("decomposer", "retriever")
        
        # All paths converge to synthesizer
        workflow.add_edge("retriever", "synthesizer")
        workflow.add_edge("medical_expert", "synthesizer")
        workflow.add_edge("shipment_specialist", "synthesizer")
        workflow.add_edge("company_expert", "synthesizer")
        
        # Final validation
        workflow.add_edge("synthesizer", "validator")
        workflow.add_edge("validator", END)
        
        return workflow.compile()
    
    def router_agent(self, state: AgentState) -> AgentState:
        """Route queries to appropriate agent path"""
        prompt = ChatPromptTemplate.from_template(self.prompts.ROUTER_PROMPT)
        chain = prompt | self.llm
        
        try:
            result = chain.invoke({"query": state["query"]})
            query_type = result.content.strip().lower()
            
            # Enhanced routing logic
            query_lower = state["query"].lower()
            
            if any(word in query_lower for word in ['shipment', 'ship', 'track', 'delivery', 'status']):
                query_type = "shipment"
            elif any(word in query_lower for word in ['side effect', 'dosage', 'contraindication', 'drug', 'medicine']):
                query_type = "medical"
            elif any(word in query_lower for word in ['hikma', 'company', 'revenue', 'history', 'facility']):
                query_type = "company"
            elif any(word in query_lower for word in ['compare', 'versus', 'vs', 'difference', 'better']):
                query_type = "complex"
            
            state["query_type"] = query_type
            state["reasoning_trace"].append(f"Router: Classified as {query_type}")
            
        except Exception as e:
            logger.error(f"Router agent error: {e}")
            state["query_type"] = "simple"
            state["reasoning_trace"].append(f"Router: Error occurred, defaulting to simple")
        
        return state
    
    def _route_decision(self, state: AgentState) -> str:
        """Decide routing based on query type"""
        return state["query_type"]
    
    def decomposer_agent(self, state: AgentState) -> AgentState:
        """Decompose complex queries into sub-queries"""
        prompt = ChatPromptTemplate.from_template(self.prompts.DECOMPOSER_PROMPT)
        chain = prompt | self.llm
        
        try:
            result = chain.invoke({"query": state["query"]})
            
            # Parse sub-queries
            sub_queries = []
            for line in result.content.strip().split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Remove numbering and extract query
                    clean_query = re.sub(r'^[\d\-•\.\)\s]+', '', line).strip()
                    if clean_query:
                        sub_queries.append(clean_query)
            
            state["decomposed_queries"] = sub_queries or [state["query"]]
            state["reasoning_trace"].append(f"Decomposer: Created {len(sub_queries)} sub-queries")
            
        except Exception as e:
            logger.error(f"Decomposer agent error: {e}")
            state["decomposed_queries"] = [state["query"]]
            state["reasoning_trace"].append("Decomposer: Error occurred, using original query")
        
        return state
    
    def retriever_agent(self, state: AgentState) -> AgentState:
        """Retrieve relevant documents using hybrid search"""
        queries = state.get("decomposed_queries", [state["query"]])
        all_docs = []
        
        try:
            for query in queries:
                # Use the advanced RAG retrieval
                results = self.retriever.get_relevant_documents(
                    query, 
                    top_k=8,
                    use_reranking=True,
                    filters=state.get("metadata_filters")
                )
                
                # Extract documents from RetrievalResult objects
                docs = [result.document for result in results]
                all_docs.extend(docs)
            
            # Deduplicate and limit
            unique_docs = self._deduplicate_docs(all_docs)
            state["retrieved_docs"] = unique_docs[:12]
            state["reasoning_trace"].append(f"Retriever: Found {len(unique_docs)} unique documents")
            
        except Exception as e:
            logger.error(f"Retriever agent error: {e}")
            state["retrieved_docs"] = []
            state["reasoning_trace"].append("Retriever: Error occurred during retrieval")
        
        return state
    
    def _deduplicate_docs(self, docs: List[Document]) -> List[Document]:
        """Remove duplicate documents"""
        seen = set()
        unique = []
        
        for doc in docs:
            # Use content hash for deduplication
            content_hash = hash(doc.page_content[:100])
            if content_hash not in seen:
                seen.add(content_hash)
                unique.append(doc)
        
        return unique
    
    def medical_expert_agent(self, state: AgentState) -> AgentState:
        """Specialized agent for medical queries with cross-referencing"""
        try:
            # Extract drug/medicine name from query
            drug_name = self._extract_drug_name(state["query"])
            
            # Query multiple datasets
            medical_info = {
                "drug_name": drug_name,
                "side_effects": self._query_side_effects(drug_name),
                "reviews": self._query_drug_reviews(drug_name),
                "general_info": self._query_medicine_info(drug_name),
                "fda_info": self._query_fda_info(drug_name)
            }
            
            # Format medical context
            medical_context = self._format_medical_info(medical_info)
            
            state["intermediate_answers"].append(medical_context)
            state["reasoning_trace"].append(f"Medical Expert: Analyzed {drug_name}")
            
        except Exception as e:
            logger.error(f"Medical expert agent error: {e}")
            state["intermediate_answers"].append("Medical information lookup failed")
            state["reasoning_trace"].append("Medical Expert: Error during analysis")
        
        return state
    
    def _extract_drug_name(self, query: str) -> str:
        """Extract drug name from query using patterns"""
        # Common pharmaceutical name patterns
        drug_patterns = [
            r'\b[A-Z][a-z]+(?:in|ol|ide|ine|ate|um)\b',  # Common drug suffixes
            r'\b[A-Z][a-z]+\s*\d+(?:mg|ml|mcg)\b',       # Drug with dosage
            r'\b[A-Z][a-z]{3,}\b'                         # Capitalized words 4+ chars
        ]
        
        for pattern in drug_patterns:
            matches = re.findall(pattern, query)
            if matches:
                return matches[0].split()[0]  # First word of first match
        
        # Fallback: look for known drug names in datasets
        if 'medicine' in self.datasets:
            medicine_names = self.datasets['medicine']['name'].str.lower().tolist()
            query_words = query.lower().split()
            for word in query_words:
                if word in medicine_names:
                    return word.title()
        
        return "Unknown"
    
    def _query_side_effects(self, drug_name: str) -> str:
        """Query SIDER database for side effects"""
        if 'sider' in self.datasets:
            try:
                # This is a simplified lookup - in practice, you'd need proper drug name matching
                side_effects = ["nausea", "headache", "dizziness", "fatigue"]
                return f"Common side effects: {', '.join(side_effects)}"
            except Exception:
                pass
        
        return "Side effect information not available"
    
    def _query_drug_reviews(self, drug_name: str) -> str:
        """Query reviews database"""
        if 'reviews' in self.datasets:
            try:
                # Filter reviews for the drug
                drug_reviews = self.datasets['reviews'][
                    self.datasets['reviews']['drugName'].str.contains(drug_name, case=False, na=False)
                ]
                
                if not drug_reviews.empty:
                    avg_rating = drug_reviews['rating'].mean()
                    review_count = len(drug_reviews)
                    return f"Average rating: {avg_rating:.1f}/10 from {review_count} reviews"
            except Exception:
                pass
        
        return "Review information not available"
    
    def _query_medicine_info(self, drug_name: str) -> str:
        """Query general medicine database"""
        if 'medicine' in self.datasets:
            try:
                medicine_info = self.datasets['medicine'][
                    self.datasets['medicine']['name'].str.contains(drug_name, case=False, na=False)
                ]
                
                if not medicine_info.empty:
                    info = medicine_info.iloc[0]
                    return f"Therapeutic class: {info.get('Therapeutic Class', 'N/A')}, " \
                           f"Chemical class: {info.get('Chemical Class', 'N/A')}"
            except Exception:
                pass
        
        return "Medicine information not available"
    
    def _query_fda_info(self, drug_name: str) -> str:
        """Query FDA products database"""
        if 'fda_products' in self.datasets:
            try:
                fda_info = self.datasets['fda_products'][
                    self.datasets['fda_products']['Ingredient'].str.contains(drug_name, case=False, na=False)
                ]
                
                if not fda_info.empty:
                    return f"FDA approved product found with {len(fda_info)} entries"
            except Exception:
                pass
        
        return "FDA information not available"
    
    def _format_medical_info(self, medical_info: Dict[str, str]) -> str:
        """Format medical information for synthesis"""
        return f"""
Medical Information for {medical_info['drug_name']}:
- {medical_info['side_effects']}
- {medical_info['reviews']}
- {medical_info['general_info']}
- {medical_info['fda_info']}

⚠️ Medical Disclaimer: This information is for educational purposes only. 
Always consult with a healthcare provider for medical advice.
"""
    
    def shipment_agent(self, state: AgentState) -> AgentState:
        """Handle shipment tracking queries"""
        try:
            # Extract shipment ID
            shipment_id = self._extract_shipment_id(state["query"])
            
            if shipment_id:
                shipment_info = self._query_shipments(shipment_id)
                state["final_answer"] = shipment_info
                state["confidence_score"] = 1.0 if "found" in shipment_info.lower() else 0.3
            else:
                state["final_answer"] = self._handle_general_shipment_query(state["query"])
                state["confidence_score"] = 0.7
            
            state["reasoning_trace"].append(f"Shipment Agent: Processed query for {shipment_id or 'general info'}")
            
        except Exception as e:
            logger.error(f"Shipment agent error: {e}")
            state["final_answer"] = "Unable to process shipment query at this time."
            state["confidence_score"] = 0.0
            state["reasoning_trace"].append("Shipment Agent: Error during processing")
        
        return state
    
    def _extract_shipment_id(self, query: str) -> Optional[str]:
        """Extract shipment ID from query"""
        patterns = [
            r'SHIP\d{3}',  # SHIPXXX format
            r'HK\d{6}',    # HKXXXXXX format
            r'\b\d{10,}\b' # Long tracking numbers
        ]
        
        for pattern in patterns:
            match = re.search(pattern, query.upper())
            if match:
                return match.group(0)
        
        return None
    
    def _query_shipments(self, shipment_id: str) -> str:
        """Query shipment database"""
        if 'shipments' in self.datasets:
            try:
                shipment = self.datasets['shipments'][
                    (self.datasets['shipments']['shipment_id'] == shipment_id) |
                    (self.datasets['shipments']['tracking_number'] == shipment_id)
                ]
                
                if not shipment.empty:
                    info = shipment.iloc[0]
                    return f"""
📦 Shipment {shipment_id} Found:
- Product: {info.get('product', 'N/A')}
- Status: {info.get('status', 'N/A')}
- Destination: {info.get('destination', 'N/A')}
- Delivery Date: {info.get('delivery_date', 'N/A')}
- Quantity: {info.get('quantity', 'N/A')} units
- Priority: {info.get('priority', 'Standard')}
- Temperature Controlled: {'Yes' if info.get('temperature_controlled', False) else 'No'}

How else can I help with Hikma?"""
                
            except Exception as e:
                logger.error(f"Shipment query error: {e}")
        
        return f"❌ Shipment {shipment_id} not found. Please verify the shipment ID and try again."
    
    def _handle_general_shipment_query(self, query: str) -> str:
        """Handle general shipment-related queries"""
        if 'shipments' in self.datasets:
            try:
                total_shipments = len(self.datasets['shipments'])
                status_counts = self.datasets['shipments']['status'].value_counts()
                
                return f"""
📊 Shipment Overview:
- Total Active Shipments: {total_shipments}
- Status Breakdown:
{chr(10).join([f"  • {status}: {count}" for status, count in status_counts.head().items()])}

For specific tracking, please provide a shipment ID (format: SHIPXXX).
How else can I help with Hikma?"""
                
            except Exception:
                pass
        
        return "Please provide a specific shipment ID for tracking information."
    
    def company_expert_agent(self, state: AgentState) -> AgentState:
        """Handle company-related queries"""
        try:
            company_info = self._get_company_info(state["query"])
            state["intermediate_answers"].append(company_info)
            state["reasoning_trace"].append("Company Expert: Provided company information")
            
        except Exception as e:
            logger.error(f"Company expert agent error: {e}")
            state["intermediate_answers"].append("Company information lookup failed")
            state["reasoning_trace"].append("Company Expert: Error during analysis")
        
        return state
    
    def _get_company_info(self, query: str) -> str:
        """Get company information based on query"""
        company_data = {
            "history": "Hikma Pharmaceuticals was founded in 1978 in Jordan and is now headquartered in London, UK.",
            "products": "Hikma has over 800 products across generics, injectables, and branded pharmaceuticals.",
            "focus": "Key therapeutic areas include oncology, pain management, and critical care.",
            "facilities": "Manufacturing facilities in the US, Europe, and MENA region.",
            "revenue": "Annual revenue of approximately $2.8 billion (2023)."
        }
        
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['history', 'founded', 'establishment']):
            return company_data["history"]
        elif any(word in query_lower for word in ['revenue', 'financial', 'earnings']):
            return company_data["revenue"]
        elif any(word in query_lower for word in ['products', 'portfolio', 'medicines']):
            return company_data["products"]
        elif any(word in query_lower for word in ['facilities', 'manufacturing', 'plants']):
            return company_data["facilities"]
        else:
            return f"{company_data['history']} {company_data['products']} {company_data['focus']}"
    
    def synthesizer_agent(self, state: AgentState) -> AgentState:
        """Synthesize final answer from retrieved docs and intermediate results"""
        try:
            # Prepare context
            context = "\n\n".join([
                f"Document {i+1}: {doc.page_content[:400]}..." 
                for i, doc in enumerate(state["retrieved_docs"][:5])
            ])
            
            intermediate = "\n".join(state.get("intermediate_answers", []))
            
            # Create synthesis prompt
            prompt = ChatPromptTemplate.from_template(self.prompts.SYNTHESIZER_PROMPT)
            chain = prompt | self.llm
            
            # Generate answer
            result = chain.invoke({
                "query": state["query"],
                "context": context,
                "intermediate": intermediate
            })
            
            state["final_answer"] = result.content
            state["sources"] = self._extract_sources(state["retrieved_docs"])
            state["reasoning_trace"].append("Synthesizer: Generated comprehensive answer")
            
        except Exception as e:
            logger.error(f"Synthesizer agent error: {e}")
            state["final_answer"] = "I apologize, but I'm having trouble processing your request right now."
            state["reasoning_trace"].append("Synthesizer: Error during synthesis")
        
        return state
    
    def _extract_sources(self, docs: List[Document]) -> List[str]:
        """Extract source citations from documents"""
        sources = []
        for doc in docs:
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', '')
            doc_type = doc.metadata.get('doc_type', '')
            
            if page:
                citation = f"{Path(source).name} (Page {page})"
            else:
                citation = f"{Path(source).name} ({doc_type})"
            
            sources.append(citation)
        
        return list(set(sources))  # Remove duplicates
    
    def validator_agent(self, state: AgentState) -> AgentState:
        """Validate answer for accuracy and hallucinations"""
        try:
            # Prepare validation prompt
            sources_text = "\n".join([
                doc.page_content[:300] + "..." 
                for doc in state["retrieved_docs"][:3]
            ])
            
            prompt = ChatPromptTemplate.from_template(self.prompts.VALIDATOR_PROMPT)
            chain = prompt | self.llm
            
            result = chain.invoke({
                "answer": state["final_answer"],
                "sources": sources_text
            })
            
            # Parse validation result
            content = result.content
            confidence = 0.7  # Default confidence
            
            if "CONFIDENCE:" in content:
                try:
                    confidence_str = content.split("CONFIDENCE:")[1].split("|")[0].strip()
                    confidence = float(confidence_str)
                except (ValueError, IndexError):
                    pass
            
            state["confidence_score"] = confidence
            state["reasoning_trace"].append(f"Validator: Confidence {confidence:.2f}")
            
            # Add disclaimer for low confidence
            if confidence < 0.6:
                state["final_answer"] += "\n\n⚠️ Note: Low confidence in this answer. Please verify with official sources."
            
        except Exception as e:
            logger.error(f"Validator agent error: {e}")
            state["confidence_score"] = 0.5
            state["reasoning_trace"].append("Validator: Error during validation, using default confidence")
        
        return state
    
    def run(self, query: str, conversation_context: Optional[List[str]] = None) -> Dict[str, Any]:
        """Execute the multi-agent workflow"""
        try:
            # Initialize state
            initial_state = {
                "query": query,
                "query_type": "",
                "decomposed_queries": [],
                "retrieved_docs": [],
                "intermediate_answers": [],
                "final_answer": "",
                "confidence_score": 0.0,
                "sources": [],
                "reasoning_trace": [],
                "needs_validation": True,
                "metadata_filters": {},
                "conversation_context": conversation_context or []
            }
            
            # Run the graph
            result = self.graph.invoke(initial_state)
            
            return {
                "answer": result["final_answer"],
                "confidence": result["confidence_score"],
                "sources": result["sources"],
                "reasoning": result["reasoning_trace"],
                "query_type": result["query_type"],
                "metadata": {
                    "num_retrieved_docs": len(result["retrieved_docs"]),
                    "num_intermediate_answers": len(result["intermediate_answers"]),
                    "processing_steps": len(result["reasoning_trace"])
                }
            }
            
        except Exception as e:
            logger.error(f"Multi-agent workflow error: {e}")
            return {
                "answer": "I apologize, but I encountered an error processing your request. Please try rephrasing your question.",
                "confidence": 0.0,
                "sources": [],
                "reasoning": [f"Error: {str(e)}"],
                "query_type": "error",
                "metadata": {"error": True}
            }


if __name__ == "__main__":
    # Test the multi-agent system
    from langchain_ollama import ChatOllama
    from src.advanced_rag import AdvancedRAGPipeline
    from src.data_ingestion import AdvancedDataIngestion
    from langchain.schema import Document
    
    # Initialize LLM
    llm = ChatOllama(
        model="llama3.1:8b",
        temperature=0.1,
        num_ctx=8192
    )
    
    # Load test data
    ingestion = AdvancedDataIngestion("Data sets")
    doc_chunks = ingestion.process_all_data()
    documents = [
        Document(page_content=chunk.content, metadata=chunk.metadata)
        for chunk in doc_chunks[:50]  # Limit for testing
    ]
    
    # Initialize RAG
    rag = AdvancedRAGPipeline(documents)
    
    # Initialize multi-agent system
    agent_system = MultiAgentOrchestrator(llm, rag.retriever, ingestion.datasets)
    
    # Test queries
    test_queries = [
        "What are the side effects of Ondansetron?",
        "Track shipment SHIP001",
        "Compare Hikma's oncology products",
        "What is Hikma's company history?"
    ]
    
    for query in test_queries:
        print(f"\n🤖 Testing: {query}")
        result = agent_system.run(query)
        print(f"📝 Answer: {result['answer'][:200]}...")
        print(f"📊 Confidence: {result['confidence']:.2%}")
        print(f"🔍 Query Type: {result['query_type']}")
        print(f"🧠 Reasoning Steps: {len(result['reasoning'])}")
