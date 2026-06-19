# Audio Player for Blog Articles

## Architecture

Two-tier TTS system:

```
Article text → SSML converter → edge-tts (Svetlana Neural) → MP3 → WordPress media → Player widget
```

**Cost:** 0₽ (edge-tts is free, no API key, no limits)
**Quality:** Microsoft Neural voice — near-human Russian speech
**Generation:** ONE-TIME at publish. MP3 stored on server. Unlimited plays.

## Voice: Svetlana (ru-RU-SvetlanaNeural)

Available via edge-tts Python library. Two Russian voices:
- `ru-RU-SvetlanaNeural` — female, clear, natural (RECOMMENDED)
- `ru-RU-DmitryNeural` — male, deeper

Install: `uv pip install edge-tts`

## SSML for Expression

Raw text → edge-tts: monotonous, ignores punctuation.
SSML with explicit breaks: expressive, natural pauses.

### Conversion rules (text_to_ssml function):

| Punctuation | SSML tag |
|---|---|
| `. ` (period + space) | `. <break time="400ms"/> ` |
| `! ` / `? ` | `! <break time="400ms"/> ` |
| `, ` | `, <break time="150ms"/> ` |
| `: ` | `: <break time="200ms"/> ` |
| `— ` | `— <break time="100ms"/> ` |
| Paragraph break | `<break time="500ms"/>` between `<s>` blocks |
| Question intonation | Wrap in `<prosody pitch="+15%">...</prosody>` |

### SSML template:

```xml
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU">
<voice name="ru-RU-SvetlanaNeural">
<prosody rate="-8%" pitch="+0Hz">
<s>Sentence one. <break time="400ms"/> Sentence two, <break time="150ms"/> with comma.</s>
<break time="500ms"/>
<s>Next paragraph.</s>
</prosody>
</voice>
</speak>
```

**Rate:** -8% (slightly slower than default — clearer for long-form)
**Pitch:** +0Hz (natural)

## Generation Script

`scripts/generate-audio.py` — full pipeline:
1. Read text file
2. Convert to SSML with text_to_ssml()
3. Generate MP3 via edge_tts.Communicate(ssml, voice).save()
4. Output: MP3 file

## Audio Hosting Strategy

**Problem:** gptconnect.tw1.ru is on Timeweb shared hosting — no SSH access, no direct file upload. XML-RPC `wp.uploadFile` works for images (<1MB) but large MP3 files (5-15MB) are unreliable.

**Solution:** Host audio files on our own server (91.132.57.16) via Caddy, serve over HTTPS through the existing spbstairs.info domain.

### Caddy Configuration

Added a `/audio/*` path handler to the spbstairs.info block in `/etc/caddy/Caddyfile`:

```
spbstairs.info, blog.spbstairs.info, www.spbstairs.info {
	handle_path /audio/* {
		root * /var/www/audio
		file_server
	}
	reverse_proxy 172.17.0.4:80
}
```

Files go to `/var/www/audio/` on the host. Accessible at `https://spbstairs.info/audio/<filename>.mp3`.

### Upload Flow

```bash
# Copy MP3 to host
sshpass -e scp /tmp/article_audio.mp3 root@91.132.57.16:/var/www/audio/

# Caddy reload after any config change
ssh root@91.132.57.16 "caddy reload --config /etc/caddy/Caddyfile"
```

### Article Embed

```html
<audio id="gpt-audio" src="https://spbstairs.info/audio/pearl_audio.mp3"></audio>
```

**Note:** The `handle_path` directive strips the `/audio` prefix before serving files — so `/var/www/audio/pearl_audio.mp3` is served at `/audio/pearl_audio.mp3`.

**DNS requirement:** spbstairs.info DNS A-record must point to 91.132.57.16. If DNS points elsewhere (e.g., registrar parking), audio won't resolve. Fix via Reg.ru API or web panel.

## Audio Hosting Strategy (old — WordPress Media)

For completeness, uploading to WordPress Media Library also works when feasible:

`scripts/tts-player.js` — floating audio bar (bottom-right corner).

**Features:**
- Play/Pause button (▶️ Слушать / ⏸ Пауза)
- Speed buttons: 1×, 1.25×, 1.5×, 2× (like YouTube)
- Active speed highlighted in blue
- Uses native `<audio>` element — no dependencies
- Plays pre-generated MP3 from WordPress media

**Embedding in article:**
```html
<!-- Insert at end of post_content -->
<style>...</style>
<div id="gpt-audio-bar">...</div>
<audio id="gpt-audio" src="MP3_URL"></audio>
<script>...</script>
```

## Pitfalls

1. **await outside function** — edge-tts in `python3 -c` needs explicit `asyncio.run()` wrapper. Use heredoc `<< 'PYEOF'` for multi-line scripts.
2. **SSML file size** — 10k chars text → ~10MB MP3 (breaks add silence). Regular text → ~1MB. SSML is larger but better quality.
3. **Edge-tts sometimes slow** — 17k chars SSML can take 5-8 minutes. Always run in background with notify_on_complete=true.
4. **Test before full generation** — send 30-sec test to user via Telegram MEDIA before generating full article. Saves time on re-runs.
5. **WordPress media accepts .mp3** — upload via XML-RPC wp.uploadFile with type='audio/mpeg'. Works fine up to 50MB.
6. **Yandex Alisa voice** — NOT free. Yandex SpeechKit has free grant for new accounts, then ~0.50₽/1000 chars. Per-article (~10k chars) = ~5₽. Architecture identical: generate once, store MP3, unlimited plays. Requires Yandex Cloud account + API key.
