"""
Advanced RAG Implementation with Hybrid Retrieval
Combines semantic search, keyword search, and cross-encoder reranking
"""

from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from langchain.schema import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS, Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain.retrievers.contextual_compression import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from sentence_transformers import SentenceTransformer, CrossEncoder
from rank_bm25 import BM25Okapi
import pickle
from pathlib import Path
from loguru import logger
import chromadb
from chromadb.config import Settings
from dataclasses import dataclass
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

@dataclass
class RetrievalResult:
    """Enhanced retrieval result with confidence scoring"""
    document: Document
    score: float
    retrieval_method: str
    metadata: Dict[str, Any]

class QueryProcessor:
    """Advanced query processing and expansion"""
    
    def __init__(self):
        self.medical_terms = self._load_medical_terms()
        self.pharma_abbreviations = self._load_pharma_abbreviations()
    
    def _load_medical_terms(self) -> Dict[str, List[str]]:
        """Load medical terminology mappings"""
        return {
            'pain': ['analgesic', 'analgesia', 'pain relief', 'nociception'],
            'infection': ['antibiotic', 'antimicrobial', 'bactericidal', 'antiseptic'],
            'inflammation': ['anti-inflammatory', 'NSAID', 'corticosteroid'],
            'nausea': ['antiemetic', 'anti-nausea', 'emesis'],
            'cancer': ['oncology', 'chemotherapy', 'antineoplastic', 'tumor'],
            'heart': ['cardiac', 'cardiovascular', 'cardio'],
            'blood': ['hematology', 'coagulation', 'anticoagulant', 'hemostasis']
        }
    
    def _load_pharma_abbreviations(self) -> Dict[str, str]:
        """Load pharmaceutical abbreviations"""
        return {
            'mg': 'milligram',
            'ml': 'milliliter',
            'mcg': 'microgram',
            'iu': 'international unit',
            'bid': 'twice daily',
            'tid': 'three times daily',
            'qid': 'four times daily',
            'prn': 'as needed',
            'po': 'by mouth',
            'iv': 'intravenous',
            'im': 'intramuscular',
            'sc': 'subcutaneous'
        }
    
    def expand_query(self, query: str) -> List[str]:
        """Expand query with synonyms and related terms"""
        expanded_queries = [query]
        query_lower = query.lower()
        
        # Add medical term expansions
        for term, synonyms in self.medical_terms.items():
            if term in query_lower:
                for synonym in synonyms:
                    expanded_queries.append(query_lower.replace(term, synonym))
        
        # Expand abbreviations
        for abbrev, full_form in self.pharma_abbreviations.items():
            if abbrev in query_lower:
                expanded_queries.append(query_lower.replace(abbrev, full_form))
        
        return list(set(expanded_queries))
    
    def extract_filters(self, query: str) -> Dict[str, Any]:
        """Extract metadata filters from natural language query"""
        filters = {}
        
        # Extract drug names (capitalized words)
        drug_pattern = r'\b[A-Z][a-z]+(?:in|ol|ide|ine|ate)\b'
        drugs = re.findall(drug_pattern, query)
        if drugs:
            filters['drug_names'] = drugs
        
        # Extract dosage information
        dosage_pattern = r'(\d+(?:\.\d+)?)\s*(mg|ml|mcg|iu)'
        dosages = re.findall(dosage_pattern, query.lower())
        if dosages:
            filters['dosages'] = dosages
        
        # Extract document types
        if 'side effect' in query.lower():
            filters['doc_type'] = 'side_effects'
        elif 'shipment' in query.lower() or 'track' in query.lower():
            filters['doc_type'] = 'shipment'
        elif 'review' in query.lower():
            filters['doc_type'] = 'user_review'
        
        return filters

