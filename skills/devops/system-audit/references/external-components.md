# External API Components for Бизнес-Машина

Reference table of external APIs that the multi-agent system may depend on. Check these during healthcheck mode.

| Component | Purpose | What to check | Typical fix |
|-----------|---------|---------------|-------------|
| DeepSeek API | Primary LLM for all agent reasoning | Is the model responding? (current session proves this) | Already configured in config.yaml |
| Replicate API | Image generation for Designer agent | API key in Vault / config? | Register at replicate.com, get token, save to vault |
| Яндекс.Wordstat API | SEO keyword collection for Copywriter | API key configured? | Access via Яндекс.Директ, add key to vault |
| Telegram Bot Token | HITL notifications, inline keyboards | Present in config.yaml? Can reach api.telegram.org? | Already configured if Telegram works |
| GitHub API | Scout monitoring (repos, tools, releases) | Token available? | Generate token, add to vault |
| Google Custom Search API | Web search for Scout | API key + CX ID configured? | Enable in Google Cloud Console |
| Mission Control | Dashboard for system state visualization | `HERMES_DASHBOARD=true` set? | Add env var, restart |
| SSH access to host | Script execution on Docker host | Key authorized? SSH alias working? | Set up via ssh-from-container skill |
| Yonote MCP | Knowledge base for documents | MCP server running? | Configured in hermes config.yaml MCP section |
| Cron backups | State.db, config, memory backup | Last backup < 24h old? `ls /opt/data/backups/` | Set up via hermes-backup skill |

## Typical status patterns

- **DeepSeek** — usually ✅ (it's the model running this session)
- **Telegram Bot Token** — usually ✅ (if Telegram is connected)
- **Replicate / Wordstat / GitHub API / Google Search** — often ❌ (not yet configured for new deployments)
- **Mission Control** — often ⚠️ or ❌ (needs explicit enabling)
- **SSH access** — ✅ after initial setup
- **Yonote MCP** — ✅ after configuration
- **Cron backups** — ✅ after first backup runs
