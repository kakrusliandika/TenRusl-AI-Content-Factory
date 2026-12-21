import os
from pathlib import Path

DATA = Path(os.environ.get("FACTORY_DATA", "./data")).resolve()
DATA.mkdir(parents=True, exist_ok=True)
DATABASE = os.environ.get("DATABASE_URL", "")
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
AUTOMATION_TOKEN = os.environ.get("AUTOMATION_TOKEN", "")
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "false").lower() == "true"
SESSION_TTL = 12 * 3600
LEASE = 180
MAX_JOBS = int(os.environ.get("MAX_QUEUED_JOBS", "30"))
FFMPEG_THREADS = max(1, min(8, int(os.environ.get("FFMPEG_THREADS", "2"))))
TTS = os.environ.get("TTS_MODE", "auto")
FONT = os.environ.get("FACTORY_FONT", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "").strip()
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://ollama:11434").rstrip("/")
PLATFORMS = ("youtube", "tiktok", "facebook", "instagram", "threads", "snackvideo")
