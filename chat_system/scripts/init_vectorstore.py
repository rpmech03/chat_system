"""Script to initialize vector store from PDF."""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.vector_store import FAISSVectorStore
from app.config import settings


def main():
    """Initialize vector store from PDF."""
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    elif settings.pdf_data_path and os.path.exists(settings.pdf_data_path):
        pdf_path = settings.pdf_data_path
    else:
        print("Usage: python scripts/init_vectorstore.py <path_to_pdf>")
        print("Or set PDF_DATA_PATH in .env file")
        sys.exit(1)
    
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}")
        sys.exit(1)
    
    print(f"Initializing vector store from: {pdf_path}")
    
    try:
        vector_store = FAISSVectorStore()
        vector_store.load_or_create(pdf_path)
        print("Vector store initialized successfully!")
    except Exception as e:
        print(f"Error initializing vector store: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

