# User Preferences (Андрей)

> Critical preferences learned from sessions. Violating these causes frustration.

## Communication Style

- **No fabricated names.** Never invent nicknames for tools/agents. Cloud Code is "Cloud Code" or "субагент", never "Ваня" or any other human name. Fabricated names confuse the user.
- **No rambling.** Say what you did in 1-2 sentences. If the user asks a direct question, answer it first, then explain if needed.
- **Admit when wrong.** If you're confused or don't know something, say "не знаю" or "запутался" rather than inventing an answer. The user will correct you — that's fine.

## APK Delivery

- **User wants a direct APK download**, not a ZIP that needs renaming. ZIP-then-rename is tolerated only as a WordPress constraint.
- **Preferred delivery order:** (1) Telegram MEDIA attachment (best, ≤50 MB), (2) direct URL on own server, (3) WordPress uploads as fallback
- WordPress blocks `.apk` uploads. Workaround: upload as `.zip` and tell user to rename. But warn them: "WP не пускает .apk, поэтому в .zip — переименуй на телефоне"
- GitHub Releases are not usable for this user — GitHub is blocked/unreliable from their location

## Landing Pages

- **Minimum viable content only.** Icon + h1 + subtitle + download button + version line.
- NO: features section, how-to guide, FAQ, instructions, CSS blocks visible as text.
- If CSS appears as visible page text → WP ate the style block. Fix by putting styles in `<head>` of standalone HTML, not as page body.
- **When user says "убери код"** — they mean CSS/blocks that rendered as visible page content, not actual code. Check with browser_vision.

## APK Download Issues

- **"Скачивается HTML"** means the download link points to a non-existent file or a URL that WP intercepts. Fix the link before doing anything else. Check with `curl -s -o /tmp/test -w '%{http_code} %{size_download}' <URL>`.
- **WordPress downloads a page instead of the file** when the URL triggers WP's 404 handler. The solution is NOT to add MIME types or .htaccess — it's to serve the file from outside WordPress scope.

## Problem-Solving Approach

- **Outline the plan before acting.** When the user asks a multi-step question or the problem has several sub-problems, write 2-3 bullet points of what you intend to do and get confirmation. Reduces frustration from wrong-direction work.
- **When user says "стоп" — STOP.** Immediately halt all tool calls. Wait for instructions. Do not try to "finish the current step" — the user might see you going the wrong direction.
- **If Caddy/nginx blocks PHP, don't fight it.** Internal PHP server (`php -S`) + Python proxy is the working pattern. Don't try .htaccess, MIME types, or file-based workarounds more than once.

## General Principles

- If you hit 3+ attempts on the same problem, STOP and change approach. Don't try Fix #4.
- When the user gets frustrated, acknowledge the confusion directly ("я запутался", "извини") then explain what you're doing step by step.
- Before starting complex multi-step work, outline the plan in 2-3 bullet points and get confirmation.
