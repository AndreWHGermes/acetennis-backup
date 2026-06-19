# Voice Assistant Reference — Windows 10 + Open Interpreter

## Проверенная конфигурация (сессия 05.06.2026)

**Окружение:** Windows 10 19044.5247, Python 3.13.0, USB-микрофон
**Установка:** `pip install speechrecognition pyaudio pyttsx3 open-interpreter`

## Поиск рабочего device_index микрофона

speech_recognition видит много копий одного микрофона. Не все работают:

```powershell
python -c "import speech_recognition as sr; [print(i, m) for i, m in enumerate(sr.Microphone.list_microphone_names())]"
```

Проверенные индексы для Logitech USB Headset на Windows 10:
- **index 18 (работает)** — уровень шума ~816, распознаёт речь
- index 8 — слышит, но уровень шума ~10203, Google не распознаёт
- index 1 — таймаут
- system default (`sr.Microphone()`) — таймаут

Не все Logitech USB индексы одинаковы — только один работал стабильно. При перезагрузке Windows индексы могут меняться.

## Claude Code + DeepSeek через ANTHROPIC_CUSTOM_MODEL_OPTIONS

Claude Code (v2.1.165) официально поддерживает сторонние API через переменную окружения:
- Источник: https://code.claude.com/docs/en/overview → "third-party providers"
- Установка: `npm install -g @anthropic-ai/claude-code`

**Скрипт запуска (claude_deepseek.cmd):**
```cmd
@echo off
set ANTHROPIC_CUSTOM_MODEL_OPTIONS=deepseek-chat:openai:https://api.deepseek.com/v1:sk-49e...
claude %*
```

Формат: `<model-id>:openai:<base_url>:<api_key>`

**Важно:** Claude Code также требует подключения к api.anthropic.com для лицензирования/активации. Без Anthropic API ключа — может не запуститься. DeepSeek через эту переменную работает для моделей/выполнения, но auth всё равно стучится к Anthropic.

## Codex CLI (OpenAI) — НЕ подходит для DeepSeek

Codex CLI (v0.137.0) жёстко завязан на OpenAI:
- Использует wss://api.openai.com/v1/responses (websocket)
- Провайдер deepseek в config.toml игнорируется
- Даже с logout+login — всё равно требует OpenAI токен
- **Вывод:** Codex CLI не подходит для сторонних API

## Скрипт voice_assistant_fixed.py (проверено, работает)

```python
import speech_recognition as sr
from interpreter import interpreter

interpreter.llm.model = "deepseek/deepseek-chat"
interpreter.llm.api_key = "sk-49e...01b1"  # полный ключ пользователя
interpreter.llm.api_base = "https://api.deepseek.com"
interpreter.auto_run = True

r = sr.Recognizer()
mic = sr.Microphone(device_index=18)  # рабочий индекс

r.energy_threshold = 4000
r.dynamic_energy_threshold = True
r.pause_threshold = 0.8

print("Голосовой режим запущен!")

with mic as source:
    r.adjust_for_ambient_noise(source, duration=1)

while True:
    try:
        with mic as source:
            audio = r.listen(source, timeout=5, phrase_time_limit=8)
        
        text = r.recognize_google(audio, language="ru-RU").lower()
        print(f"Распознано: {text}")
        
        if text in ["стоп", "выход"]:
            break
        
        for chunk in interpreter.chat(text):
            if chunk.get('type') == 'message':
                print(chunk['content'])

    except sr.WaitTimeoutError:
        pass
    except sr.UnknownValueError:
        print(".", end="", flush=True)
```

## Известные проблемы

- **WaitTimeoutError:** микрофон не слышит. Решение: указать правильный device_index, повысить energy_threshold=4000, adjust_for_ambient_noise(duration=1). Если не помогает — использовать клавиатурный триггер (Enter → слушает) или перебирать device_index.
- **Порт 5000 заблокирован:** на сервере 91.132.57.16 порты выше 1024 заблокированы провайдером. Альтернатива: передача через Telegram API.
- **Open Interpreter отвечает сам:** когда вызываешь interpreter.chat(), OI использует свой LLM (DeepSeek) и отвечает напрямую пользователю. Я на сервере этого не вижу.
