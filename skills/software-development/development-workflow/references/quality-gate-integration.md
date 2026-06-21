# Quality Gate Integration (19.06.2026)

## What was built

### 1. UX/UI Review Gate (Дизайнер)
New skill: `quality/ux-ui-review`
- Visual review (browser_vision + screenshots at 375px/1280px)
- Clickability check (annotate=true, all buttons/links work)
- Responsiveness (no horizontal scroll, menu collapses on mobile)
- Design quality (impeccable critique + taste-skill + better-design WCAG)
- Text/typography check (fonts, spacing, alignment)
- Verdict: 🟢 PASS / 🟡 MINOR / 🔴 REDO

### 2. Code Quality Gate (Главный Программист)
New skill: `quality/code-quality-review`
- Python lint: `ruff check .`
- Security: `bandit -r . -ll`
- Types: `mypy . --ignore-missing-imports`
- JS lint: `eslint . --ext .js,.jsx`
- Shell: `shellcheck *.sh`
- Docker: `hadolint Dockerfile`
- Tests: `pytest -q --tb=short`
- Unified runner: `bash /opt/data/scripts/quality-gate.sh [dir]`

### 3. Available tools
| Tool | Path | Purpose |
|------|------|---------|
| ruff | .venv-drive | Python lint |
| bandit | .venv-drive | Python security |
| mypy | .venv-drive | Python types |
| eslint | /usr/bin/eslint | JS lint |
| shellcheck | /tmp/shellcheck-v0.10.0/shellcheck | Shell analysis |
| hadolint | /tmp/hadolint | Dockerfile lint |
| pre-commit | .venv-drive | Git hooks |

### 4. Pipeline (pre-deploy)
```
Code → quality-gate.sh → ruff + bandit + mypy + eslint + shellcheck + hadolint + pytest
     → fail? → rewrite
     → pass → Главный Программист code-review (code-quality-review skill)
     → pass → Дизайнер UX/UI review (ux-ui-review skill)
     → pass → Гермес deploy (ssh + Docker + Caddy)
```

### 5. Auto-save to dashboard
After any infrastructure change:
```bash
cd /opt/data && python3 scripts/collect-metrics.py
```
This deploys to `/var/www/dashboard/` on the host.
