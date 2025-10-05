"""
Advanced Data Ingestion Pipeline for Hikma Pharmaceuticals Chatbot
Handles multiple data sources with intelligent chunking and structure preservation
"""

import pymupdf
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional
import re
import logging
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import CSVLoader
import camelot
import datetime
import json
from dataclasses import dataclass
from loguru import logger

@dataclass
class DocumentChunk:
    """Structured document chunk with metadata"""
    content: str
    metadata: Dict[str, Any]
    chunk_id: Optional[str] = None
    embedding: Optional[List[float]] = None

class AdvancedDataIngestion:
    """Novel multi-source data processor with intelligent chunking"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.logger = logger
        self.processed_docs = []
        self.datasets = {}
        
        # Ensure data directory exists
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Data directory {data_dir} not found")
            
        logger.info(f"Initialized data ingestion for: {self.data_dir}")
    
    def extract_pdf_with_structure(self, pdf_path: str) -> List[DocumentChunk]:
        """Extract PDFs preserving structure (headers, tables, metadata)"""
        try:
            doc = pymupdf.open(pdf_path)
            documents = []
            
            logger.info(f"Processing PDF: {pdf_path} ({len(doc)} pages)")
            
            for page_num, page in enumerate(doc):
                # Extract text with layout information
                text_blocks = page.get_text("blocks")
                
                # Extract tables separately using Camelot if possible
                try:
                    tables = camelot.read_pdf(pdf_path, pages=str(page_num+1))
                except Exception as e:
                    logger.warning(f"Could not extract tables from page {page_num+1}: {e}")
                    tables = []
                
                # Process text blocks
                for block in text_blocks:
                    if len(block) >= 5:  # Valid block structure
                        x0, y0, x1, y1, content, block_no, block_type = block[:7]
                        
                        if not content.strip():
                            continue
                            
                        # Classify block type (header, body, table)
                        font_size = self._estimate_font_size(content)
                        block_class = self._classify_block(content, font_size)
                        
                        chunk = DocumentChunk(
                            content=content.strip(),
                            metadata={
                                'source': pdf_path,
                                'source_type': 'pdf',
                                'page': page_num + 1,
                                'block_type': block_class,
                                'font_size': font_size,
                                'doc_type': self._classify_document_type(pdf_path),
                                'coordinates': {'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1},
                                'block_number': block_no
                            }
                        )
                        documents.append(chunk)
                
                # Add tables as separate chunks
                for table_num, table in enumerate(tables):
                    if not table.df.empty:
                        table_content = self._format_table_content(table.df)
                        chunk = DocumentChunk(
                            content=table_content,
                            metadata={
                                'source': pdf_path,
                                'source_type': 'pdf_table',
                                'page': page_num + 1,
                                'block_type': 'table',
                                'table_num': table_num,
                                'doc_type': self._classify_document_type(pdf_path),
                                'table_shape': table.df.shape
                            }
                        )
                        documents.append(chunk)
            
            doc.close()
            logger.success(f"Extracted {len(documents)} chunks from {pdf_path}")
            return documents
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            return []
    
    def _format_table_content(self, df: pd.DataFrame) -> str:
        """Format table content for better retrieval"""
        # Create a more readable table format
        table_str = f"Table with {df.shape[0]} rows and {df.shape[1]} columns:\n"
        table_str += "Columns: " + ", ".join(df.columns.tolist()) + "\n\n"
        
        # Add first few rows as examples
        for idx, row in df.head(5).iterrows():
            row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
            table_str += f"Row {idx + 1}: {row_str}\n"
        
        if len(df) > 5:
            table_str += f"... and {len(df) - 5} more rows\n"
        
        return table_str
    
    def _classify_document_type(self, pdf_path: str) -> str:
        """Classify document type based on filename"""
        filename = Path(pdf_path).name.lower()
        if 'catalog' in filename:
            return 'hikma_catalog'
        elif 'api' in filename or 'pharmaceuticals' in filename:
            return 'hikma_api'
        elif 'hikma' in filename:
            return 'hikma_general'
        else:
            return 'unknown'
    
    def _classify_block(self, text: str, font_size: float) -> str:
        """Classify text blocks intelligently"""
        text_stripped = text.strip()
        
        # Header detection
        if font_size > 14 or text_stripped.isupper() and len(text_stripped) < 100:
            return 'header'
        
        # Table detection
        if '|' in text or '\t' in text or text.count('  ') > 3:
            return 'table'
        
        # List item detection
        if re.match(r'^\d+\.|\•|\-|\*', text_stripped):
            return 'list_item'
        
        # Product code detection (common in pharma docs)
        if re.match(r'^[A-Z0-9\-]+\s+[A-Z]', text_stripped):
            return 'product_code'
        
        return 'body'
    
    def _estimate_font_size(self, text: str) -> float:
        """Estimate font size heuristically"""
        if text.isupper() and len(text) < 100:
            return 16.0
        elif text.strip().endswith(':') and len(text) < 50:
            return 14.0
        return 12.0
    
    def load_medical_datasets(self) -> Dict[str, pd.DataFrame]:
        """Load and preprocess all medical datasets"""
        datasets = {}
        
        try:
            # DrugBank vocabulary
            drugbank_path = self.data_dir / 'drugbank_all_drugbank_vocabulary.csv' / 'drugbank vocabulary.csv'
            if drugbank_path.exists():
                datasets['drugbank'] = pd.read_csv(drugbank_path)
                logger.info(f"Loaded DrugBank: {len(datasets['drugbank'])} records")
            
            # SIDER (Side Effects)
            sider_path = self.data_dir / 'meddra_all_se.tsv' / 'meddra_all_se.tsv'
            if sider_path.exists():
                datasets['sider'] = pd.read_csv(
                    sider_path,
                    sep='\t',
                    header=None,
                    names=['STITCH_ID', 'UMLS_CUI', 'MedDRA_Type', 
                           'UMLS_Concept', 'Side_Effect']
                )
                logger.info(f"Loaded SIDER: {len(datasets['sider'])} records")
            
            # UCI Drug Reviews
            reviews_path = self.data_dir / 'archive (1)' / 'drugsComTrain_raw.csv'
            if reviews_path.exists():
                datasets['reviews'] = pd.read_csv(reviews_path)
                logger.info(f"Loaded Drug Reviews: {len(datasets['reviews'])} records")
            
            # Medicine Dataset
            medicine_path = self.data_dir / 'archive (2)' / 'medicine_dataset.csv'
            if medicine_path.exists():
                datasets['medicine'] = pd.read_csv(medicine_path)
                logger.info(f"Loaded Medicine Dataset: {len(datasets['medicine'])} records")
            
            # FDA Orange Book Products
            fda_path = self.data_dir / 'EOBZIP_2025_08' / 'products.csv'
            if fda_path.exists():
                datasets['fda_products'] = pd.read_csv(fda_path, sep='~', encoding='latin-1', low_memory=False)
                logger.info(f"Loaded FDA Products: {len(datasets['fda_products'])} records")
            
            # NDC Product data
            ndc_path = self.data_dir / 'ndctext' / 'product.csv'
            if ndc_path.exists():
                datasets['ndc_products'] = pd.read_csv(ndc_path, low_memory=False)
                logger.info(f"Loaded NDC Products: {len(datasets['ndc_products'])} records")
            
            # Create dummy shipment data if it doesn't exist
            self._ensure_shipment_data(datasets)
            
        except Exception as e:
            logger.error(f"Error loading datasets: {e}")
        
        self.datasets = datasets
        logger.success(f"Loaded {len(datasets)} datasets successfully")
        return datasets
    
    def _ensure_shipment_data(self, datasets: Dict[str, pd.DataFrame]):
        """Create or load shipment data"""
        shipments_path = self.data_dir / 'shipments.csv'
        
        if not shipments_path.exists():
            logger.info("Creating dummy shipment data...")
            shipments = self._create_dummy_shipments()
            shipments.to_csv(shipments_path, index=False)
        else:
            shipments = pd.read_csv(shipments_path)
        
        datasets['shipments'] = shipments
        logger.info(f"Loaded Shipments: {len(shipments)} records")
    
    def _create_dummy_shipments(self) -> pd.DataFrame:
        """Create realistic dummy shipment data"""
        import random
        
        # Realistic pharmaceutical products
        products = [
            'Ondansetron 4mg/2mL', 'Morphine Sulfate 10mg/mL', 'Lorazepam 2mg/mL',
            'Heparin 5000 units/mL', 'Fentanyl 50mcg/mL', 'Midazolam 5mg/mL',
            'Propofol 10mg/mL', 'Rocuronium 10mg/mL', 'Succinylcholine 20mg/mL',
            'Epinephrine 1mg/mL', 'Atropine 0.1mg/mL', 'Neostigmine 0.5mg/mL'
        ]
        
        statuses = ['Shipped', 'In Transit', 'Delivered', 'Processing', 'Delayed', 'On Hold']
        destinations = [
            'Johns Hopkins Hospital', 'Mayo Clinic', 'Cleveland Clinic',
            'Mass General Hospital', 'UCLA Medical Center', 'Mercy Hospital',
            'St. Mary\'s Medical Center', 'Regional Medical Center',
            'Community Hospital', 'University Hospital'
        ]
        
        shipments_data = []
        for i in range(1, 101):  # Create 100 shipments
            shipment = {
                'shipment_id': f'SHIP{str(i).zfill(3)}',
                'product': random.choice(products),
                'status': random.choice(statuses),
                'delivery_date': (datetime.date.today() + datetime.timedelta(days=random.randint(-30, 30))).isoformat(),
                'destination': random.choice(destinations),
                'quantity': random.randint(50, 500),
                'tracking_number': f'HK{random.randint(100000, 999999)}',
                'priority': random.choice(['Standard', 'Urgent', 'Emergency']),
                'temperature_controlled': random.choice([True, False])
            }
            shipments_data.append(shipment)
        
        return pd.DataFrame(shipments_data)
    
    def adaptive_chunking(self, documents: List[DocumentChunk]) -> List[DocumentChunk]:
        """Context-aware chunking based on document structure"""
        chunked_docs = []
        
        for doc in documents:
            block_type = doc.metadata.get('block_type', 'body')
            
            # Different chunking strategies based on content type
            if block_type in ['table', 'product_code']:
                # Keep tables and product codes intact
                chunked_docs.append(doc)
                
            elif block_type == 'header':
                # Headers: keep with following context
                chunked_docs.append(doc)
                
            elif block_type == 'list_item':
                # List items: smaller chunks
                chunks = self._split_text(doc.content, chunk_size=300, chunk_overlap=50)
                for i, chunk in enumerate(chunks):
                    new_doc = DocumentChunk(
                        content=chunk,
                        metadata={
                            **doc.metadata,
                            'chunk_id': f"{doc.metadata.get('source', 'unknown')}_{i}",
                            'total_chunks': len(chunks),
                            'chunk_index': i
                        }
                    )
                    chunked_docs.append(new_doc)
                    
            else:
                # Body text: semantic chunking
                chunks = self._split_text(doc.content, chunk_size=800, chunk_overlap=100)
                for i, chunk in enumerate(chunks):
                    new_doc = DocumentChunk(
                        content=chunk,
                        metadata={
                            **doc.metadata,
                            'chunk_id': f"{doc.metadata.get('source', 'unknown')}_{i}",
                            'total_chunks': len(chunks),
                            'chunk_index': i
                        }
                    )
                    chunked_docs.append(new_doc)
        
        logger.info(f"Adaptive chunking: {len(documents)} -> {len(chunked_docs)} chunks")
        return chunked_docs
    
    def _split_text(self, text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
        """Split text using RecursiveCharacterTextSplitter"""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
        )
        return splitter.split_text(text)
    
    def create_dataset_documents(self) -> List[DocumentChunk]:
        """Convert dataset records to searchable documents"""
        documents = []
        
        for dataset_name, df in self.datasets.items():
            logger.info(f"Processing dataset: {dataset_name}")
            
            if dataset_name == 'drugbank':
                documents.extend(self._process_drugbank(df))
            elif dataset_name == 'sider':
                documents.extend(self._process_sider(df))
            elif dataset_name == 'reviews':
                documents.extend(self._process_reviews(df))
            elif dataset_name == 'medicine':
                documents.extend(self._process_medicine(df))
            elif dataset_name == 'fda_products':
                documents.extend(self._process_fda_products(df))
            elif dataset_name == 'ndc_products':
                documents.extend(self._process_ndc_products(df))
            elif dataset_name == 'shipments':
                documents.extend(self._process_shipments(df))
        
        logger.success(f"Created {len(documents)} dataset documents")
        return documents
    
    def _process_drugbank(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process DrugBank vocabulary data"""
        documents = []
        for _, row in df.head(1000).iterrows():  # Limit for performance
            content = f"""
Drug: {row.get('Common name', 'N/A')}
DrugBank ID: {row.get('DrugBank ID', 'N/A')}
CAS Number: {row.get('CAS', 'N/A')}
Synonyms: {row.get('Synonyms', 'N/A')}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'drugbank_vocabulary',
                    'source_type': 'database',
                    'drug_name': row.get('Common name', 'Unknown'),
                    'drugbank_id': row.get('DrugBank ID', 'N/A'),
                    'doc_type': 'drug_info'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_sider(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process SIDER side effects data"""
        documents = []
        # Group by drug and aggregate side effects
        grouped = df.groupby('STITCH_ID')['Side_Effect'].apply(list).head(500)
        
        for stitch_id, side_effects in grouped.items():
            content = f"""
Drug ID: {stitch_id}
Side Effects: {', '.join(side_effects[:10])}  # Limit to top 10
Total Side Effects Reported: {len(side_effects)}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'sider_side_effects',
                    'source_type': 'database',
                    'stitch_id': stitch_id,
                    'side_effect_count': len(side_effects),
                    'doc_type': 'side_effects'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_reviews(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process drug reviews data"""
        documents = []
        # Sample high-rated reviews for key drugs
        high_rated = df[df['rating'] >= 8].head(200)
        
        for _, row in high_rated.iterrows():
            content = f"""
Drug: {row.get('drugName', 'Unknown')}
Condition: {row.get('condition', 'N/A')}
Rating: {row.get('rating', 'N/A')}/10
Review: {row.get('review', 'No review')[:500]}...
Date: {row.get('date', 'N/A')}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'drug_reviews',
                    'source_type': 'database',
                    'drug_name': row.get('drugName', 'Unknown'),
                    'condition': row.get('condition', 'N/A'),
                    'rating': row.get('rating', 0),
                    'doc_type': 'user_review'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_medicine(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process medicine dataset"""
        documents = []
        for _, row in df.head(1000).iterrows():
            # Extract side effects and uses
            side_effects = []
            uses = []
            
            for col in df.columns:
                if col.startswith('sideEffect') and pd.notna(row[col]):
                    side_effects.append(str(row[col]))
                elif col.startswith('use') and pd.notna(row[col]):
                    uses.append(str(row[col]))
            
            content = f"""
Medicine: {row.get('name', 'Unknown')}
Therapeutic Class: {row.get('Therapeutic Class', 'N/A')}
Chemical Class: {row.get('Chemical Class', 'N/A')}
Action Class: {row.get('Action Class', 'N/A')}
Habit Forming: {row.get('Habit Forming', 'N/A')}
Side Effects: {', '.join(side_effects[:10])}
Uses: {', '.join(uses)}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'medicine_dataset',
                    'source_type': 'database',
                    'medicine_name': row.get('name', 'Unknown'),
                    'therapeutic_class': row.get('Therapeutic Class', 'N/A'),
                    'doc_type': 'medicine_info'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_fda_products(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process FDA Orange Book products"""
        documents = []
        for _, row in df.head(500).iterrows():
            content = f"""
Ingredient: {row.get('Ingredient', 'Unknown')}
Trade Name: {row.get('Trade_Name', 'N/A')}
Applicant: {row.get('Applicant_Full_Name', 'N/A')}
Strength: {row.get('Strength', 'N/A')}
Route: {row.get('Route', 'N/A')}
Approval Date: {row.get('Approval_Date', 'N/A')}
Application Type: {row.get('Appl_Type', 'N/A')}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'fda_orange_book',
                    'source_type': 'database',
                    'ingredient': row.get('Ingredient', 'Unknown'),
                    'trade_name': row.get('Trade_Name', 'N/A'),
                    'applicant': row.get('Applicant_Full_Name', 'N/A'),
                    'doc_type': 'fda_approval'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_ndc_products(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process NDC product data"""
        documents = []
        for _, row in df.head(500).iterrows():
            content = f"""
Product: {row.get('PROPRIETARYNAME', 'Unknown')}
Generic Name: {row.get('NONPROPRIETARYNAME', 'N/A')}
NDC: {row.get('PRODUCTNDC', 'N/A')}
Dosage Form: {row.get('DOSAGEFORMNAME', 'N/A')}
Route: {row.get('ROUTENAME', 'N/A')}
Strength: {row.get('ACTIVE_NUMERATOR_STRENGTH', 'N/A')} {row.get('ACTIVE_INGRED_UNIT', '')}
Labeler: {row.get('LABELERNAME', 'N/A')}
Marketing Category: {row.get('MARKETINGCATEGORYNAME', 'N/A')}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'ndc_products',
                    'source_type': 'database',
                    'product_name': row.get('PROPRIETARYNAME', 'Unknown'),
                    'generic_name': row.get('NONPROPRIETARYNAME', 'N/A'),
                    'ndc': row.get('PRODUCTNDC', 'N/A'),
                    'doc_type': 'ndc_product'
                }
            )
            documents.append(doc)
        
        return documents
    
    def _process_shipments(self, df: pd.DataFrame) -> List[DocumentChunk]:
        """Process shipment data"""
        documents = []
        for _, row in df.iterrows():
            content = f"""
