"""LLM service for generating responses using LangChain and LLAMA."""

from abc import ABC, abstractmethod
from typing import List, Optional
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain.callbacks.manager import CallbackManager
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from app.config import settings
from app.services.vector_store import IVectorStore
from app.utils.retry import retry_on_failure
from app.utils.error_handler import handle_llm_error


class ILLMService(ABC):
    """Interface for LLM service operations."""
    
    @abstractmethod
    def generate_response(self, query: str, context: Optional[List[str]] = None) -> str:
        """Generate response from query and optional context."""
        pass
    
    @abstractmethod
    def generate_with_retrieval(self, query: str) -> dict:
        """Generate response using retrieval-augmented generation."""
        pass


class LLAMAService(ILLMService):
    """LLAMA-based LLM service implementation."""
    
    def __init__(self, vector_store: IVectorStore):
        """
        Initialize LLAMA service.
        
        Args:
            vector_store: Vector store service for document retrieval
        """
        self.vector_store = vector_store
        self.llm = self._initialize_llm()
        self.qa_chain = None
        self._setup_qa_chain()
    
    def _initialize_llm(self) -> Ollama:
        """
        Initialize Ollama LLM connection.
        
        Returns:
            Ollama LLM instance
        """
        return Ollama(
            base_url=settings.ollama_base_url,
            model=settings.llama_model,
            callback_manager=CallbackManager([StreamingStdOutCallbackHandler()]),
            verbose=True,
        )
    
    def _setup_qa_chain(self) -> None:
        """Setup retrieval-augmented QA chain."""
        vectorstore = self.vector_store.get_vectorstore()
        if vectorstore:
            # Create prompt template
            prompt_template = """Use the following pieces of context to answer the question at the end.
            If you don't know the answer, just say that you don't know, don't try to make up an answer.
            Use three sentences maximum and keep the answer concise and relevant.

            Context: {context}

            Question: {question}

            Answer:"""
            
            PROMPT = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )
            
            # Create QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),
                chain_type_kwargs={"prompt": PROMPT},
                return_source_documents=True,
            )
    
    def generate_response(self, query: str, context: Optional[List[str]] = None) -> str:
        """Generate response from query."""
        if context:
            # Use context-based prompt
            context_text = "\n\n".join(context)
            prompt = f"""Based on the following context, answer the question.
            If the answer is not in the context, say that you don't know.

            Context: {context_text}

            Question: {query}

            Answer:"""
            return self.llm(prompt)
        else:
            # Direct query
            return self.llm(query)
    
    @retry_on_failure(max_retries=3, delay=1.0, backoff=2.0, exceptions=(Exception,))
    def generate_with_retrieval(self, query: str) -> dict:
        """Generate response with RAG."""
        try:
            if not self.qa_chain:
                # Fallback to simple generation
                response = self.generate_response(query)
                return {"answer": response, "sources": []}
            
            result = self.qa_chain({"query": query})
            
            # Extract sources
            sources = []
            if "source_documents" in result:
                sources = [
                    doc.page_content[:200] + "..." if len(doc.page_content) > 200 
                    else doc.page_content
                    for doc in result["source_documents"]
                ]
            
            return {
                "answer": result.get("result", ""),
                "sources": sources
            }
        except Exception as e:
            raise handle_llm_error(e)

