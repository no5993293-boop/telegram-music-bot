"""
Central configuration loaded from environment variables (.env).
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


class Config:
    # ---------- Telegram ----------
    API_ID: int = _int("API_ID")
    API_HASH: str = os.getenv("API_HASH", "")
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    STRING_SESSION: str = os.getenv("STRING_SESSION", "")

    # ---------- Owner / Logs ----------
    OWNER_ID: int = _int("OWNER_ID")
    LOG_GROUP: int = _int("LOG_GROUP")
    SUPPORT_GROUP: str = os.getenv("SUPPORT_GROUP", "https://t.me/")
    SUPPORT_CHANNEL: str = os.getenv("SUPPORT_CHANNEL", "https://t.me/")

    # ---------- Database ----------
    MONGO_URI: str = os.getenv("MONGO_URI", "")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "musicbot")

    # ---------- Behaviour ----------
    COMMAND_PREFIXES = [p for p in os.getenv("COMMAND_PREFIXES", "/,!").split(",") if p]
    DURATION_LIMIT_MIN: int = _int("DURATION_LIMIT_MIN", 60)
    ASSISTANT_LEAVE_TIMEOUT: int = _int("ASSISTANT_LEAVE_TIMEOUT", 600)
    DOWNLOADS_DIR: str = os.getenv("DOWNLOADS_DIR", "downloads")
    CACHE_DIR: str = os.getenv("CACHE_DIR", "cache")

    # ---------- Third-party ----------
    GENIUS_TOKEN: str = os.getenv("GENIUS_TOKEN", "")

    # ---------- Meta ----------
    BOT_NAME: str = os.getenv("BOT_NAME", "MusicBot")
    BOT_USERNAME: str = ""   # filled at runtime
    ASSISTANT_USERNAME: str = ""
    ASSISTANT_ID: int = 0
    BOT_ID: int = 0
    START_TIME: float = 0.0

    @classmethod
    def validate(cls):
        missing = []
        if not cls.API_ID:
            missing.append("API_ID")
        if not cls.API_HASH:
            missing.append("API_HASH")
        if not cls.BOT_TOKEN:
            missing.append("BOT_TOKEN")
        if not cls.STRING_SESSION:
            missing.append("STRING_SESSION")
        if not cls.MONGO_URI:
            missing.append("MONGO_URI")
        if not cls.OWNER_ID:
            missing.append("OWNER_ID")
        if missing:
            raise SystemExit(
                f"[Config] Missing required env variables: {', '.join(missing)}"
            )


Config.validate()

# ensure download dirs
os.makedirs(Config.DOWNLOADS_DIR, exist_ok=True)
os.makedirs(Config.CACHE_DIR, exist_ok=True)
