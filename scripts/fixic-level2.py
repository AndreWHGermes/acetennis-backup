#!/usr/bin/env python3
"""
fixic-level2.py — Fixic Уровень 2: Умное самолечение
=====================================================
Запускается, когда Уровень 1 не справился (>=3 FAIL).
Анализирует логи, находит первопричину, предлагает и применяет лечение.

Запуск: только по триггеру (файл /opt/data/state/fixic_alert.json)
Безопасность: НЕ меняет SOUL.md агентов, НЕ меняет конфиги без логирования
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

STATE_DIR = Path("/opt/data/state")
LOG_DIR = Path("/opt/data/logs")
SCRIPTS_DIR = Path("/opt/data/scripts")
VAULT_DIR = Path("/opt/data/vault")
HOME_DIR = Path(os.environ.get("HERMES_HOME", "/opt/data"))
ALERT_FILE = STATE_DIR / "fixic_alert.json"

def log(msg: str, level: str = "INFO"):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"[{ts}] [{level}] {msg}")

def run(cmd: str, timeout: int = 10) -> tuple[str, int]:
    """Безопасный запуск команды."""
    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        return r.stdout.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "[TIMEOUT]", 124
    except Exception as e:
        return f"[ERROR] {e}", -1

def diagnose():
    """Сбор контекста: что сейчас с системой."""
    ctx = []
    
    # 1. Последние ошибки
    out, _ = run("tail -50 /opt/data/logs/errors.log 2>/dev/null")
    if out:
        ctx.append(f"=== ERRORS (last 50) ===\n{out}")
    
    # 2. Gateway лог (только последние ошибки)
    out, _ = run("grep -iE 'error|broken|fail|timeout' /opt/data/logs/gateway.log 2>/dev/null | tail -20")
    if out:
        ctx.append(f"=== GATEWAY ERRORS (last 20) ===\n{out}")
    
    # 3. Состояние процессов
    out, _ = run("ps aux --sort=-%mem | head -20 2>/dev/null")
    ctx.append(f"=== TOP PROCESSES ===\n{out}")
    
    # 4. Диск/память
    out, _ = run("df -h / && free -h && uptime")
    ctx.append(f"=== RESOURCES ===\n{out}")
    
    # 5. s6 состояние
    out, _ = run("find /run/service -name 'down' 2>/dev/null | head -10")
    if out:
        ctx.append(f"=== DOWNED SERVICES ===\n{out}")
    
    # 6. Последнее состояние fixic
    if STATE_DIR.joinpath("fixic_state.json").exists():
        out, _ = run("cat /opt/data/state/fixic_state.json")
        ctx.append(f"=== FIXIC LAST STATE ===\n{out}")
    
    # 7. Статус RAG
    out, _ = run("curl -sf --max-time 3 http://127.0.0.1:8769/status 2>/dev/null || echo 'RAG DOWN'")
    ctx.append(f"=== RAG STATUS ===\n{out}")
    
    return "\n\n".join(ctx)

def suggest_fixes(context: str) -> list[dict]:
    """
    Анализирует контекст и предлагает лечение.
    Вместо LLM используем эвристики — быстрее, дешевле, безопаснее.
    """
    fixes = []
    
    # Gateway не отвечает
    if "hermes gateway" in context.lower() and "down" in context.lower():
        fixes.append({
            "problem": "Gateway не отвечает",
            "fix": "Перезапуск gateway через s6",
            "command": "s6-svc -u /run/service/main-hermes 2>/dev/null || (cd /opt/data && nohup hermes gateway run --replace --no-supervise > /dev/null 2>&1 &)",
            "verify": "pgrep -f 'hermes gateway' >/dev/null 2>&1"
        })
    
    # Диск > 90%
    for line in context.split('\n'):
        if 'overlay' in line or 'Use%' not in line:
            if '%' in line and '/' in line:
                parts = line.split()
                for p in parts:
                    if p.endswith('%') and p[:-1].isdigit():
                        pct = int(p[:-1])
                        if pct > 90:
                            fixes.append({
                                "problem": f"Диск заполнен на {pct}%",
                                "fix": "Очистка /tmp, старых логов, Docker-мусора",
                                "command": f"find /tmp -type f -atime +1 -delete 2>/dev/null; find {LOG_DIR} -name '*.log.*' -mtime +7 -delete 2>/dev/null; docker system prune -f 2>/dev/null || true",
                                "verify": f"df / | tail -1 | awk '{{print $5}}' | sed 's/%//' | xargs test {pct} -lt"
                            })
    
    # RAG не отвечает
    if "RAG DOWN" in context:
        fixes.append({
            "problem": "RAG сервер не отвечает",
            "fix": "Перезапуск RAG сервера",
            "command": "pkill -f rag_server.py 2>/dev/null; sleep 2; cd /opt/data/rag && PYTHONUNBUFFERED=1 nohup .venv/bin/python rag_server.py > rag_server.log 2>&1 &",
            "verify": "curl -sf --max-time 3 http://127.0.0.1:8769/status >/dev/null 2>&1"
        })
    
    # Память > 90%
    for line in context.split('\n'):
        if 'Mem:' in line:
            parts = line.split()
            if len(parts) > 2:
                total_m = parts[1]
                avail_m = parts[6] if len(parts) > 6 else parts[3]
                # Простая проверка — если total содержит G, конвертируем
                try:
                    if 'G' in total_m:
                        total_val = float(total_m.replace('G', '')) * 1024
                    else:
                        total_val = float(total_m.replace('M', ''))
                    if 'G' in avail_m:
                        avail_val = float(avail_m.replace('G', '')) * 1024
                    else:
                        avail_val = float(avail_m.replace('M', ''))
                    used_pct = (total_val - avail_val) / total_val * 100
                    if used_pct > 90:
                        fixes.append({
                            "problem": f"Память заполнена на {used_pct:.0f}%",
                            "fix": "Очистка кэша + перезапуск тяжёлых процессов",
                            "command": "sync; echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || true",
                            "verify": "free -m | awk '/^Mem:/{print ($3/$2)*100}' | head -1"
                        })
                except (ValueError, IndexError):
                    pass
    
    # DeepSeek/API недоступен
    if "DeepSeek API" in context and ("недоступен" in context.lower() or "down" in context.lower()):
        # Проверяем DNS
        dns_ok, _ = run("host api.deepseek.com 2>/dev/null | grep -q 'has address' && echo OK || echo FAIL")
        if "FAIL" in dns_ok:
            fixes.append({
                "problem": "DNS не резолвит api.deepseek.com",
                "fix": "Попытка сбросить DNS кэш",
                "command": "systemd-resolve --flush-caches 2>/dev/null || resolvectl flush-caches 2>/dev/null || true",
                "verify": "host api.deepseek.com >/dev/null 2>&1"
            })
    
    # SSH проблема
    if "Host key verification failed" in context:
        fixes.append({
            "problem": "SSH ключ хоста не верифицирован",
            "fix": "Добавление хоста в known_hosts",
            "command": "ssh-keyscan -t ed25519 172.17.0.1 2>/dev/null >> $HOME/.ssh/known_hosts 2>/dev/null",
            "verify": "ssh-keygen -F 172.17.0.1 >/dev/null 2>&1"
        })
    
    # vault.py проблемы
    if "vault.py" in context and "not found" in context.lower():
        fixes.append({
            "problem": "vault.py не найден",
            "fix": "Поиск vault.py и обновление ссылок",
            "command": "find /opt/data -name 'vault.py' -type f 2>/dev/null",
            "verify": "test -f /opt/data/vault/vault.py"
        })
    
    return fixes

def apply_fix(fix: dict) -> dict:
    """Применяет одно лечение."""
    log(f"Лечение: {fix['problem']}", "FIX")
    log(f"  Команда: {fix['fix']}", "INFO")
    
    # Выполняем команду
    out, code = run(fix["command"])
    
    # Проверяем успех
    time.sleep(2)
    verify_out, verify_code = run(fix["verify"])
    
    success = verify_code == 0 and "RAG DOWN" not in verify_out
    
    result = {
        "problem": fix["problem"],
        "success": success,
        "command_output": out[:200] if out else "",
        "verify_output": verify_out[:200] if verify_out else ""
    }
    
    if success:
        log(f"  ✅ Успешно", "FIX")
    else:
        log(f"  ❌ Не сработало", "WARN")
    
    return result

def main():
    log("=== FIXIC LEVEL 2 START ===", "INFO")
    
    # Проверяем триггер
    if not ALERT_FILE.exists():
        log("Нет alert-файла. Запуск без триггера (диагностика).", "INFO")
    
    # Собираем контекст
    context = diagnose()
    log("Контекст собран.", "INFO")
    
    # Анализируем
    fixes = suggest_fixes(context)
    
    if not fixes:
        log("Лечение не требуется — система стабильна.", "OK")
        if ALERT_FILE.exists():
            ALERT_FILE.unlink()
        print(json.dumps({"status": "stable", "diagnosis": "system_ok", "fixes": []}))
        return
    
    log(f"Найдено {len(fixes)} проблем для лечения.", "WARN")
    
    # Применяем лечение
    results = []
    all_ok = True
    for fix in fixes:
        result = apply_fix(fix)
        results.append(result)
        if not result["success"]:
            all_ok = False
    
    # Итог
    if all_ok:
        log("Все проблемы исправлены.", "OK")
    else:
        log("Некоторые проблемы не удалось исправить — требуется ручное вмешательство.", "FAIL")
        # Записываем в системные события
        event = {
            "event_type": "FIXIC_L2_INCOMPLETE",
            "entity_type": "system",
            "entity_id": "fixic",
            "payload": {"results": results},
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        }
        STATE_DIR.joinpath("fixic_events.json").write_text(
            json.dumps(event, ensure_ascii=False, indent=2)
        )
    
    # Удаляем alert (чтобы не запускался снова)
    if ALERT_FILE.exists():
        ALERT_FILE.unlink()
    
    # Выводим JSON-отчёт
    report = {
        "status": "fixed" if all_ok else "partial",
        "problems_found": len(fixes),
        "problems_fixed": sum(1 for r in results if r["success"]),
        "results": results
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
