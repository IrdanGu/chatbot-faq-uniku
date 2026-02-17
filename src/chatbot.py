"""
Modul Chatbot RAG (Retrieval-Augmented Generation)
Menggunakan pendekatan template-based generation untuk CPU-only server
"""
import logging
import re
from typing import Dict, Any, List, Optional

from src.retriever import Retriever, get_retriever
from src.config import TOP_K

logger = logging.getLogger(__name__)


class ChatbotRAG:
    """Chatbot dengan pendekatan RAG untuk FAQ UNIKU"""
    
    def __init__(self, retriever: Optional[Retriever] = None):
        self.retriever = retriever or get_retriever()
        
        # Common slang normalization
        self.slang_map = {
            "naikin": "naik",
            "nambah": "tambah",
            "ngef": "meng",
            "bang": "",
            "bro": "",
            "sis": "",
            "mhon": "mahon",
            "tlong": "tolong",
            "smoga": "semoga",
            "jg": "juga",
            "tp": "tapi",
            "dgn": "dengan",
            "dlm": "dalam",
            "utk": "untuk",
            "yg": "yang",
            "sdh": "sudah",
            "blm": "belum",
            "jgn": "jangan",
            "sm": "sama",
            "kmrn": "kemarin",
            "bs": "bisa",
            "krn": "karena",
            "jd": "jadi",
            "dpt": "dapat",
            "tdk": "tidak",
            "gak": "tidak",
            "ga": "tidak",
            "nggak": "tidak",
            "gimana": "bagaimana",
            "gmn": "bagaimana",
            "aja": "saja",
            "banget": "sekali",
            "bgt": "sekali",
        }
        
        # Template untuk generasi jawaban
        self.templates = {
            "default": (
                "Berdasarkan informasi yang saya temukan:\n\n"
                "{answer}\n\n"
                "Sumber: {sources}"
            ),
            "multiple": (
                "Saya menemukan beberapa informasi yang mungkin relevan dengan pertanyaan Anda:\n\n"
                "{answers}\n\n"
                "Silakan pilih informasi yang paling sesuai dengan kebutuhan Anda."
            ),
            "no_result": (
                "Maaf, saya tidak dapat menemukan informasi yang tepat untuk pertanyaan Anda: \"{query}\"\n\n"
                "Untuk informasi lebih lanjut, silakan:\n"
                "1. Menghubungi Bagian Akademik UNIKU\n"
                "2. Mengakses website resmi UNIKU di https://uniku.ac.id\n"
                "3. Datang langsung ke kampus UNIKU"
            ),
            "greeting": (
                "Halo! 👋\n\n"
                "Selamat datang di Chatbot FAQ Universitas Kuningan (UNIKU)!\n\n"
                "Saya bisa membantu menjawab pertanyaan Anda tentang:\n"
                "- Pendaftaran mahasiswa baru\n"
                "- KRS dan perwalian\n"
                "- Jadwal akademik\n"
                "- Sidang skripsi\n"
                "- Beasiswa\n"
                "- UKT dan biaya kuliah\n"
                "- Cuti akademik\n"
                "- Dan informasi kampus lainnya\n\n"
                "Silakan ajukan pertanyaan Anda! 😊"
            ),
            "help": (
                "Saya adalah Chatbot FAQ Universitas Kuningan (UNIKU).\n\n"
                "Anda dapat bertanya kepada saya tentang berbagai topik berikut:\n"
                "📚 Akademik: KRS, jadwal kuliah, sidang skripsi, transkip nilai\n"
                "💰 Keuangan: UKT, biaya kuliah, pembayaran\n"
                "🎓 Kemahasiswaan: Beasiswa, cuti akademik, wisuda\n"
                "🏛️ Profil: Program studi, fasilitas kampus\n\n"
                "Tuliskan pertanyaan Anda dalam bahasa Indonesia, maka saya akan mencari informasi yang relevan!"
            )
        }
    
    def _preprocess_query(self, query: str) -> str:
        """Preprocess query to handle slang and typos"""
        query = query.lower().strip()
        
        # Remove extra whitespace
        query = re.sub(r'\s+', ' ', query)
        
        # Normalize slang
        words = query.split()
        normalized_words = []
        for word in words:
            # Remove punctuation
            clean_word = re.sub(r'[^\w\s]', '', word)
            if clean_word in self.slang_map:
                normalized_words.append(self.slang_map[clean_word])
            else:
                normalized_words.append(clean_word)
        
        return ' '.join(normalized_words)
    
    def _is_greeting(self, query: str) -> bool:
        """Cek apakah query adalah salam/perkenalan"""
        greetings = [
            "halo", "hallo", "hello", "hi", "hai", "hey",
            "siapa kamu", "apa kabar", "apa itu",
            "selamat", "pagi", "siang", "sore", "malam"
        ]
        query_lower = query.lower().strip()
        return any(query_lower.startswith(g) for g in greetings)
    
    def _is_help(self, query: str) -> bool:
        """Cek apakah user meminta bantuan"""
        help_keywords = [
            "bantuan", "tolong", "help", "bantu", "cara penggunaan",
            "apa yang bisa", "fitur", "menu"
        ]
        query_lower = query.lower().strip()
        return any(kw in query_lower for kw in help_keywords)
    
    def generate_response(self, query: str) -> Dict[str, Any]:
        """
        Menghasilkan jawaban untuk query pengguna
        
        Args:
            query: Pertanyaan pengguna
            
        Returns:
            Dictionary dengan response dan metadata
        """
        # Preprocess query for better retrieval
        original_query = query
        processed_query = self._preprocess_query(query)
        
        logger.info(f"Generating response untuk: {query}")
        logger.info(f"Processed query: {processed_query}")
        
        # Handle greeting
        if self._is_greeting(query):
            return {
                "success": True,
                "query": query,
                "response": self.templates["greeting"],
                "sources": [],
                "type": "greeting"
            }
        
        # Handle help request
        if self._is_help(query):
            return {
                "success": True,
                "query": query,
                "response": self.templates["help"],
                "sources": [],
                "type": "help"
            }
        
        # Try original query first, then processed query
        retrieval_result = self.retriever.retrieve_with_context(processed_query, top_k=TOP_K)
        
        if not retrieval_result["sources"]:
            # Try original query if processed didn't work
            retrieval_result = self.retriever.retrieve_with_context(original_query, top_k=TOP_K)
        
        if not retrieval_result["sources"]:
            return {
                "success": True,
                "query": query,
                "response": self.templates["no_result"].format(query=query),
                "sources": [],
                "type": "no_result"
            }
        
        # Generate response dari retrieved documents
        sources = retrieval_result["sources"]
        
        if len(sources) == 1:
            # Satu sumber - gunakan template default
            answer = retrieval_result["context"].split("\n\n")[0]
            answer = answer.replace("[1] Pertanyaan: ", "").replace("\nJawaban: ", ": ")
            
            source_text = f"Kategori: {sources[0]['category']}"
            response = self.templates["default"].format(
                answer=answer,
                sources=source_text
            )
        else:
            # Multiple sources
            answers = []
            for i, part in enumerate(retrieval_result["context"].split("\n\n"), 1):
                part = part.replace(f"[{i}] Pertanyaan: ", "").replace("\nJawaban: ", ": ")
                answers.append(f"{i}. {part}")
            
            response = self.templates["multiple"].format(
                answers="\n\n".join(answers)
            )
        
        return {
            "success": True,
            "query": query,
            "response": response,
            "sources": sources,
            "type": "faq_answer"
        }
    
    def chat(self, message: str) -> str:
        """
        Chat interface yang lebih sederhana
        
        Args:
            message: Pesan dari user
            
        Returns:
            Respons chatbot dalam format string
        """
        result = self.generate_response(message)
        return result["response"]


# Global chatbot instance
_chatbot: Optional[ChatbotRAG] = None


def get_chatbot() -> ChatbotRAG:
    """Mendapatkan instance global chatbot"""
    global _chatbot
    
    if _chatbot is None:
        _chatbot = ChatbotRAG()
    
    return _chatbot


def reset_chatbot():
    """Mereset instance chatbot (untuk testing)"""
    global _chatbot
    _chatbot = None
