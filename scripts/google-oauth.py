#!/opt/hermes/.venv/bin/python3
"""Google OAuth 2.0 — получить refresh token для Gmail, Drive, Photos"""

import json
import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    # Gmail
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    # Drive
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.readonly",
    # Photos
    "https://www.googleapis.com/auth/photoslibrary",
    "https://www.googleapis.com/auth/photoslibrary.readonly",
    # Calendar
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

CREDENTIALS_FILE = "/opt/data/state/google_oauth.json"
TOKEN_FILE = "/opt/data/state/google_token.json"

def main():
    # Use the installed app from client secrets file
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    
    # For Desktop app: use oob (out-of-band) redirect — shows code in browser
    flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
    
    # Generate auth URL
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        login_hint="magilanss80@gmail.com",
    )
    
    print("=" * 70)
    print("🔗 Ссылка для авторизации:")
    print("=" * 70)
    print(auth_url)
    print("=" * 70)
    print()
    print("Что делать:")
    print("1. Открой ссылку в браузере (компьютер или телефон)")
    print("2. Войди под magilanss80@gmail.com")
    print("3. Нажми 'Allow' (разрешить доступ к Gmail, Drive, Photos)")
    print("4. Скопируй код подтверждения (длинная строка)")
    print("5. Отправь его сюда")
    print()
    print("ВАЖНО: Если Google спрашивает 'куда перенаправить' —")
    print("код появится прямо на странице, скопируй его оттуда.")


if __name__ == "__main__":
    main()
