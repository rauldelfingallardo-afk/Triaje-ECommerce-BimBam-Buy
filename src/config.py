import os
from pathlib import Path
from dotenv import load_dotenv

# 1. Ubica la carpeta raíz del proyecto y carga el archivo .env
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# 2. Extrae las variables del .env (con valores por defecto seguros)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
APP_PORT = int(os.getenv("APP_PORT", 8503))
MODEL_LLM = os.getenv("MODEL_LLM", "gemini-2.5-flash")
MODEL_EMBEDDINGS = os.getenv("MODEL_EMBEDDINGS", "models/gemini-embedding-001")

# 3. Rutas centralizadas del proyecto
DOCS_DIR = BASE_DIR / "docs"
INDEX_PATH = str(BASE_DIR / "faiss_index_bimbam")

# 4. Validación preventiva de DevOps
if not GEMINI_API_KEY:
    raise ValueError(
        f"❌ ERROR CRÍTICO: No se encontró GEMINI_API_KEY. "
        f"Verifica que el archivo .env exista en: {ENV_PATH}"
    )
