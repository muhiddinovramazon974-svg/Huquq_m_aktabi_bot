
import os
from dotenv import load_dotenv

# Lokal muhitdagi .env faylini yuklash
load_dotenv()


def get_env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


# BOT SOZLAMALARI
BOT_TOKEN = get_env("BOT_TOKEN")

# ADMIN ID raqamlari vergul bilan ajratiladi
ADMIN_IDS = [
    int(item.strip())
    for item in get_env("ADMIN_IDS").split(",")
    if item.strip().isdigit()
]

# MA'LUMOTLAR BAZASI
DATABASE_URL = get_env("DATABASE_URL")

# PLATFORMANING ASOSIY SOZLAMALARI
BOT_NAME = "HUQUQ MAKTABI"
BOT_VERSION = "1.0.0"
TIMEZONE = "Asia/Tashkent"

# TA'LIM SOZLAMALARI
SUPPORTED_GRADES = ["8", "9", "10", "11"]
DEFAULT_LANGUAGE = "uz"

# XAVFSIZLIK SOZLAMALARI
MAX_LOGIN_ATTEMPTS = 5
SESSION_TIMEOUT_MINUTES = 30


def is_admin(telegram_id: int) -> bool:
    return telegram_id in ADMIN_IDS


def validate_config():
    if not BOT_TOKEN:
        raise ValueError(
            "BOT_TOKEN Render Environment Variables ichida sozlanmagan!"
        )

    if ":" not in BOT_TOKEN:
        raise ValueError("BOT_TOKEN formati noto‘g‘ri!")

    if not ADMIN_IDS:
        raise ValueError(
            "ADMIN_IDS ichida kamida bitta administrator ID bo‘lishi kerak!"
        )

