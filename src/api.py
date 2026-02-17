"""
FastAPI API untuk Chatbot FAQ UNIKU
"""
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.chatbot import ChatbotRAG, get_chatbot
from src.retriever import get_retriever
from src.config import API_HOST, API_PORT

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Store chatbot instance
_chatbot: Optional[ChatbotRAG] = None

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events"""
    global _chatbot
    logger.info("Memulai Chatbot FAQ UNIKU API...")
    
    try:
        # Initialize chatbot
        _chatbot = get_chatbot()
        logger.info("Chatbot berhasil diinisialisasi")
    except Exception as e:
        logger.error(f"Gagal inisialisasi chatbot: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Menutup Chatbot FAQ UNIKU API...")
    _chatbot = None


# Initialize FastAPI
app = FastAPI(
    title="Chatbot FAQ UNIKU API",
    description="API untuk Chatbot FAQ Universitas Kuningan",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
    logger.info(f"Static files mounted from {FRONTEND_DIR}")
else:
    logger.warning(f"Frontend directory not found at {FRONTEND_DIR}")


# Request/Response models
class ChatRequest(BaseModel):
    """Request model untuk chat endpoint"""
    message: str = Field(..., min_length=1, max_length=500)
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model untuk chat endpoint"""
    success: bool
    query: str
    response: str
    sources: List[Dict[str, Any]]
    type: str


class HealthResponse(BaseModel):
    """Response model untuk health check"""
    status: str
    version: str


class ErrorResponse(BaseModel):
    """Response model untuk error"""
    detail: str
    error_type: Optional[str] = None


@app.get("/")
async def root():
    """Root endpoint - serve the web chat UI"""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(
            str(index_file),
            media_type="text/html",
            headers={"Cache-Control": "no-cache"}
        )
    return {
        "name": "Chatbot FAQ UNIKU API",
        "version": "1.0.0",
        "description": "API untuk Chatbot FAQ Universitas Kuningan",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version="1.0.0"
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Endpoint untuk chatting dengan chatbot
    
    Args:
        request: ChatRequest dengan message
        
    Returns:
        ChatResponse dengan respons chatbot
    """
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message tidak boleh kosong")
    
    try:
        result = _chatbot.generate_response(request.message)
        return ChatResponse(**result)
    except Exception as e:
        logger.error(f"Error saat memproses chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sources")
async def get_sources():
    """Mendapatkan semua sumber FAQ yang tersedia"""
    try:
        retriever = get_retriever()
        documents = retriever.vector_store.documents
        
        # Extract unique categories
        categories = list(set(
            doc.get("category", "Umum") 
            for doc in documents
        ))
        
        return {
            "total_documents": len(documents),
            "categories": categories
        }
    except Exception as e:
        logger.error(f"Error saat mengambil sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search")
async def search_documents(query: str, top_k: int = 5):
    """
    Endpoint untuk mencari dokumen secara langsung
    
    Args:
        query: Query pencarian
        top_k: Jumlah hasil maksimal
        
    Returns:
        List dokumen yang relevan
    """
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Query tidak boleh kosong")
    
    try:
        retriever = get_retriever()
        results = retriever.retrieve(query, top_k=top_k)
        
        return {
            "query": query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error saat mencari: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Menjalankan server di {API_HOST}:{API_PORT}")
    uvicorn.run(
        "src.api:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )
