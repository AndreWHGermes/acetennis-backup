"""LifeOS Bot — конфигурация"""
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
LIFEOS_API_URL = os.getenv("LIFEOS_API_URL", "http://localhost:7777")

# ID супергруппы и маппинг топиков
GROUP_ID = int(os.getenv("GROUP_ID", "0"))

# Белый список пользователей (user_id через запятую)
ALLOWED_USERS_STR = os.getenv("ALLOWED_USERS", "")
ALLOWED_USERS = set()
for uid in ALLOWED_USERS_STR.split(","):
    uid = uid.strip()
    if uid and uid.isdigit():
        ALLOWED_USERS.add(int(uid))
TOPIC_MAP = {
    "дела": 0,        # topic_id
    "финансы": 0,
    "дом": 0,
    "бизнес": 0,
}
TOPIC_NAMES = {v: k for k, v in TOPIC_MAP.items()}
