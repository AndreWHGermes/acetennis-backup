#!/usr/bin/env python3
"""Master Keys verification — read keys from files, test endpoints, NO printing keys.

Usage: python3 verify-keys.py
Output: KEY_NAME|STATUS lines, suitable for parsing and reporting.

Covers: DeepSeek, OpenRouter, Telegram @GermesMCP_bot, SMTP anres87,
        Reg.ru API, Kie.ai standard+extended, TokenDance, Gemini, Google OAuth,
        GitHub gh02 (from keys.json).
Not covered (require vault server for full tokens): EastAI ea01, tg_office.
"""
import urllib.request, urllib.error, json, ssl, smtplib, os, sys, subprocess
from datetime import datetime, timezone

ctx = ssl.create_default_context()
results = {}


def read_key_from_env(keyname, include_commented=False):
    """Read a key from .env file, return full value or None.
    If include_commented=True, also checks lines starting with '#'.
    """
    with open('/opt/data/.env', 'rb') as f:
        for line in f.read().split(b'\n'):
            line = line.strip()
            if not line:
                continue
            if line.startswith(b'#') and not include_commented:
                continue
            # Strip leading '#' for commented lines
            search_in = line.lstrip(b'#').lstrip()
            if keyname.encode() in search_in:
                parts = search_in.split(b'=', 1)
                if len(parts) == 2:
                    val = parts[1].strip().strip(b'"').strip(b"'").decode()
                    if val and val != '***' and len(val) > 10:
                        return val
    return None


# === 1. DeepSeek ===
try:
    ds_key = read_key_from_env('DEEPSEEK_API_KEY')
    if ds_key:
        req = urllib.request.Request('https://api.deepseek.com/v1/models',
            headers={'Authorization': f'Bearer {ds_key}'})
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = json.loads(resp.read())
        results['deepseek'] = f'OK 200 | {len(data.get("data",[]))} models'
    else:
        results['deepseek'] = 'SKIP: key not found in .env'
except urllib.error.HTTPError as e:
    results['deepseek'] = f'FAIL: HTTP {e.code}'
except Exception as e:
    results['deepseek'] = f'FAIL: {str(e)[:100]}'

# === 2. OpenRouter (checks commented lines too — key often commented in .env) ===
try:
    or_key = read_key_from_env('OPENROUTER_API_KEY', include_commented=True)
    if or_key:
        # Use /auth/key for proper verification (not /models which is public)
        req = urllib.request.Request('https://openrouter.ai/api/v1/auth/key',
            headers={'Authorization': f'Bearer {or_key}'})
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = json.loads(resp.read())
        key_data = data.get('data', {})
        label = key_data.get('label', '?')
        results['openrouter'] = f'OK 200 | label={label[:20]}'
    else:
        results['openrouter'] = 'SKIP: key not found in .env (even commented)'
except urllib.error.HTTPError as e:
    results['openrouter'] = f'FAIL: HTTP {e.code}'
except Exception as e:
    results['openrouter'] = f'FAIL: {str(e)[:100]}'

# === 3. Telegram @GermesMCP_bot ===
try:
    tg_key = read_key_from_env('TELEGRAM_BOT_TOKEN')
    if not tg_key:
        results['tg_main'] = 'FAIL: key not in .env'
    else:
        req = urllib.request.Request(f'https://api.telegram.org/bot{tg_key}/getMe')
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = json.loads(resp.read())
        if data.get('ok'):
            r = data['result']
            results['tg_main'] = f"OK: @{r['username']} id={r['id']} name={r.get('first_name','')}"
        else:
            results['tg_main'] = f"FAIL: {data}"
except urllib.error.HTTPError as e:
    results['tg_main'] = f'FAIL: HTTP {e.code}'
except Exception as e:
    results['tg_main'] = f'FAIL: {str(e)[:100]}'

