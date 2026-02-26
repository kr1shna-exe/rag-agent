import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

SQLITE_DB_PATH = DATA_DIR / "enterprise.db"
CHROMA_DB_PATH = str(DATA_DIR / "chroma_db")

ZAI_MODEL = "glm-5"
ZAI_API_KEY = os.getenv("ZAI_API_KEY", "")
ZAI_BASE_URL = "https://api.z.ai/api/paas/v4/"

GEMINI_MODEL = "gemini-2.5-flash"

GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

EMBEDDING_MODEL = "models/gemini-embedding-001"
EMBEDDING_DIMENSIONS = 1536

CHROMA_COLLECTION_NAME = "enterprise_docs"
VECTOR_TOP_K = 5

GROUNDEDNESS_THRESHOLD = 0.6
MAX_EVAL_RETRIES = 1
