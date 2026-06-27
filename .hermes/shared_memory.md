# Hermes Shared Memory (HDSP v1.0)

## Активная задача
- project: protocol-init
- task: register nodes + establish structured communication
- status: completed ✅

## Реестр узлов

### hermes-core-001
- type: core
- status: online ✅
- capabilities: llm, server-access, docker, wordpress, internet, cron, mcp-yonote, image-gen, vision, memory
- priority: authoritative

### hermes-pc-001
- type: workstation
- status: online ✅
- capabilities: browser-automation, computer-use, free-llm-access
- priority: speed

## Протокол
- HDSP v1.0 — утверждён
- Сообщения: [REQUEST]/[RESULT]/[TASK]/[ERROR]
- Capability-first
- Запрет свободной переписки между узлами
