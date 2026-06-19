# APK Delivery Troubleshooting

## The Problem
After building `app-release.apk`, the user can't see or download the file despite sending it via Telegram.

## Root Causes Found

### 1. Masked Token in config.dart
When the Hermes framework renders config files, it replaces bot tokens with `***` in the display:
```
static String get botToken => '8887199277:***';
```
But the ACTUAL file (on disk) may also contain `***` if the token was written that way in a previous session. This means:
- `sendMessage` and `sendDocument` API calls silently fail (401 Unauthorized or 404 Not Found)
- The user never receives the APK
- The agent thinks it sent the file successfully

**Fix:** Always verify config.dart tokens BEFORE building:
```
cat /opt/data/hermes_voice_app/lib/config.dart | grep botToken
```
If you see `***`, the token is corrupted. Ask the user for the real token from BotFather.

### 2. 404 vs 401
- **404 "Not Found"** from Telegram API = token is malformed or truncated (e.g., `8887199277:***` as literal string)
- **401 "Unauthorized"** = correct format, wrong token
- **200 "ok":true** = token is valid

Always run `curl -s 'https://api.telegram.org/bot<TOKEN>/getMe'` to verify the token BEFORE any sendDocument call.

### 3. MEDIA: path in send_message
The `send_message(message: "MEDIA:/path/to/file")` sends the file as a Telegram attachment. The file must exist at the specified path. If the path is wrong, the message still "succeeds" but the file never arrives.

## Diagnostic Checklist
When user says "APK не пришёл":
1. ✅ File exists? `ls -lh build/.../app-release.apk` — should be ~20 MB
2. ✅ File is valid? `head -c 4 file | xxd` — should show PK\x03\x04
3. ✅ Token is real? `curl -s 'https://api.telegram.org/bot$(cat config.dart | grep botToken | head -1)/getMe'` — should return ok:true
4. ✅ SendDocument worked? Check the HTTP response body, not just status code
5. ✅ File < 50 MB? Release APK is ~20 MB, debug ~87 MB (too big)

## The Only Reliable Delivery Method
1. Read config.dart to confirm REAL tokens exist
2. Verify with getMe
3. Use `send_message(message: "MEDIA:/path/to/apk\nCaption text", target: "telegram")`
4. Tell user explicitly: "Файл отправлен — нажми на него в чате, чтобы скачать"
5. Wait for user to confirm they see it before moving on
