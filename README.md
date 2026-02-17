# Chatbot FAQ Universitas Kuningan (UNIKU)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-1.0.0-green" alt="FastAPI">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License">
</p>

Chatbot RAG (Retrieval-Augmented Generation) untuk Universitas Kuningan yang dapat menjawab pertanyaan mahasiswa tentang informasi akademik seperti pendaftaran, KRS, jadwal, skripsi,UKT, dan lainnya.

## 📋 Daftar Isi

- [Fitur](#-fitur)
- [Teknologi](#-teknologi)
- [Struktur Proyek](#-struktur-proyek)
- [Instalasi](#-instalasi)
- [Cara Menjalankan](#-cara-menjalankan)
- [Akses Web Chat UI](#-akses-web-chat-ui)
- [Penggunaan](#-penggunaan)
- [API Endpoints](#-api-endpoints)
- [Contoh Penggunaan](#-contoh-penggunaan)
- [Lisensi](#-lisensi)

## ✨ Fitur

- **💬 Web Chat Interface**: Antarmuka chat modern yang responsif (mobile & desktop)
- **🌙 Dark/Light Mode**: Toggle mode gelap/terang untuk kenyamanan pengguna
- **🔍 Pencarian Semantic**: Menggunakan embeddings untuk pencarian yang memahami konteks
- **📚 API RESTful**: Endpoint API yang mudah diintegrasikan
- **🏷️ Multi-topik**: Mencakup berbagai topik akademik (pendaftaran, KRS, skripsi, UKT, dll)
- **⚡ Ringan**: Dirancang untuk server CPU dengan sumber daya terbatas

## 🛠 Teknologi

- **Python 3.12**: Bahasa pemrograman utama
- **Sentence-Transformers**: Untuk embedding dokumen dan query
- **FAISS**: Vector similarity search
- **FastAPI**: Framework API modern
- **Template-based Generation**: Generasi jawaban tanpa LLM

## 📁 Struktur Proyek

```
chatbot-faq-uniku/
├── data/
│   └── faq_uniku.json          # Data FAQ UNIKU (JSON)
├── src/
│   ├── __init__.py             # Inisialisasi modul
│   ├── config.py               # Konfigurasi aplikasi
│   ├── embeddings.py           # Modul embedding & vector store
│   ├── retriever.py            # Modul retrieval (pencarian)
│   ├── chatbot.py               # Pipeline RAG chatbot
│   └── api.py                  # FastAPI endpoints
├── frontend/                   # Web Chat UI
│   ├── index.html              # Main HTML file
│   ├── style.css               # Stylesheet
│   ├── script.js               # JavaScript
│   └── assets/                 # Static assets
├── requirements.txt            # Dependencies Python
└── README.md                   # Dokumentasi proyek
```

## 📥 Instalasi

### Prerequisites

- Python 3.12 atau lebih tinggi
- pip (package manager)

### Langkah Instalasi

1. **Clone atau download proyek ini**

2. **Buat virtual environment (opsional tapi disarankan)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # atau
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install --user --break-system-packages -r requirements.txt
   ```

4. **Pastikan data FAQ tersedia**
   Pastikan file `data/faq_uniku.json` ada dan berisi data yang benar.

## 🚀 Cara Menjalankan

### Menjalankan API Server

```bash
# Dari direktori proyek
cd chatbot-faq-uniku

# Jalankan server
python -m src.api
# atau
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

Server akan berjalan di `http://localhost:8000`

### Akses Web Chat UI

Setelah server berjalan, buka browser dan akses:

```
http://localhost:8000
```

Anda akan melihat antarmuka chat modern dengan fitur:
- 💬 Chat dengan chatbot secara langsung
- 🌙 Mode gelap/terang (klik ikon di pojok kanan atas)
- 💡 Pertanyaan sugerensi yang dapat diklik
- 📊 Confidence score dan kategori jawaban
- 📱 Responsif untuk mobile dan desktop

### Mode Development dengan Hot Reload

```bash
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

## 💬 Penggunaan

### Melalui Web Chat UI

**Cara termudah!** Buka `http://localhost:8000` di browser Anda.

![Web Chat Interface](https://via.placeholder.com/800x400?text=Chatbot+FAQ+UNIKU+Interface)

Fitur web chat:
- Interface chat modern seperti WhatsApp/Telegram
- Chatbot menjawab pertanyaan akademik UNIKU
- Mode dark/light toggle
- Pertanyaan populer sebagai chip yang dapat diklik
- Timestamps dan confidence score
- Loading indicator saat bot memproses

### Melalui Swagger UI (API Documentation)

Buka `http://localhost:8000/docs` untuk melihat dokumentasi API interaktif.

### Melalui cURL

```bash
# Contoh chat
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "Cara daftar mahasiswa baru?"}'
```

### Melalui Python

```python
from src.chatbot import get_chatbot

# Inisialisasi chatbot
chatbot = get_chatbot()

# Chat dengan chatbot
response = chatbot.chat("Berapa biaya UKT di UNIKU?")
print(response)
```

## 📡 API Endpoints

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/` | Informasi dasar API |
| GET | `/health` | Health check |
| POST | `/chat` | Kirim pesan ke chatbot |
| GET | `/sources` | Daftar sumber FAQ |
| POST | `/search` | Cari dokumen secara langsung |

### Endpoint Detail

#### POST /chat

Mengirim pesan ke chatbot dan menerima respons.

**Request Body:**
```json
{
  "message": "Pertanyaan Anda di sini",
  "user_id": "optional_user_id"
}
```

**Response:**
```json
{
  "success": true,
  "query": "Pertanyaan Anda di sini",
  "response": "Jawaban dari chatbot...",
  "sources": [
    {
      "number": 1,
      "category": "Pendaftaran",
      "question": "Bagaimana cara daftar?",
      "score": 0.85
    }
  ],
  "type": "faq_answer"
}
```

## 📝 Contoh Penggunaan

### Pertanyaan yang Bisa Ditanyakan

Chatbot ini dapat menjawab pertanyaan seperti:

- **Pendaftaran**: "Cara daftar mahasiswa baru UNIKU?"
- **KRS**: "Bagaimana prosedur perwalian?"
- **Jadwal**: "Kapan semester ganjil dimulai?"
- **Skripsi**: "Apa saja syarat sidang skripsi?"
- **Beasiswa**: "Beasiswa apa saja yang tersedia?"
- **UKT**: "Berapa biaya UKT per semester?"
- **Cuti**: "Bagaimana prosedur cuti akademik?"

### Contoh Respons

**Input:**
```
Cara daftar mahasiswa baru di UNIKU?
```

**Output:**
```
Berdasarkan informasi yang saya temukan:

Pendaftaran mahasiswa baru di Universitas Kuningan dapat dilakukan secara online melalui website resmi penerimaan mahasiswa baru di https://pmb.uniku.ac.id. 

Persyaratan umum meliputi:
- Ijazah SMA/SMK/MA asli atau legalisir
- Akta Kelahiran
- Kartu Keluarga (KK)
- KTP orang tua/wali
- Pas foto terbaru ukuran 3x4 (berwarna)
- Bukti pembayaran registrasi

Kategori: Pendaftaran
```

## 🔧 Konfigurasi

Konfigurasi dapat diubah di file `src/config.py`:

```python
# Model embedding
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

# Jumlah hasil pencarian
TOP_K = 3

# Threshold similarity (semakin rendah semakin banyak hasil)
SIMILARITY_THRESHOLD = 0.25

# Server config
API_HOST = "0.0.0.0"
API_PORT = 8000
```

## 🚀 Deployment

### Menggunakan Docker (Opsional)

Buat `Dockerfile`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Menggunakan Systemd (Linux)

Buat file `/etc/systemd/system/uniku-chatbot.service`:

```ini
[Unit]
Description=UNIKU Chatbot FAQ API
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/chatbot-faq-uniku
ExecStart=/usr/bin/python3 -m src.api
Restart=always

[Install]
WantedBy=multi-user.target
```

Aktifkan service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable uniku-chatbot
sudo systemctl start uniku-chatbot
```

### Menggunakan PM2 (Node.js process manager)

```bash
pm2 start "uvicorn src.api:app --host 0.0.0.0 --port 8000" --name uniku-chatbot
pm2 save
pm2 startup
```

## 🧪 Menjalankan Test

```bash
# Install dependencies test
pip install requests pytest

# Jalankan test
python tests/test_chatbot.py
# atau
pytest tests/ -v
```

## 🔍 Troubleshooting

### Model tidak terdownload
Pastikan koneksi internet tersedia saat pertama menjalankan. Model akan di-cache setelah didownload.

### Memori tidak cukup
Kurangi `TOP_K` di `src/config.py` untuk mengurangi penggunaan memori.

### Response lambat
- Pastikan server memiliki CPU yang cukup
- Pertimbangkan untuk menggunakan model embedding yang lebih kecil
- Gunakan cache FAISS index yang sudah dibangun

## 📦 Pengembangan Lanjutan

### Menambahkan Data FAQ Baru

Edit file `data/faq_uniku.json` dengan format:

```json
[
  {
    "category": "Nama Kategori",
    "question": "Pertanyaan?",
    "answer": "Jawaban..."
  }
]
```

### Mengganti Model Embedding

Ubah `EMBEDDING_MODEL` di `src/config.py` dengan model lain dari sentence-transformers.

## 📄 Lisensi

MIT License - lihat file LICENSE untuk detail.

## 👤 Author

- **Irdan** - Developer

## 🙏 Acknowledgments

- Universitas Kuningan (UNIKU) atas informasinya
- Sentence-Transformers oleh Hugging Face
- FAISS oleh Facebook Research

---

<p align="center">Dibuat dengan ❤️ untuk mahasiswa UNIKU</p>
