#!/usr/bin/env python3
"""Daily key verification — run via SSH from container to host vault.

Usage (from container):
    ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 \
      'python3 /opt/data/vault/project_files/test_all_keys.py'

Or copy to vault directory and run directly on host.
"""

import json
import smtplib
import urllib.request
import urllib.error
import urllib.parse
import base64
from datetime import datetime, timezone

KEYS_PATH = "/opt/data/vault/keys.json"

def load_keys():
    with open(KEYS_PATH) as f:
        return json.load(f)

def test_deepseek(key_val):
    """Test DeepSeek API key."""
    url = "https://api.deepseek.com/models"
    headers = {"Authorization": f"Bearer {key_val}"}
    req = urllib.request.Request(url, method="GET", headers=headers)
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        models = [m["id"] for m in result.get("data", [])]
        return True, f"Models: {', '.join(models[:3])}"
    except Exception as e:
        return False, str(e)

def test_github(key_val):
    """Test GitHub PAT."""
    url = "https://api.github.com/user"
    headers = {
        "Authorization": f"Bearer {key_val}",
        "Accept": "application/vnd.github+json"
    }
    req = urllib.request.Request(url, method="GET", headers=headers)
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        return True, f"User: {result.get('login', '?')}"
    except Exception as e:
        return False, str(e)

def test_telegram(key_val):
    """Test Telegram bot token."""
    url = f"https://api.telegram.org/bot{key_val}/getMe"
    req = urllib.request.Request(url, method="GET")
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        result = json.loads(resp.read())
        if result.get("ok"):
            bot = result["result"]
            return True, f"@{bot.get('username', '?')} — {bot.get('first_name', '?')}"
        return False, f"API error: {result.get('description', '?')}"
    except Exception as e:
        return False, str(e)

def test_google_smtp(email, app_password):
    """Test Google SMTP login."""
    if "PLACEHOLDER" in app_password:
        return False, "PLACEHOLDER password"
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=15)
        server.starttls()
        server.login(email, app_password)
        server.quit()
        return True, "Login OK"
    except Exception as e:
        return False, str(e)

def test_google_gemini(key_val):
    """Test Google Gemini API key."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={key_val}"
    req = urllib.request.Request(url, method="GET")
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        count = len(result.get("models", []))
        return True, f"{count} models"
    except Exception as e:
        return False, str(e)

def test_regru(login, password):
    """Test Reg.ru API."""
    url = "https://api.reg.ru/api/regru2/nop"
    params = {
        "username": login,
        "password": password,
        "output_content_type": "json"
    }
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        result = json.loads(resp.read())
        return result.get("result") == "success", result.get("error_text", "OK")
    except Exception as e:
        return False, str(e)

def is_obfuscated(value):
    """Check if key value is obfuscated/masked."""
    if not isinstance(value, str):
        return False
    return "***" in value or "PLACEHOLDER" in value.upper()

def main():
    data = load_keys()
    keys = data.get("keys", {})
    results = []

    # Standard vault keys
    for key_id, entry in keys.items():
        val = entry.get("value", "")
        meta = entry.get("meta", {})
        provider = meta.get("provider", "")
        key_type = meta.get("type", "generic")
        desc = meta.get("description", key_id)

        result = {"id": key_id, "description": desc, "status": "unknown", "detail": ""}

        if is_obfuscated(val):
            result["status"] = "obfuscated"
            result["detail"] = f"Obfuscated value ({len(val)} chars)"
        elif provider == "deepseek":
            ok, detail = test_deepseek(val)
            result["status"] = "active" if ok else "inactive"
            result["detail"] = detail
        elif provider == "github":
            ok, detail = test_github(val)
            result["status"] = "active" if ok else "inactive"
            result["detail"] = detail
        elif provider == "telegram":
            ok, detail = test_telegram(val)
            result["status"] = "active" if ok else "inactive"
            result["detail"] = detail
        elif provider == "google" and key_type == "api_key":
            ok, detail = test_google_gemini(val)
            result["status"] = "active" if ok else "inactive"
            result["detail"] = detail
        elif key_type == "generic" and val == "type=api_key":
            result["status"] = "placeholder"
            result["detail"] = "Stub key"
        else:
            result["status"] = "skipped"
            result["detail"] = f"No test for type={key_type} provider={provider}"

        results.append(result)

    # Non-standard entries (top-level, outside "keys")
    # Google SMTP
    ga = data.get("google_anres87", {})
    if ga:
        ok, detail = test_google_smtp(ga.get("email", ""), ga.get("app_password", ""))
        results.append({"id": "google_anres87", "description": "Gmail anres87", "status": "active" if ok else "inactive", "detail": detail})

    gm = data.get("google_magilanss", {})
    if gm:
        ok, detail = test_google_smtp(gm.get("email", ""), gm.get("app_password", ""))
        results.append({"id": "google_magilanss80", "description": "Gmail magilanss80", "status": "active" if ok else "inactive", "detail": detail})

    # Reg.ru
    regru = data.get("regru_account", {}).get("value", {})
    if regru:
        ok, detail = test_regru(regru.get("login", ""), regru.get("password", ""))
        results.append({"id": "regru_account", "description": "Reg.ru API", "status": "active" if ok else "inactive", "detail": detail})

    # gh02 (top-level, not in keys dict)
    gh02 = data.get("gh02", {})
    if gh02:
        gh02_key = gh02.get("key", "")
        if is_obfuscated(gh02_key):
            results.append({"id": "gh02", "description": "GitHub PAT #2", "status": "obfuscated", "detail": f"Obfuscated ({len(gh02_key)} chars)"})
        else:
            ok, detail = test_github(gh02_key)
            results.append({"id": "gh02", "description": "GitHub PAT #2", "status": "active" if ok else "inactive", "detail": detail})

    # Print report
    now = datetime.now(timezone.utc).isoformat()
    active = [r for r in results if r["status"] == "active"]
    inactive = [r for r in results if r["status"] == "inactive"]
    obfuscated = [r for r in results if r["status"] == "obfuscated"]
    placeholder = [r for r in results if r["status"] == "placeholder"]

    print(f"=== KEY VERIFICATION REPORT — {now} ===")
    print(f"Total: {len(results)} | Active: {len(active)} | Inactive: {len(inactive)} | Obfuscated: {len(obfuscated)} | Placeholder: {len(placeholder)}")
    print()

    for r in results:
        icon = {"active": "🟢", "inactive": "🔴", "obfuscated": "⚠️", "placeholder": "⬜", "skipped": "⏭️", "unknown": "❓"}.get(r["status"], "❓")
        print(f"{icon} [{r['id']}] {r['description']}")
        print(f"   Status: {r['status']} — {r['detail']}")

    # Return exit code: 0 if all active, 1 if any issues
    issues = len(inactive) + len(obfuscated)
    return 0 if issues == 0 else 1

if __name__ == "__main__":
    exit(main())
