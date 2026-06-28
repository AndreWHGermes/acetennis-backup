#!/opt/hermes/.venv/bin/python3
"""
Cloud Code — генератор кода через DeepSeek API.
Используется Chief Programmer для написания и редактирования кода.

Использование:
  cloud-code.py "напиши парсер цен на Python"
  cloud-code.py --file /path/to/file.py "добавь обработку ошибок"
  cloud-code.py --explain /path/to/file.py

Параметры:
  --model     Модель DeepSeek (по умолчанию: deepseek-chat)
  --file      Файл для редактирования
  --explain   Объяснить существующий код
  --exec      Запустить код после генерации
"""

import os, sys, json, subprocess, tempfile, argparse
from openai import OpenAI

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEFAULT_MODEL = "deepseek-chat"


def get_client():
    """Создать клиент DeepSeek."""
    key = DEEPSEEK_API_KEY
    if not key:
        # Читаем из .env
        env_path = "/opt/data/.env"
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    if line.startswith("DEEPSEEK_API_KEY="):
                        val = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if len(val) > 10 and val != "***":
                            key = val
                            # не break — продолжаем искать, берём последний настоящий
    if not key:
        print("❌ DEEPSEEK_API_KEY не найден", file=sys.stderr)
        sys.exit(1)
    return OpenAI(api_key=key, base_url=DEEPSEEK_BASE_URL)


def generate(client, prompt, model=DEFAULT_MODEL):
    """Отправить промпт в DeepSeek, получить код."""
    system_prompt = """Ты — опытный программист. Твоя задача — писать код.
Правила:
1. Отвечай ТОЛЬКО кодом (без объяснений, если не попросили)
2. Используй современный Python 3.13
3. Добавляй обработку ошибок
4. Код должен быть готов к запуску
5. Если нужны зависимости — укажи их в requirements.txt"""
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=8192
    )
    return response.choices[0].message.content


def explain_code(client, filepath, model=DEFAULT_MODEL):
    """Объяснить существующий код."""
    with open(filepath) as f:
        code = f.read()
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Ты — опытный программист. Объясни код простыми словами."},
            {"role": "user", "content": f"Объясни этот код:\n\n```python\n{code}\n```"}
        ],
        temperature=0.3,
        max_tokens=4096
    )
    return response.choices[0].message.content


def edit_code(client, filepath, prompt, model=DEFAULT_MODEL):
    """Отредактировать существующий код по промпту."""
    with open(filepath) as f:
        code = f.read()
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Ты — опытный программист. Отредактируй код по запросу. Верни ТОЛЬКО изменённый код целиком, без объяснений."},
            {"role": "user", "content": f"Вот текущий код:\n\n```python\n{code}\n```\n\nЗадача: {prompt}\n\nВерни ТОЛЬКО изменённый файл целиком."}
        ],
        temperature=0.3,
        max_tokens=8192
    )
    new_code = response.choices[0].message.content
    
    # Убираем markdown-обёртку если есть
    if new_code.startswith("```"):
        new_code = new_code.split("\n", 1)[1]
        if new_code.endswith("```"):
            new_code = new_code.rsplit("```", 1)[0]
        new_code = new_code.strip()
    
    # Сохраняем с бэкапом
    backup = filepath + ".bak"
    os.rename(filepath, backup)
    with open(filepath, "w") as f:
        f.write(new_code)
    
    return f"✅ Файл {filepath} обновлён. Бэкап: {backup}"


def run_code(code, language="python"):
    """Запустить сгенерированный код в изоляции."""
    # Извлекаем код из markdown если нужно
    if "```" in code:
        # Берём первый блок кода
        parts = code.split("```")
        for i, p in enumerate(parts):
            if i % 2 == 1:  # нечётные — блоки кода
                # Убираем язык
                lines = p.split("\n")
                if lines[0] in ("python", "py", "bash", "sh", "javascript", "js"):
                    code = "\n".join(lines[1:]) if len(lines) > 1 else ""
                    break
                code = p
                break
    
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, dir="/opt/data/sandboxes") as f:
        f.write(code)
        tmpfile = f.name
    
    print(f"▶️ Запускаю {tmpfile}...")
    result = subprocess.run(
        [sys.executable, tmpfile],
        capture_output=True, text=True, timeout=30,
        cwd="/opt/data/sandboxes"
    )
    os.unlink(tmpfile)
    
    output = ""
    if result.stdout:
        output += f"stdout:\n{result.stdout[:2000]}\n"
    if result.stderr:
        output += f"stderr:\n{result.stderr[:2000]}\n"
    if result.returncode != 0:
        output += f"❌ Код завершился с ошибкой (код: {result.returncode})"
    
    return output


def main():
    parser = argparse.ArgumentParser(description="Cloud Code — генерация кода через DeepSeek")
    parser.add_argument("prompt", nargs="?", help="Промпт для генерации")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Модель DeepSeek")
    parser.add_argument("--file", help="Файл для редактирования")
    parser.add_argument("--explain", help="Объяснить файл", metavar="FILE")
    parser.add_argument("--exec", help="Запустить код после генерации", action="store_true")
    
    args = parser.parse_args()
    client = get_client()
    
    if args.explain:
        result = explain_code(client, args.explain, args.model)
        print(result)
        
    elif args.file and args.prompt:
        result = edit_code(client, args.file, args.prompt, args.model)
        print(result)
        
    elif args.prompt:
        result = generate(client, args.prompt, args.model)
        print(result)
        
        if args.exec:
            run_result = run_code(result)
            print(run_result)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