Shipment ID: {row.get('shipment_id', 'Unknown')}
Product: {row.get('product', 'N/A')}
Status: {row.get('status', 'N/A')}
Destination: {row.get('destination', 'N/A')}
Quantity: {row.get('quantity', 'N/A')}
Delivery Date: {row.get('delivery_date', 'N/A')}
Priority: {row.get('priority', 'Standard')}
Temperature Controlled: {row.get('temperature_controlled', False)}
Tracking Number: {row.get('tracking_number', 'N/A')}
"""
            
            doc = DocumentChunk(
                content=content.strip(),
                metadata={
                    'source': 'shipments',
                    'source_type': 'database',
                    'shipment_id': row.get('shipment_id', 'Unknown'),
                    'product': row.get('product', 'N/A'),
                    'status': row.get('status', 'N/A'),
                    'doc_type': 'shipment'
                }
            )
            documents.append(doc)
        
        return documents
    
    def process_all_data(self) -> List[DocumentChunk]:
        """Process all data sources and return combined documents"""
        all_documents = []
        
        # Process PDFs
        logger.info("Processing PDF documents...")
        for pdf_file in self.data_dir.glob("*.pdf"):
            pdf_docs = self.extract_pdf_with_structure(str(pdf_file))
            chunked_pdf_docs = self.adaptive_chunking(pdf_docs)
            all_documents.extend(chunked_pdf_docs)
        
        # Load and process datasets
        logger.info("Loading medical datasets...")
        self.load_medical_datasets()
        
        # Create dataset documents
        logger.info("Creating dataset documents...")
        dataset_docs = self.create_dataset_documents()
        all_documents.extend(dataset_docs)
        
        logger.success(f"Total processed documents: {len(all_documents)}")
        return all_documents
    
    def save_processed_data(self, documents: List[DocumentChunk], output_path: str):
        """Save processed documents to JSON for later use"""
        output_data = []
        for doc in documents:
            output_data.append({
                'content': doc.content,
                'metadata': doc.metadata,
                'chunk_id': doc.chunk_id
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.success(f"Saved {len(documents)} documents to {output_path}")


if __name__ == "__main__":
    # Test the ingestion pipeline
    ingestion = AdvancedDataIngestion("Data sets")
    documents = ingestion.process_all_data()
    ingestion.save_processed_data(documents, "processed_documents.json")
