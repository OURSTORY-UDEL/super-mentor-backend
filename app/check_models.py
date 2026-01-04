import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ API Key tidak ditemukan di .env!")
else:
    try:
        genai.configure(api_key=api_key)
        print("✅ Terhubung ke Google. Mengambil daftar model yang tersedia untuk akun ini...")
        print("------------------------------------------------")
        
        found = False
        for m in genai.list_models():
            # Kita cuma cari model yang bisa generate text (generateContent)
            if 'generateContent' in m.supported_generation_methods:
                print(f"Nama Model: {m.name}")
                found = True
        
        if not found:
            print("⚠️ Tidak ada model yang support generateContent ditemukan.")
            
    except Exception as e:
        print(f"❌ Error Koneksi: {e}")