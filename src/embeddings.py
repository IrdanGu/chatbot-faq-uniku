"""
Modul untuk embeddings dan vector store
Menggunakan sentence-transformers untuk embed dokumen
"""
import json
import pickle
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np

from src.config import (
    EMBEDDING_MODEL,
    EMBEDDING_DEVICE,
    FAQ_FILE,
    FAISS_INDEX_PATH,
    TOP_K,
    SIMILARITY_THRESHOLD
)

logger = logging.getLogger(__name__)

# Try to import sentence-transformers
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    logger.warning("sentence-transformers tidak tersedia, menggunakan fallback")
    SENTENCE_TRANSFORMERS_AVAILABLE = False

# Try to import FAISS
try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    logger.warning("FAISS tidak tersedia, akan menggunakan cosine similarity manual")
    FAISS_AVAILABLE = False


class Embeddings:
    """Kelas untuk mengelola embedding dokumen"""
    
    def __init__(self, model_name: str = EMBEDDING_MODEL, device: str = EMBEDDING_DEVICE):
        self.model_name = model_name
        self.device = device
        self.model = None
        self.dimension = None
        
    def load_model(self):
        """Memuat model embedding"""
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers diperlukan untuk embedding")
        
        logger.info(f"Memuat model embedding: {self.model_name}")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"Model loaded. Dimension: {self.dimension}")
        return self
    
    def encode(self, texts: List[str]) -> np.ndarray:
        """Mengencode teks menjadi vektor"""
        if self.model is None:
            self.load_model()
        
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
    
    def encode_query(self, query: str) -> np.ndarray:
        """Mengencode query tunggal"""
        if self.model is None:
            self.load_model()
        
        embedding = self.model.encode(query, convert_to_numpy=True)
        return embedding


class VectorStore:
    """Kelas untuk menyimpan dan melakukan similarity search"""
    
    def __init__(self, embeddings: Embeddings, documents: List[Dict[str, Any]]):
        self.embeddings = embeddings
        self.documents = documents
        self.index = None
        self.vectors = None
        
    def build_index(self, use_faiss: bool = True):
        """Membangun index untuk similarity search"""
        logger.info(f"Membangun vector index dengan {len(self.documents)} dokumen")
        
        # Ekstrak teks dari dokumen
        texts = [doc.get("answer", "") for doc in self.documents]
        
        # Encode semua dokumen
        self.vectors = self.embeddings.encode(texts)
        
        if use_faiss and FAISS_AVAILABLE:
            self._build_faiss_index()
        else:
            logger.info("Menggunakan cosine similarity manual")
            
        logger.info("Vector index berhasil dibangun")
        return self
    
    def _build_faiss_index(self):
        """Membangun FAISS index"""
        logger.info("Membangun FAISS index...")
        
        # Normalize vectors untuk cosine similarity
        norms = np.linalg.norm(self.vectors, axis=1, keepdims=True)
        normalized_vectors = self.vectors / norms
        
        # Gunakan Inner Product untuk cosine similarity (setelah normalisasi)
        self.index = faiss.IndexFlatIP(self.vectors.shape[1])
        self.index.add(normalized_vectors.astype('float32'))
        
        logger.info(f"FAISS index dibangun dengan {self.index.ntotal} vectors")
    
    def search(self, query: str, top_k: int = TOP_K) -> List[Dict[str, Any]]:
        """Melakukan similarity search untuk query"""
        query_vector = self.embeddings.encode_query(query)
        
        # Normalize query vector
        query_norm = query_vector / np.linalg.norm(query_vector)
        
        if self.index is not None and FAISS_AVAILABLE:
            # FAISS search
            query_norm = query_norm.reshape(1, -1).astype('float32')
            scores, indices = self.index.search(query_norm, min(top_k, len(self.documents)))
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.documents) and score >= SIMILARITY_THRESHOLD:
                    result = self.documents[idx].copy()
                    result["score"] = float(score)
                    results.append(result)
        else:
            # Cosine similarity manual
            results = self._manual_search(query_norm, top_k)
        
        return results
    
    def _manual_search(self, query_vector: np.ndarray, top_k: int) -> List[Dict[str, Any]]:
        """Manual cosine similarity search"""
        # Normalize all vectors
        norms = np.linalg.norm(self.vectors, axis=1, keepdims=True)
        normalized_vectors = self.vectors / norms
        
        # Calculate cosine similarity
        similarities = np.dot(normalized_vectors, query_vector)
        
        # Get top-k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score >= SIMILARITY_THRESHOLD:
                result = self.documents[idx].copy()
                result["score"] = score
                results.append(result)
        
        return results
    
    def save(self, path: Path):
        """Menyimpan index ke file"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        # Save documents
        with open(path / "documents.pkl", "wb") as f:
            pickle.dump(self.documents, f)
        
        # Save vectors
        if self.vectors is not None:
            np.save(path / "vectors.npy", self.vectors)
        
        # Save FAISS index
        if self.index is not None and FAISS_AVAILABLE:
            faiss.write_index(self.index, str(path / "faiss.index"))
        
        logger.info(f"Vector store disimpan ke {path}")
    
    def load(self, path: Path):
        """Memuat index dari file"""
        path = Path(path)
        
        # Load documents
        with open(path / "documents.pkl", "rb") as f:
            self.documents = pickle.load(f)
        
        # Load vectors
        if (path / "vectors.npy").exists():
            self.vectors = np.load(path / "vectors.npy")
        
        # Load FAISS index
        if FAISS_AVAILABLE and (path / "faiss.index").exists():
            self.index = faiss.read_index(str(path / "faiss.index"))
        
        logger.info(f"Vector store dimuat dari {path}")


def load_faq_data(file_path: Path) -> List[Dict[str, Any]]:
    """Memuat data FAQ dari file JSON"""
    logger.info(f"Memuat FAQ dari {file_path}")
    
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Parse FAQ data - asumsikan format list of dict dengan question dan answer
    if isinstance(data, dict):
        # Konversi dari format {category: {question: answer}}
        documents = []
        for category, qas in data.items():
            if isinstance(qas, dict):
                for question, answer in qas.items():
                    documents.append({
                        "category": category,
                        "question": question,
                        "answer": answer
                    })
        return documents
    elif isinstance(data, list):
        return data
    
    return []


def initialize_vector_store(
    faq_file: Path = FAQ_FILE,
    force_rebuild: bool = False
) -> VectorStore:
    """Inisialisasi vector store dengan data FAQ"""
    
    # Check if index already exists
    index_path = FAISS_INDEX_PATH
    
    if not force_rebuild and index_path.exists():
        try:
            embeddings = Embeddings()
            embeddings.load_model()
            vector_store = VectorStore(embeddings, [])
            vector_store.load(index_path)
            logger.info("Vector store dimuat dari cache")
            return vector_store
        except Exception as e:
            logger.warning(f"Gagal memuat cache: {e}, membangun ulang...")
    
    # Load FAQ data
    documents = load_faq_data(faq_file)
    
    if not documents:
        raise ValueError("Tidak ada dokumen FAQ yang dimuat")
    
    # Create embeddings and vector store
    embeddings = Embeddings()
    embeddings.load_model()
    
    vector_store = VectorStore(embeddings, documents)
    vector_store.build_index()
    
    # Save to cache
    vector_store.save(index_path)
    
    return vector_store
