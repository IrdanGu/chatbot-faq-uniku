"""
Konfigurasi untuk Chatbot FAQ UNIKU
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
SRC_DIR = BASE_DIR / "src"

# Embedding model configuration
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_DEVICE = "cpu"  # CPU-only server

# Vector store configuration
VECTOR_STORE_TYPE = "faiss"  # Options: "faiss" or "simple"
FAISS_INDEX_PATH = DATA_DIR / "faiss_index"

# Retrieval configuration
TOP_K = 3  # Number of relevant documents to retrieve
SIMILARITY_THRESHOLD = 0.25  # Minimum similarity score (lowered for better recall)

# API configuration
API_HOST = "0.0.0.0"
API_PORT = 8000

# FAQ data
FAQ_FILE = DATA_DIR / "faq_uniku.json"

# Logging
LOG_LEVEL = "INFO"
