"""Vector store service for managing embeddings and document retrieval."""

from abc import ABC, abstractmethod
from typing import List, Optional
from langchain_community.vectorstores import FAISS
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path
import os
from app.config import settings


class IVectorStore(ABC):
    """Interface for vector store operations."""
    
    @abstractmethod
    def load_or_create(self, pdf_path: Optional[str] = None) -> None:
        """Load existing vector store or create from PDF."""
        pass
    
    @abstractmethod
    def search(self, query: str, k: int = 4) -> List[str]:
        """Search for similar documents."""
        pass
    
    @abstractmethod
    def get_vectorstore(self):
        """Get the underlying vector store object."""
        pass


class FAISSVectorStore(IVectorStore):
    """FAISS-based vector store implementation."""
    
    def __init__(self):
        """Initialize FAISS vector store."""
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model
        )
        self.vectorstore: Optional[FAISS] = None
        self.vector_store_path = settings.vector_store_path
    
    def load_or_create(self, pdf_path: Optional[str] = None) -> None:
        """
        Load existing vector store or create from PDF.
        
        Args:
            pdf_path: Path to PDF file to create embeddings from
        """
        # Create directory if it doesn't exist
        vector_dir = os.path.dirname(self.vector_store_path)
        if vector_dir:
            os.makedirs(vector_dir, exist_ok=True)
        
        # Try to load existing vector store
        if os.path.exists(self.vector_store_path) and os.path.isdir(self.vector_store_path) and os.listdir(self.vector_store_path):
            try:
                self.vectorstore = FAISS.load_local(
                    self.vector_store_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                print(f"Loaded existing vector store from {self.vector_store_path}")
                return
            except Exception as e:
                print(f"Error loading vector store: {e}. Creating new one...")
        
        # Create new vector store from PDF
        if pdf_path and os.path.exists(pdf_path):
            self._create_from_pdf(pdf_path)
        elif settings.pdf_data_path and os.path.exists(settings.pdf_data_path):
            self._create_from_pdf(settings.pdf_data_path)
        else:
            raise ValueError(
                "No PDF path provided and no existing vector store found. "
                "Please provide a PDF file path."
            )
    
    def _create_from_pdf(self, pdf_path: str) -> None:
        """
        Create vector store from PDF file.
        
        Args:
            pdf_path: Path to PDF file
        """
        print(f"Creating vector store from PDF: {pdf_path}")
        
        # Load PDF
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        chunks = text_splitter.split_documents(documents)
        
        # Create embeddings and vector store
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        
        # Save vector store
        self.vectorstore.save_local(self.vector_store_path)
        print(f"Vector store created and saved to {self.vector_store_path}")
    
    def search(self, query: str, k: int = 4) -> List[str]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of document contents
        """
        if not self.vectorstore:
            raise ValueError("Vector store not initialized. Call load_or_create() first.")
        
        docs = self.vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in docs]
    
    def get_vectorstore(self):
        """
        Get the underlying vector store object.
        
        Returns:
            FAISS vector store object
        """
        return self.vectorstore

