"""
Modul untuk retrieval (pencarian) dokumen relevan
"""
import logging
from typing import List, Dict, Any, Optional

from src.embeddings import VectorStore, initialize_vector_store
from src.config import TOP_K, SIMILARITY_THRESHOLD

logger = logging.getLogger(__name__)


class Retriever:
    """Kelas untuk melakukan retrieval dokumen relevan"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
    
    def retrieve(self, query: str, top_k: int = TOP_K) -> List[Dict[str, Any]]:
        """
        Melakukan retrieval dokumen relevan untuk query
        
        Args:
            query: Pertanyaan pengguna
            top_k: Jumlah dokumen teratas yang diambil
            
        Returns:
            List dokumen relevan dengan skor similarity
        """
        logger.info(f"Retrieving untuk query: {query}")
        
        results = self.vector_store.search(query, top_k)
        
        # Filter berdasarkan threshold
        filtered_results = [
            r for r in results 
            if r.get("score", 0) >= SIMILARITY_THRESHOLD
        ]
        
        logger.info(f"Ditemukan {len(filtered_results)} dokumen relevan")
        
        return filtered_results
    
    def retrieve_with_context(
        self, 
        query: str, 
        top_k: int = TOP_K
    ) -> Dict[str, Any]:
        """
        Melakukan retrieval dan mengembalikan context untuk generasi jawaban
        
        Returns:
            Dictionary dengan 'query', 'context', dan 'sources'
        """
        results = self.retrieve(query, top_k)
        
        if not results:
            return {
                "query": query,
                "context": "",
                "sources": [],
                "message": "Maaf, saya tidak menemukan informasi yang relevan untuk pertanyaan Anda."
            }
        
        # Build context dari hasil retrieval
        context_parts = []
        sources = []
        
        for i, result in enumerate(results, 1):
            question = result.get("question", result.get("pertanyaan", ""))
            answer = result.get("answer", result.get("jawaban", ""))
            category = result.get("category", "Umum")
            score = result.get("score", 0)
            
            context_parts.append(
                f"[{i}] Pertanyaan: {question}\n"
                f"Jawaban: {answer}"
            )
            
            sources.append({
                "number": i,
                "category": category,
                "question": question,
                "score": score
            })
        
        context = "\n\n".join(context_parts)
        
        return {
            "query": query,
            "context": context,
            "sources": sources,
            "message": None
        }


# Global retriever instance
_retriever: Optional[Retriever] = None


def get_retriever() -> Retriever:
    """Mendapatkan instance global retriever"""
    global _retriever
    
    if _retriever is None:
        vector_store = initialize_vector_store()
        _retriever = Retriever(vector_store)
    
    return _retriever


def reset_retriever():
    """Mereset instance retriever (untuk testing)"""
    global _retriever
    _retriever = None
