# PC Agent Coordination

## Overview

The user deployed a local AI agent on a **personal Windows PC** to complement the server-based Hermes agent. The PC agent has access to GUI applications, local files, USB devices, and the real desktop environment — capabilities the server agent lacks.

**Relationship:** Hermes (server) = orchestrator/backend. PC agent = hands-on executor with GUI access.

## What the PC Agent Can Do (that the server can't)

| Capability | Server Agent | PC Agent |
|------------|-------------|----------|
| Photoshop / Figma | ❌ | ✅ Open, edit, save |
| Excel / Word / PDF | ❌ (text only) | ✅ Full editing |
| Real browser (Chrome) | ❌ (Browserbase) | ✅ Native Chrome |
| USB keys / 2FA tokens | ❌ | ✅ Plug and use |
| Local file downloads | ❌ | ✅ Download anywhere |
| Bank / gov websites | ❌ (IP blocked) | ✅ From user's home IP |
| Social media posting | ❌ (API limits) | ✅ Full browser access |
| Run .exe / .msi | ❌ | ✅ Install any software |
| Screen recording | ❌ | ✅ View real screen |

## Onboarding Checklist (for the PC agent)

When the user deploys a new PC agent, send this checklist:

```
1. 🧹 Clean up Windows
   - Check for viruses (Defender / Kaspersky / whatever is installed)
   - Clean temp files, clear browser cache
   - Uninstall old/unused programs
   - Organise desktop and folders

2. 🛠️ Inventory installed software
   - Make a list: browsers, Office, Adobe, dev tools
   - Note what version of each
   - Check which ones are registered/licensed

3. 🧠 Learn key tools
   - Browser (Chrome/Edge) — open URLs, download files, log in to sites
   - Explorer — create folders, move/copy files, extract archives
   - Notepad++ (or any text editor) — view/edit text files
   - Screenshot tool — Win+Shift+S for quick captures
   - If available: Photoshop, Figma, Excel, Git

4. 📡 Connect to the team
   - Telegram bot active (@GermrsPC_bot or similar)
   - Can receive tasks and send back screenshots/files
```

## Communication Channel

**Default:** Telegram (the PC agent has its own bot or is in the same group).

**Preferred pattern:** Add the PC agent's bot to the **same Telegram group** where Hermes operates. This way Hermes can message the PC agent directly without needing the user's Telegram API ID/Hash.

**Fallback:** If no group access, the user manually forwards tasks or sends a prepared message from Hermes.

### Limitation: Sending from User's Personal Account
Hermes cannot send messages **from the user's personal Telegram account** without:
- The user's **API ID** and **API Hash** from my.telegram.org
- A configured Telethon client
- A valid session file

If the user asks Hermes to message a bot that is not in Hermes' contact list, Hermes will:
1. Try `send_message` — fails if the bot is unknown
2. Suggest adding the bot to the existing group
3. Fall back: prepare the message text for the user to copy-paste

## Task Assignment Pattern

When delegating work to the PC agent from the server:

```
Hermes (server) → user → PC agent (forwarded)
                   or
Hermes (server) → Telegram group → PC agent reads
```

**Preferred:** Direct Telegram message to the PC agent's bot account. If not available in Hermes' contact list, the user forwards the message.

## Use Cases (priority order)

1. **Design work** — open Figma/Photoshop, create/edit visuals, save to shared folder
2. **Office documents** — Excel reports, Word docs, PDF creation
3. **Browser-based tasks** — social media posting, bank operations, web scraping
4. **QA testing** — open the dashboard on a real screen, report visual issues
5. **File downloads** — download assets, install software, archive files
6. **GitHub operations** — clone repos, review code locally, run tests

## Pitfalls

- **PC agent may be offline** — the PC must be powered on and connected
- **No persistent context** — the PC agent starts fresh each session unless it has its own memory system
- **Task handoff is manual** — the user may need to forward messages
- **Security** — PC agent has access to the user's personal computer and browser sessions. Trust is assumed but should be explicit.
- **No shared filesystem** — files must be transferred manually (Telegram, GitHub, shared drive) between server and PC agent
