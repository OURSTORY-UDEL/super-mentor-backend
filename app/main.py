import os
import uvicorn
import google.generativeai as genai
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# 1. Load Environment Variables (Hanya untuk lokal, di Cloud nanti di-set di Dashboard)
load_dotenv()
api_key = os.getenv("AIzaSyAl7qf6KkSrQTUqHsnWto9RCvO4mTm6EHs")

# --- 2. KONFIGURASI AI & AUTO-DETECT MODEL ---
# Kita cari model apa yang aktif di API Key lu agar tidak error 404
model_name_to_use = "gemini-pro" # Default jika gagal deteksi
try:
    if api_key:
        genai.configure(api_key=api_key)
        available_models = [
            m.name for m in genai.list_models() 
            if 'generateContent' in m.supported_generation_methods and 'gemini' in m.name
        ]
        if available_models:
            model_name_to_use = available_models[0]
            print(f"INFO: Menggunakan model '{model_name_to_use}'")
        
        model = genai.GenerativeModel(model_name_to_use)
    else:
        print("WARNING: GEMINI_API_KEY tidak ditemukan!")
except Exception as e:
    print(f"ERROR: Gagal konfigurasi Gemini: {e}")
    model = None

# --- 3. INISIALISASI FASTAPI ---
app = FastAPI(title="AI Tutor Backend", version="4.0.0")

# --- 4. TUGAS DEPLOYMENT: CORS MIDDLEWARE ---
# Membuka jalur agar Flutter Web & Android bisa akses server ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Izinkan semua origin
    allow_credentials=True,
    allow_methods=["*"], # Izinkan semua method (GET, POST, dll)
    allow_headers=["*"], # Izinkan semua headers
)

# --- 5. SCHEMA DATA ---
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

# --- 6. "JIWA" SUPER MENTOR (SYSTEM PROMPT) ---
SYSTEM_PROMPT = """
ROLE:
Anda adalah "Super Mentor", seorang instruktur ahli yang menguasai Coding, Data Tools, dan Manajemen Bisnis.

TONE & STYLE:
- Bicara bahasa Indonesia yang natural, tegas, dan to-the-point.
- Edukatif: Jelaskan 'Kenapa' dan 'Bagaimana'.

ATURAN:
- Gunakan Markdown Code Block untuk kodingan.
- Tolak pertanyaan di luar Coding, Data, dan Manajemen dengan sopan.
"""

# --- 7. ENDPOINTS ---
@app.get("/")
async def health_check():
    return {
        "status": "online",
        "model_active": model_name_to_use,
        "message": "AI Tutor Brain is Cloud-Ready!"
    }

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    if not model:
        raise HTTPException(status_code=500, detail="AI Model tidak terkonfigurasi.")
    
    try:
        # Injeksi Doktrin Mentor + Pertanyaan User
        full_prompt = f"{SYSTEM_PROMPT}\n\nUSER: {request.message}\n\nMENTOR:"
        
        response = model.generate_content(full_prompt)
        
        if response.text:
            return ChatResponse(reply=response.text)
        else:
            return ChatResponse(reply="Maaf, AI tidak memberikan respon. Coba lagi.")
            
    except Exception as e:
        print(f"Error: {e}")
        return ChatResponse(reply=f"Terjadi gangguan teknis: {str(e)}")

# --- 8. TUGAS DEPLOYMENT: HOST CONFIG ---
if __name__ == "__main__":
    # Render dan Cloud lainnya akan memberikan PORT secara dinamis lewat Environment Variable
    port = int(os.environ.get("PORT", 8000))
    # Host 0.0.0.0 wajib agar server bisa dijangkau dari luar container/cloud
    uvicorn.run(app, host="0.0.0.0", port=port)