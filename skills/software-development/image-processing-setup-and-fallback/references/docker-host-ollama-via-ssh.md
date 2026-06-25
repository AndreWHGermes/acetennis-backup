# Docker Host Ollama Setup via SSH (from Hermes Container)

When Hermes runs inside a Docker container and needs vision models running on the host (not inside the Hermes container itself), use SSH to the Docker host to install and manage Ollama.

## Architecture

```
┌─────────────────────┐     SSH (ed25519)     ┌──────────────────────┐
│  Hermes Container   │ ──────────────────────→│  Docker Host         │
│  (Debian, Hermes)   │                        │  (Ubuntu 22.04)      │
│                     │                        │                      │
│  /opt/hermes/.venv  │                        │  Ollama container    │
│  → pexpect          │                        │  port 11434          │
└─────────────────────┘                        └──────────────────────┘
                                                         │
                                                  HTTP localhost:11434
                                                         │
                                                  ┌──────┴──────┐
                                                  │ llava:7b    │
                                                  │ minicpm-v   │
                                                  │ etc.        │
                                                  └─────────────┘
```

## Prerequisites

- SSH key authorized on the Docker host (ed25519 recommended)
- Docker installed on host
- `pexpect` available in the Hermes container's Python environment

## SSH Connection

```python
import pexpect
child = pexpect.spawn('ssh -i /path/to/key -o StrictHostKeyChecking=no root@172.17.0.1', timeout=600)
child.expect('root@.*~#')
# Now send commands
child.sendline('docker ...')
child.expect('root@.*~#', timeout=300)
```

## Step-by-step: Install Ollama with Vision Model

### 1. Pull Ollama image
```python
child.sendline('docker pull ollama/ollama:latest')
child.expect('root@.*~#', timeout=300)
```

### 2. Run Ollama container
```python
child.sendline('docker rm -f ollama 2>/dev/null; docker run -d --restart unless-stopped -p 11434:11434 --name ollama ollama/ollama')
child.expect('root@.*~#', timeout=30)
```

### 3. Pull a vision model
```python
child.sendline('docker exec ollama ollama pull llava:7b')
child.expect('root@.*~#', timeout=600)  # 4.5GB download
```

### 4. Verify
```python
child.sendline('docker exec ollama ollama list')
child.expect('root@.*~#', timeout=10)
```

## Configure Hermes

In `config.yaml`:
```yaml
auxiliary:
  vision:
    provider: openai
    model: llava:7b
    base_url: http://172.17.0.1:11434/v1  # Docker bridge gateway IP
    api_key: ollama
```

Key notes:
- `provider: openai` — Ollama speaks OpenAI-compatible API at `/v1`
- `172.17.0.1` is the default Docker bridge gateway IP (the host from inside a container)
- `api_key: ollama` — Ollama ignores the value but some Hermes code paths require non-empty
- Model name must match `ollama list` output exactly

## Troubleshooting

- **Timeout on pull**: Large models (4.5-7GB) take 5-15 minutes on typical connections. Use `timeout=600` or higher.
- **pexpect Timeout during pull**: The progress bar uses terminal escape sequences (`\r\x1b[1B\x1b[1A\x1b[2K\r`) to animate. These don't match the `root@.*~#` prompt regex, so pexpect raises `TIMEOUT` even though the download is actively extracting. The `buffer` property will show lines like `Extracting  1.9GB/3.245GB\r` — this confirms the download IS working. Solutions:
  - **Wait longer**: `child.expect('root@.*~#', timeout=900)` — the pull eventually finishes and the prompt appears
  - **Background pull**: Start via `child.sendline('nohup docker exec ollama ollama pull llava:7b > /tmp/ollama_pull.log 2>&1 &')` and check with `child.sendline('docker exec ollama ollama list')` periodically
  - **Watch the buffer**: `print(child.before.decode()[-200:])` shows extraction progress; if you see data changing, it's working
- **Connection refused on 11434**: Verify the container is running: `docker ps --filter name=ollama`. Check port mapping: `docker port ollama`.
- **Model not found**: Exact model name required. `ollama list` shows all.