class HybridRetriever:
    """Advanced hybrid retrieval system with multiple search strategies"""
    
    def __init__(self, documents: List[Document], persist_dir: str = "./vector_store"):
        self.documents = documents
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(exist_ok=True)
        
        # Initialize query processor
        self.query_processor = QueryProcessor()
        
        # Initialize embeddings with GPU support
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cuda'},  # GPU enabled
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Initialize cross-encoder for reranking
        self.cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        
        # Build retrievers
        self._build_vector_store()
        self._build_bm25_retriever()
        self._build_ensemble_retriever()
        
        logger.success("Hybrid retriever initialized successfully")
    
    def _build_vector_store(self):
        """Build FAISS vector store for semantic search"""
        try:
            # Try to load existing vector store
            vector_store_path = self.persist_dir / "faiss_index"
            if vector_store_path.exists():
                logger.info("Loading existing FAISS vector store...")
                self.vector_store = FAISS.load_local(
                    str(vector_store_path), 
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            else:
                logger.info("Building new FAISS vector store...")
                self.vector_store = FAISS.from_documents(
                    self.documents,
                    self.embeddings
                )
                # Save for future use
                self.vector_store.save_local(str(vector_store_path))
            
            # Create retriever
            self.dense_retriever = self.vector_store.as_retriever(
                search_type="similarity_score_threshold",
                search_kwargs={
                    "k": 15,
                    "score_threshold": 0.3
                }
            )
            
            logger.success(f"FAISS vector store ready with {len(self.documents)} documents")
            
        except Exception as e:
            logger.error(f"Error building vector store: {e}")
            # Fallback to basic vector store
            self.vector_store = FAISS.from_documents(self.documents, self.embeddings)
            self.dense_retriever = self.vector_store.as_retriever(search_kwargs={"k": 15})
    
    def _build_bm25_retriever(self):
        """Build BM25 retriever for keyword search"""
        try:
            bm25_path = self.persist_dir / "bm25_retriever.pkl"
            
            if bm25_path.exists():
                logger.info("Loading existing BM25 retriever...")
                with open(bm25_path, 'rb') as f:
                    self.sparse_retriever = pickle.load(f)
            else:
                logger.info("Building new BM25 retriever...")
                self.sparse_retriever = BM25Retriever.from_documents(self.documents)
                self.sparse_retriever.k = 15
                
                # Save for future use
                with open(bm25_path, 'wb') as f:
                    pickle.dump(self.sparse_retriever, f)
            
            logger.success("BM25 retriever ready")
            
        except Exception as e:
            logger.error(f"Error building BM25 retriever: {e}")
            self.sparse_retriever = BM25Retriever.from_documents(self.documents)
            self.sparse_retriever.k = 15
    
    def _build_ensemble_retriever(self):
        """Build ensemble retriever combining dense and sparse"""
        self.ensemble_retriever = EnsembleRetriever(
            retrievers=[self.dense_retriever, self.sparse_retriever],
            weights=[0.6, 0.4]  # Favor semantic search slightly
        )
    
    def get_relevant_documents(
        self, 
        query: str, 
        top_k: int = 5,
        use_reranking: bool = True,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[RetrievalResult]:
        """Main retrieval method with multiple strategies"""
        
        # Process query
        expanded_queries = self.query_processor.expand_query(query)
        extracted_filters = self.query_processor.extract_filters(query)
        
        # Merge filters
        if filters:
            extracted_filters.update(filters)
        
        # Multi-strategy retrieval
        all_results = []
        
        # 1. Ensemble retrieval (primary)
        ensemble_docs = self._retrieve_with_ensemble(expanded_queries[0], top_k * 2)
        for doc in ensemble_docs:
            all_results.append(RetrievalResult(
                document=doc,
                score=0.8,  # Base score for ensemble
                retrieval_method="ensemble",
                metadata={"query_expansion": False}
            ))
        
        # 2. Query expansion retrieval
        if len(expanded_queries) > 1:
            for exp_query in expanded_queries[1:3]:  # Limit expansions
                exp_docs = self._retrieve_with_ensemble(exp_query, top_k)
                for doc in exp_docs:
                    all_results.append(RetrievalResult(
                        document=doc,
                        score=0.6,  # Lower score for expanded queries
                        retrieval_method="expansion",
                        metadata={"original_query": query, "expanded_query": exp_query}
                    ))
        
        # 3. Metadata filtering
        if extracted_filters:
            filtered_docs = self._filter_by_metadata(all_results, extracted_filters)
            all_results = filtered_docs
        
        # 4. Deduplication
        unique_results = self._deduplicate_results(all_results)
        
        # 5. Cross-encoder reranking
        if use_reranking and len(unique_results) > top_k:
            reranked_results = self._rerank_with_cross_encoder(query, unique_results, top_k)
            return reranked_results
        
        # Return top results
        return sorted(unique_results, key=lambda x: x.score, reverse=True)[:top_k]
    
    def _retrieve_with_ensemble(self, query: str, k: int) -> List[Document]:
        """Retrieve using ensemble method"""
        try:
            return self.ensemble_retriever.get_relevant_documents(query)[:k]
        except Exception as e:
            logger.warning(f"Ensemble retrieval failed: {e}")
            # Fallback to vector store only
            return self.dense_retriever.get_relevant_documents(query)[:k]
    
    def _filter_by_metadata(
        self, 
        results: List[RetrievalResult], 
        filters: Dict[str, Any]
    ) -> List[RetrievalResult]:
        """Filter results based on metadata"""
        filtered = []
        
        for result in results:
            doc_metadata = result.document.metadata
            include = True
            
            # Filter by document type
            if 'doc_type' in filters:
                if doc_metadata.get('doc_type') != filters['doc_type']:
                    include = False
            
            # Filter by drug names
            if 'drug_names' in filters:
                doc_content = result.document.page_content.lower()
                if not any(drug.lower() in doc_content for drug in filters['drug_names']):
                    include = False
            
            # Filter by source type
            if 'source_type' in filters:
                if doc_metadata.get('source_type') != filters['source_type']:
                    include = False
            
            if include:
                # Boost score for filtered results
                result.score *= 1.2
                filtered.append(result)
        
        return filtered
    
    def _deduplicate_results(self, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Remove duplicate documents based on content similarity"""
        if not results:
            return results
        
        unique_results = []
        seen_content = set()
        
        for result in results:
            # Use first 100 characters as fingerprint
            content_fingerprint = hash(result.document.page_content[:100])
            
            if content_fingerprint not in seen_content:
                seen_content.add(content_fingerprint)
                unique_results.append(result)
        
        return unique_results
    
    def _rerank_with_cross_encoder(
        self, 
        query: str, 
        results: List[RetrievalResult], 
        top_k: int
    ) -> List[RetrievalResult]:
        """Rerank results using cross-encoder"""
        try:
            # Prepare query-document pairs
            pairs = [(query, result.document.page_content) for result in results]
            
            # Get cross-encoder scores
            scores = self.cross_encoder.predict(pairs)
            
            # Update scores and sort
            for i, result in enumerate(results):
                result.score = float(scores[i])
                result.retrieval_method = "cross_encoder_reranked"
            
            # Sort by score and return top_k
            reranked = sorted(results, key=lambda x: x.score, reverse=True)
            return reranked[:top_k]
            
        except Exception as e:
            logger.warning(f"Cross-encoder reranking failed: {e}")
            return sorted(results, key=lambda x: x.score, reverse=True)[:top_k]
    
    def similarity_search_with_score(
        self, 
        query: str, 
        k: int = 5
    ) -> List[Tuple[Document, float]]:
        """Direct similarity search with scores"""
        return self.vector_store.similarity_search_with_score(query, k=k)
    
    def add_documents(self, documents: List[Document]):
        """Add new documents to the retriever"""
        # Add to vector store
        self.vector_store.add_documents(documents)
        
        # Rebuild BM25 with all documents
        all_docs = self.documents + documents
        self.sparse_retriever = BM25Retriever.from_documents(all_docs)
        self.sparse_retriever.k = 15
        
        # Update ensemble
        self._build_ensemble_retriever()
        
        # Update document list
        self.documents.extend(documents)
        
        logger.info(f"Added {len(documents)} new documents to retriever")
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Get statistics about the document collection"""
        stats = {
            "total_documents": len(self.documents),
            "document_types": {},
            "source_types": {},
            "avg_content_length": 0
        }
        
        total_length = 0
        for doc in self.documents:
            # Document type stats
            doc_type = doc.metadata.get('doc_type', 'unknown')
            stats["document_types"][doc_type] = stats["document_types"].get(doc_type, 0) + 1
            
            # Source type stats
            source_type = doc.metadata.get('source_type', 'unknown')
            stats["source_types"][source_type] = stats["source_types"].get(source_type, 0) + 1
            
            # Content length
            total_length += len(doc.page_content)
        
        stats["avg_content_length"] = total_length / len(self.documents) if self.documents else 0
        
        return stats

class AdvancedRAGPipeline:
    """Complete RAG pipeline with advanced features"""
    
    def __init__(self, documents: List[Document], persist_dir: str = "./rag_store"):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(exist_ok=True)
        
        # Initialize retriever
        self.retriever = HybridRetriever(documents, str(self.persist_dir / "vector_store"))
        
        # Initialize conversation memory
        self.conversation_history = []
        
        logger.success("Advanced RAG pipeline initialized")
    
    def retrieve_with_context(
        self, 
        query: str, 
        conversation_context: Optional[List[str]] = None,
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """Retrieve documents with conversation context"""
        
        # Incorporate conversation context
        if conversation_context:
            context_query = " ".join(conversation_context[-3:]) + " " + query
        else:
            context_query = query
        
        # Retrieve documents
        results = self.retriever.get_relevant_documents(
            context_query, 
            top_k=top_k,
            use_reranking=True
        )
        
        # Add to conversation history
        self.conversation_history.append(query)
        
        return results
    
    def get_sources_summary(self, results: List[RetrievalResult]) -> Dict[str, Any]:
        """Generate summary of sources used"""
        sources = {}
        for result in results:
            source = result.document.metadata.get('source', 'unknown')
            if source not in sources:
                sources[source] = {
                    'count': 0,
                    'avg_score': 0.0,
                    'doc_types': set()
                }
            
            sources[source]['count'] += 1
            sources[source]['avg_score'] += result.score
            sources[source]['doc_types'].add(
                result.document.metadata.get('doc_type', 'unknown')
            )
        
        # Calculate averages and convert sets to lists
        for source_info in sources.values():
            source_info['avg_score'] /= source_info['count']
            source_info['doc_types'] = list(source_info['doc_types'])
        
        return sources
    
    def explain_retrieval(self, query: str, results: List[RetrievalResult]) -> str:
        """Generate explanation of retrieval process"""
        explanation = f"For query '{query}', I searched through {len(self.retriever.documents)} documents.\n\n"
        
        explanation += f"Found {len(results)} relevant documents using:\n"
        methods = set(result.retrieval_method for result in results)
        for method in methods:
            count = sum(1 for r in results if r.retrieval_method == method)
            explanation += f"- {method.replace('_', ' ').title()}: {count} documents\n"
        
        explanation += f"\nTop sources:\n"
        sources = self.get_sources_summary(results)
        for source, info in list(sources.items())[:3]:
            explanation += f"- {Path(source).name}: {info['count']} documents (avg score: {info['avg_score']:.2f})\n"
        
        return explanation


if __name__ == "__main__":
    # Test the RAG system
    from src.data_ingestion import AdvancedDataIngestion, DocumentChunk
    from langchain.schema import Document
    
    # Load test documents
    ingestion = AdvancedDataIngestion("Data sets")
    doc_chunks = ingestion.process_all_data()
    
    # Convert to LangChain documents
    documents = [
        Document(page_content=chunk.content, metadata=chunk.metadata)
        for chunk in doc_chunks[:100]  # Limit for testing
    ]
    
    # Initialize RAG pipeline
    rag = AdvancedRAGPipeline(documents)
    
    # Test queries
    test_queries = [
        "What are the side effects of Ondansetron?",
        "Track shipment SHIP001",
        "Hikma oncology products",
        "Morphine dosage information"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        results = rag.retrieve_with_context(query)
        print(f"📄 Found {len(results)} relevant documents")
        
        for i, result in enumerate(results[:2]):
            print(f"\n{i+1}. Score: {result.score:.3f} | Method: {result.retrieval_method}")
            print(f"Content: {result.document.page_content[:200]}...")
        
        print(f"\n💡 {rag.explain_retrieval(query, results)}")
