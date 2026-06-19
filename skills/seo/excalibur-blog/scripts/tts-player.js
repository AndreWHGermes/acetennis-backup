/**
 * GPT Connect Audio Player — floating TTS button for WordPress.
 * Uses browser's built-in Web Speech API (no server, no API keys, free).
 *
 * Drop-in: add as <script> in WordPress footer or via Customizer.
 * Works in Chrome, Edge, Safari (all support Russian SpeechSynthesis).
 *
 * Features:
 *   - Floating "▶️ Слушать" button (bottom-right)
 *   - Reads article text aloud in Russian
 *   - Play / Pause / Resume
 *   - Auto-finds native Russian voice
 *   - Skips nav, header, footer, code blocks
 */
(function() {
  if (!window.speechSynthesis) return;

  let speaking = false, paused = false;
  let utterance = null;
  let sentences = [], currentIdx = 0;
  let ruVoice = null;

  function findRuVoice() {
    const voices = speechSynthesis.getVoices();
    ruVoice = voices.find(v => v.lang.startsWith('ru') && v.localService) ||
              voices.find(v => v.lang.startsWith('ru'));
  }
  speechSynthesis.onvoiceschanged = findRuVoice;
  findRuVoice();

  const btn = document.createElement('button');
  btn.id = 'gpt-tts-btn';
  btn.innerHTML = '▶️ Слушать';
  btn.title = 'Прослушать статью';
  btn.style.cssText = `
    position:fixed; bottom:24px; right:24px; z-index:9999;
    background:#2563eb; color:#fff; border:none; border-radius:50px;
    padding:14px 24px; font-size:16px; font-weight:700; cursor:pointer;
    box-shadow:0 4px 20px rgba(37,99,235,0.4);
    transition:transform 0.2s,box-shadow 0.2s;
    font-family:-apple-system,BlinkMacSystemFont,sans-serif;
  `;
  btn.addEventListener('mouseenter', () => { btn.style.transform='scale(1.05)'; });
  btn.addEventListener('mouseleave', () => { btn.style.transform='scale(1)'; });
  document.body.appendChild(btn);

  function getArticleText() {
    const article = document.querySelector('.entry-content') ||
                    document.querySelector('article') ||
                    document.querySelector('.post-content') ||
                    document.querySelector('main') ||
                    document.body;
    const walker = document.createTreeWalker(article, NodeFilter.SHOW_TEXT, {
      acceptNode: function(node) {
        const parent = node.parentElement;
        if (!parent || parent.closest('nav,header,footer,script,style,noscript,code,pre')) return NodeFilter.FILTER_REJECT;
        if (parent.closest('#gpt-tts-btn')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    let text = '';
    while (walker.nextNode()) text += walker.currentNode.textContent + ' ';
    sentences = text.replace(/\s+/g, ' ').split(/(?<=[.!?…])\s+/).filter(s => s.length > 5).map(s => s.trim());
    return sentences;
  }

  function speakNext() {
    if (currentIdx >= sentences.length) { stopSpeaking(); return; }
    utterance = new SpeechSynthesisUtterance(sentences[currentIdx]);
    utterance.lang = 'ru-RU'; utterance.rate = 0.95; utterance.pitch = 1.0; utterance.volume = 1.0;
    if (ruVoice) utterance.voice = ruVoice;
    utterance.onend = function() { currentIdx++; currentIdx < sentences.length ? speakNext() : stopSpeaking(); };
    utterance.onerror = function(e) { if (e.error !== 'canceled' && e.error !== 'interrupted') { currentIdx++; speakNext(); } };
    speechSynthesis.speak(utterance);
  }

  function stopSpeaking() { speechSynthesis.cancel(); speaking = false; paused = false; currentIdx = 0; btn.innerHTML = '▶️ Слушать'; btn.style.background = '#2563eb'; }
  function pauseSpeaking() { speechSynthesis.pause(); paused = true; btn.innerHTML = '▶️ Продолжить'; btn.style.background = '#d97706'; }
  function resumeSpeaking() { speechSynthesis.resume(); paused = false; btn.innerHTML = '⏸ Пауза'; btn.style.background = '#2563eb'; }
  function startSpeaking() {
    if (sentences.length === 0) getArticleText();
    if (sentences.length === 0) return;
    speaking = true; paused = false; currentIdx = 0;
    btn.innerHTML = '⏸ Пауза'; btn.style.background = '#2563eb';
    speakNext();
  }

  btn.addEventListener('click', function() {
    if (!speaking) startSpeaking();
    else if (paused) resumeSpeaking();
    else pauseSpeaking();
  });

  setTimeout(getArticleText, 1000);
})();