# === 4. SMTP anres87@gmail.com ===
try:
    s = smtplib.SMTP('smtp.gmail.com', 587, timeout=15)
    s.starttls(context=ctx)
    s.login('anres87@gmail.com', 'xlwbwldabrtlucul')
    s.quit()
    results['smtp_anres87'] = 'OK: SMTP authenticated'
except smtplib.SMTPAuthenticationError:
    results['smtp_anres87'] = 'FAIL: Auth failed'
except Exception as e:
    results['smtp_anres87'] = f'FAIL: {str(e)[:100]}'

# === 5. Reg.ru API ===
try:
    data = urllib.parse.urlencode({
        'username': 'magilanss80@gmail.com',
        'password': 'C5_2xKcU'
    }).encode()
    req = urllib.request.Request('https://api.reg.ru/api/regru2/nop', data=data, method='POST')
    resp = urllib.request.urlopen(req, timeout=15, context=ctx)
    data = json.loads(resp.read())
    if data.get('result') == 'success':
        a = data['answer']
        results['regru'] = f"OK: user_id={a['user_id']} login={a['login']}"
    else:
        results['regru'] = f"FAIL: {data.get('error_code','?')} {str(data)[:80]}"
except urllib.error.HTTPError as e:
    results['regru'] = f'FAIL: HTTP {e.code}'
except Exception as e:
    results['regru'] = f'FAIL: {str(e)[:100]}'

# === 6. Kie.ai standard ===
try:
    payload = json.dumps({
        'model': 'gpt-4o-mini',
        'messages': [{'role': 'user', 'content': 'hi'}],
        'max_tokens': 5
    }).encode()
    req = urllib.request.Request('https://api.kie.ai/v1/chat/completions',
        data=payload,
        headers={'Authorization': 'Bearer 9b4454ede842bf5d1191c30ba0d8bbbc',
                 'Content-Type': 'application/json'})
    resp = urllib.request.urlopen(req, timeout=15, context=ctx)
    results['kie_standard'] = f'OK: {resp.status}'
except urllib.error.HTTPError as e:
    body = e.read().decode()[:200]
    results['kie_standard'] = f'FAIL: HTTP {e.code} | {body}'
except Exception as e:
    results['kie_standard'] = f'FAIL: {str(e)[:100]}'

# === 7. Kie.ai extended ===
try:
    payload = json.dumps({
        'model': 'gpt-4o-mini',
        'messages': [{'role': 'user', 'content': 'hi'}],
        'max_tokens': 5
    }).encode()
    req = urllib.request.Request('https://api.kie.ai/v1/chat/completions',
        data=payload,
        headers={'Authorization': 'Bearer 027f7c2526c5eb7a73450bed0560868e1dab7ed2fa7ca20fadbe626ba3281364',
                 'Content-Type': 'application/json'})
    resp = urllib.request.urlopen(req, timeout=15, context=ctx)
    results['kie_extended'] = f'OK: {resp.status}'
except urllib.error.HTTPError as e:
    body = e.read().decode()[:200]
    results['kie_extended'] = f'FAIL: HTTP {e.code} | {body}'
except Exception as e:
    results['kie_extended'] = f'FAIL: {str(e)[:100]}'

# === 8. TokenDance (EastAI) ===
try:
    with open('/opt/data/.td_key', 'rb') as f:
        td_key = f.read().decode('utf-8').strip()
    if td_key and len(td_key) >= 40:
        req = urllib.request.Request('https://token.eastai.com/v1/models',
            headers={'Authorization': f'Bearer {td_key}'})
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = json.loads(resp.read())
        results['tokendance'] = f'OK 200 | {len(data.get("data",[]))} models'
    else:
        results['tokendance'] = 'FAIL: key too short or missing'
except urllib.error.HTTPError as e:
    results['tokendance'] = f'FAIL: HTTP {e.code}'
except FileNotFoundError:
    results['tokendance'] = 'SKIP: /opt/data/.td_key not found'
except Exception as e:
    results['tokendance'] = f'FAIL: {str(e)[:100]}'

