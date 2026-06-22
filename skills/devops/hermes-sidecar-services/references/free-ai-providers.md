# Free AI Provider Landscape (June 2026)

Last researched: 2026-06-21. Server: 91.132.57.16, container with 185-380MB free RAM.

## Working Email Access

**anres87@gmail.com** — IMAP via App Password `xlwbwldabrtlucul`:
- Can read verification emails automatically
- Python: `imaplib.IMAP4_SSL('imap.gmail.com')` + `login('anres87@gmail.com', app_password)`
- Use this email for ALL new service registrations — verification codes are auto-readable

**magilanss80@gmail.com** — NO working access. Password `a6b7q3lkz` fails IMAP/SMTP.
Do NOT register new services with this email.

## IMAP Email Verification Pattern

```python
import imaplib, email, re, time

def get_verification_link(sender_pattern, timeout=60):
    imap = imaplib.IMAP4_SSL('imap.gmail.com')
    imap.login('anres87@gmail.com', 'xlwbwldabrtlucul')
    imap.select('INBOX')
    start = time.time()
    while time.time() - start < timeout:
        status, messages = imap.search(None, 'FROM', sender_pattern)
        if messages[0]:
            ids = messages[0].split()
            status, data = imap.fetch(ids[-1], '(RFC822)')
            msg = email.message_from_bytes(data[0][1])
            for part in msg.walk():
                if part.get_content_type() == 'text/html':
                    html = part.get_payload(decode=True).decode()
                    links = re.findall(r'https?://[^\s\"<>]*(?:verify|confirm|magic|signin|reset)[^\s\"<>]*',
                                       html, re.IGNORECASE)
                    if links:
                        imap.close()
                        return links[0]
        time.sleep(3)
    imap.close()
    return None
```

## Headless Browser Limitation

**Critical:** Most services use JavaScript redirects for magic links (Stytch, Auth0, custom).
Browserbase headless browser CANNOT follow these — page goes blank after redirect.
**Fix:** The user must click the link in their own browser, OR services must use
plain-text verification codes (not JS redirects).

## Provider Status

### Groq — 🔶 Stuck at JS redirect
- URL: console.groq.com
- Free: 30 req/min. Models: Llama 4 Scout, Llama 3.3 70B, GPT OSS 120B, Qwen 3 32B,
  Whisper Large v3
- Registration: email → magic link → Stytch JS redirect → FAILS in headless
- Magic link format: `https://stytch.com/v1/magic_links/redirect?...`
- **Fix:** User clicks link in their browser, then navigates to console.groq.com/keys

### Cohere — 🔶 Password issue
- URL: dashboard.cohere.com
- Free: trial key. Models: Command R, Command R+
- Account created with anres87@gmail.com / H3rmes_BM_Free!
- Email confirmed via SendGrid link (clicked successfully)
- Login fails: "Invalid email or password"
- Password reset email requested but not received
- **Fix:** User resets password via dashboard.cohere.com, then gets API key

### Mistral — ❌ Blocked by Google OAuth
- URL: console.mistral.ai
- Free: 1 req/sec. Models: mistral-tiny, mistral-small, mistral-medium
- anres87@gmail.com account is Google-linked → requires OAuth → FAILS in headless
- magilanss80@gmail.com registration: verification code sent but inbox inaccessible
- **Fix:** User registers fresh account on console.mistral.ai with email+password

### Cloudflare Workers AI — ❌ Anti-bot
- URL: dash.cloudflare.com/sign-up
- Free: 10K req/day. Models: Llama 3 70B, Mistral
- Cloudflare's own anti-bot challenge blocks headless browser ("Just a moment...")
- **Fix:** User registers on their PC

### HuggingFace — ❌ CloudFront 403
- URL: huggingface.co
- AWS CloudFront blocks the browser
- **Fix:** User registers on their PC

### EastAI / TokenDance — ❌ Needs funding
- URL: token.eastai.com
- Account: linjuan / LingJuan123 — 38 models (Claude Opus 4.8, GPT-5.5, etc.)
- Account: hermes_bm / H3rmes_BM_2026! — registered, API key created
- Both: $0 balance → API returns 401 "Invalid token"
- **Fix:** Top up balance via WeChat (minimum ¥7 ≈ 70₽)

## Recommended Registration Order (User on PC)

1. Groq — console.groq.com → anres87@gmail.com → get API key → 30 req/min free
2. Cohere — dashboard.cohere.com → anres87@gmail.com → reset password → API key
3. Cloudflare — dash.cloudflare.com → register → Workers AI token → 10K req/day free
4. Mistral — console.mistral.ai → register fresh → API key → 1 req/sec free
