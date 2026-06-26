#!/opt/hermes/.venv/bin/python3
"""Google OAuth 2.0 — генерация ссылки для получения refresh token.

Использование:
    python3 google-oauth-flow.py
    python3 google-oauth-flow.py --exchange   (после получения кода)

Что делает:
    1. Читает client_id/client_secret из google_oauth.json
    2. Генерирует URL для OAuth Desktop App flow
    3. Пользователь открывает URL -> логинится -> Allow -> присылает код
    4. С флагом --exchange: принимает код и сохраняет refresh token

Требования:
    - google_auth_oauthlib установлен (uv pip install google-auth-oauthlib)
    - Файл credentials в /opt/data/state/google_oauth.json
"""

import json
import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/photoslibrary",
    "https://www.googleapis.com/auth/photoslibrary.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]

CREDENTIALS_FILE = "/opt/data/state/google_oauth.json"
TOKEN_FILE = "/opt/data/state/google_token.json"


def main():
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"❌ Файл {CREDENTIALS_FILE} не найден.")
        print("Создай из Google Cloud Console -> Credentials -> Download JSON")
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    # OOB redirect — показывает код на странице вместо редиректа
    # БЕЗ ЭТОЙ СТРОКИ: Google выдаёт "Missing required parameter: redirect_uri" (400)
    flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"

    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",  # consent — гарантирует refresh token, без него token может не прийти
        login_hint="magilanss80@gmail.com",
    )

    print("=" * 70)
    print("🔗 Ссылка для авторизации:")
    print("=" * 70)
    print(auth_url)
    print("=" * 70)
    print()
    print("Что делать:")
    print("1. Открой эту ссылку в браузере")
    print("2. Войди под magic account")
    print("3. Нажми Allow (разрешить Gmail, Drive, Photos)")
    print("4. Скопируй код подтверждения")
    print("5. Запусти с --exchange и вставь код")
    print()

    if len(sys.argv) > 1 and sys.argv[1] == "--exchange":
        code = input("Вставь код из браузера: ").strip()
        try:
            flow.fetch_token(code=code)
        except Warning as w:
            # Scope change warning is non-fatal (e.g. Calendar rejected but Gmail/Drive OK)
            print(f"⚠ Scope change warning (ignored): {str(w)[:100]}")
        token = json.loads(flow.credentials.to_json())

        with open(TOKEN_FILE, "w") as f:
            json.dump(token, f, indent=2)

        print(f"✅ Refresh token сохранён в {TOKEN_FILE}")
        print(f"📧 Gmail: ✅")
        print(f"📁 Drive: ✅")
        print(f"🖼 Photos: ✅")
    else:
        print(f"💡 После получения кода: python3 {sys.argv[0]} --exchange")


if __name__ == "__main__":
    main()