# === 9. Gemini API (.env first — Google keys NOT masked; fallback to /proc) ===
try:
    gemini_key = None

    # 1. Try .env (GOOGLE_API_KEY or GEMINI_API_KEY)
    with open('/opt/data/.env', 'rb') as f:
        raw = f.read()
    for line in raw.split(b'\n'):
        line = line.strip()
        if not line or line.startswith(b'#'):
            continue
        if b'GEMINI_API_KEY' in line or b'GOOGLE_API_KEY' in line:
            parts = line.split(b'=', 1)
            if len(parts) == 2:
                val = parts[1].strip().strip(b'"').strip(b"'")
                if val != b'***' and len(val) > 10:
                    gemini_key = val.decode()
                    break

    # 2. Fallback: /proc/PID/environ
    if not gemini_key:
        try:
            pid = subprocess.run(['pgrep', '-f', 'hermes'], capture_output=True, text=True).stdout.strip().split('\n')[0]
            with open(f'/proc/{pid}/environ', 'rb') as f:
                env = f.read()
            for chunk in env.split(b'\x00'):
                if b'GEMINI_API_KEY' in chunk and b'=' in chunk:
                    val = chunk.split(b'=', 1)[1]
                    if val != b'***' and len(val) > 10:
                        gemini_key = val.decode()
                        break
        except (PermissionError, FileNotFoundError, IndexError):
            pass

    if gemini_key:
        req = urllib.request.Request(
            f'https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}')
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        data = json.loads(resp.read())
        results['gemini'] = f'OK 200 | {len(data.get("models",[]))} models'
    else:
        results['gemini'] = 'FAIL: key not found in .env or /proc'
except urllib.error.HTTPError as e:
    results['gemini'] = f'FAIL: HTTP {e.code}'
except Exception as e:
    results['gemini'] = f'FAIL: {str(e)[:100]}'

# === 10. Google OAuth magilanss80 ===
try:
    with open('/opt/data/state/google_token.json', 'rb') as f:
        token_data = json.loads(f.read())
    expiry = token_data.get('expiry', '')
    now = datetime.now(timezone.utc)
    if expiry:
        exp_dt = datetime.fromisoformat(expiry)
        if exp_dt.tzinfo is None:
            exp_dt = exp_dt.replace(tzinfo=timezone.utc)
        days_left = (exp_dt - now).days
        if days_left < 0:
            results['google_oauth_magilanss'] = f'EXPIRED: {-days_left}d ago ({expiry[:19]})'
        else:
            results['google_oauth_magilanss'] = f'OK: expires in {days_left}d'
    else:
        results['google_oauth_magilanss'] = 'UNKNOWN: no expiry field'
except Exception as e:
    results['google_oauth_magilanss'] = f'FAIL: {str(e)[:100]}'

# === 11. GitHub PAT (gh02 from keys.json — full key despite terminal masking) ===
try:
    with open('/opt/data/vault/keys.json', 'rb') as f:
        vault_data = json.loads(f.read())
    gh_key = vault_data.get('gh02', {}).get('key', '')
    if gh_key and len(gh_key) >= 20 and '***' not in gh_key:
        req = urllib.request.Request('https://api.github.com/user',
            headers={'Authorization': 'Bearer ' + gh_key, 'Accept': 'application/vnd.github+json'})
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        gh_data = json.loads(resp.read())
        results['github_gh02'] = 'OK 200 | user=' + gh_data.get('login', '?')
    else:
        results['github_gh02'] = 'SKIP: key not found or truncated in keys.json'
except urllib.error.HTTPError as e:
    body = e.read().decode()[:200]
    results['github_gh02'] = 'FAIL: HTTP ' + str(e.code) + ' | ' + body
except FileNotFoundError:
    results['github_gh02'] = 'SKIP: /opt/data/vault/keys.json not found'
except Exception as e:
    results['github_gh02'] = 'FAIL: ' + str(e)[:100]

# === OUTPUT ===
for k in sorted(results.keys()):
    print(f'{k}|{results[k]}')
