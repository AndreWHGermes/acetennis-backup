# Audio Player Embed Template

Use this EXACT template when adding audio to WordPress posts. DO NOT use inline onclick handlers with complex quoting — they WILL break during XML-RPC serialization.

## Player HTML Template

Copy this block and insert into `post_content` before the CTA section:

```html
<div style="margin:24px 0;padding:0;background:#f0f9ff;border:1px solid #bae6fd;border-radius:12px;overflow:hidden">
<div style="padding:14px 18px;display:flex;align-items:center;gap:12px">
<div style="width:40px;height:40px;background:#0284c7;border-radius:50%;display:flex;align-items:center;justify-content:center;flex-shrink:0">
<span style="color:white;font-size:18px">▶</span></div>
<div>
<div style="font-weight:bold;color:#0c4a6e;font-size:15px">🎧 Слушать статью</div>
<div style="font-size:12px;color:#64748b">Озвучка нейроголосом Светланы · N MB · кнопки скорости</div>
</div>
</div>
<audio id="article-audio" src="AUDIO_URL_HERE" preload="none" style="width:100%;height:40px;display:block"></audio>
<div style="display:flex;gap:4px;padding:0 18px 14px 18px">
<button onclick="document.getElementById('article-audio').playbackRate=1" style="background:#0284c7;color:white;border:none;border-radius:6px;padding:6px 14px;font-size:13px;cursor:pointer">1×</button>
<button onclick="document.getElementById('article-audio').playbackRate=1.25" style="background:#e2e8f0;color:#334155;border:none;border-radius:6px;padding:6px 14px;font-size:13px;cursor:pointer">1.25×</button>
<button onclick="document.getElementById('article-audio').playbackRate=1.5" style="background:#e2e8f0;color:#334155;border:none;border-radius:6px;padding:6px 14px;font-size:13px;cursor:pointer">1.5×</button>
<button onclick="document.getElementById('article-audio').playbackRate=2" style="background:#e2e8f0;color:#334155;border:none;border-radius:6px;padding:6px 14px;font-size:13px;cursor:pointer">2×</button>
</div>
</div>
```

## Speed Button Active State (add as <script> after player)

```html
<script>
(function(){
  var btns = document.querySelectorAll('button[onclick*="playbackRate"]');
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      btns.forEach(function(x){ x.style.background='#e2e8f0'; x.style.color='#334155'; });
      b.style.background='#0284c7'; b.style.color='white';
    });
  });
})();
</script>
```

## Audio Generation

Use edge-tts with SSML for natural pauses:

```python
import asyncio, edge_tts, re, os

with open('/tmp/article_text.txt') as f:
    text = f.read()

# SSML conversion
text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
text = re.sub(r'\. ', '. <break time="400ms"/> ', text)
text = re.sub(r', ', ', <break time="150ms"/> ', text)
text = re.sub(r'! ', '! <break time="400ms"/> ', text)
text = re.sub(r'\? ', '? <break time="400ms"/> ', text)

paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
body = '\n<break time="500ms"/>\n'.join(f'<s>{p}</s>' for p in paragraphs)

ssml = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU"><voice name="ru-RU-SvetlanaNeural"><prosody rate="-8%" pitch="+0Hz">{body}</prosody></voice></speak>'

async def go():
    communicate = edge_tts.Communicate(ssml, 'ru-RU-SvetlanaNeural')
    await communicate.save('/tmp/article_audio.mp3')
asyncio.run(go())

size = os.path.getsize('/tmp/article_audio.mp3')
print(f'Size: {size/1024/1024:.1f} MB')
```

Run: `timeout 300 /opt/hermes/.venv/bin/python3 /tmp/gen_audio.py`

## Upload to WordPress

```python
# Upload as media attachment
with open('/tmp/article_audio.mp3', 'rb') as f:
    audio_data = f.read()
result = server.wp.uploadFile(1, user, pwd, {
    'name': 'article-slug-audio.mp3',
    'type': 'audio/mpeg',
    'bits': xmlrpc.client.Binary(audio_data),
    'overwrite': True,
})
audio_url = result['url']
```

## Pitfalls

1. **Inline onclick breaks**: DO NOT use onclick with complex nested quotes. WordPress XML-RPC mangles them — raw JS fragments like `b.style.background='#e2e8f0');this.style.background='#02` appear on the live page. Root cause: XML-RPC serialization corrupts nested function calls. Use the simple `document.getElementById('article-audio').playbackRate=X` pattern — single quotes only, no nested function calls, no `this.parentElement.querySelectorAll`.
2. **audio ID must be unique**: Use article-specific ID (e.g. `article-audio`, `hp-audio`) to avoid conflicts with other players on the page.
3. **SSML text extraction**: Strip ALL HTML from article before TTS. Use `re.sub(r'<[^>]+>', ' ', html)` then `re.sub(r'\s+', ' ', text).strip()`.
4. **File size**: 10k chars ≈ 5-7 MB MP3. WordPress `upload_max_filesize` on Timeweb may limit to 8MB. If audio > 8MB, split text or use spbstairs.info hosting.
5. **Player MUST use `<audio>` tag with simple onclick**: The broken player from 16.06.2026 (raw CSS/JS visible on page) was caused by inline `onclick` with `querySelectorAll` + `forEach` + nested style assignments. NEVER repeat that pattern. Use the template above EXACTLY.
5. **Player style — compact not bulky**: User prefers compact audio player (thin bar, not large blue widget). Use the template above — it's already compact with inline speed buttons.
