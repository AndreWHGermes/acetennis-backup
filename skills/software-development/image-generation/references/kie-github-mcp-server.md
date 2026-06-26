# Kie.ai GitHub MCP Server — анализ

**Репозиторий:** `andrewlwn77/kie-ai-mcp-server` (20 stars)
**Ссылка:** https://github.com/andrewlwn77/kie-ai-mcp-server
**Язык:** TypeScript (Node.js 18+)
**Лицензия:** MIT
**Последний коммит:** 10 месяцев назад (Sep 2025)

## Что делает

MCP (Model Context Protocol) сервер для Kie.ai API. Предоставляет инструменты:
- `generate_nano_banana` — текст → изображение
- `edit_nano_banana` — редактирование изображения (до 5 input images)
- `generate_veo3_video` — текст/изображение → видео
- `get_task_status` — проверка статуса задачи
- `list_tasks` — список последних задач
- `get_veo3_1080p_video` — апгрейд до 1080p

## Ключевые эндпоинты (из `src/kie-ai-client.ts`)

```typescript
// Nano Banana Generation
POST /playground/createTask
Body: { model: "google/nano-banana", input: { prompt: "..." } }

// Nano Banana Status  
GET /playground/recordInfo?taskId={taskId}

// Nano Banana Edit
POST /playground/createTask
Body: { model: "google/nano-banana-edit", input: { prompt: "...", image_urls: [...] } }

// Veo3 Generation
POST /veo/generate
Body: { prompt: "...", model: "veo3"|"veo3_fast", aspectRatio: "16:9"|"9:16" }

// Veo3 Status
GET /veo/record-info?taskId={taskId}

// Veo3 1080p Upgrade
GET /veo/get-1080p-video?taskId={taskId}&index={index}
```

## Маршрутизация статуса

```typescript
if (apiType === 'veo3') {
  // /veo/record-info
} else if (apiType === 'nano-banana' || apiType === 'nano-banana-edit') {
  // /playground/recordInfo
} else {
  // fallback: playground first, then veo
}
```

## Цены (из README)

- Nano Banana: **$0.020 per image (4 credits)**
- Veo3 Quality: higher cost tier
- Veo3 Fast: ~20% of Quality

## База данных

SQLite для отслеживания задач:
```sql
CREATE TABLE tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  task_id TEXT UNIQUE NOT NULL,
  api_type TEXT NOT NULL,  -- 'nano-banana', 'nano-banana-edit', 'veo3'
  status TEXT DEFAULT 'pending',
  result_url TEXT,
  error_message TEXT
);
```

## Коды ошибок (из README)

- **200**: Success
- **400**: Content policy violation / English prompts only
- **401**: Unauthorized (invalid API key)
- **402**: Insufficient credits
- **404**: Resource not found
- **422**: Validation error / record is null
- **429**: Rate limited
- **451**: Image access limits
- **455**: Service maintenance
- **500**: Server error / timeout
- **501**: Generation failed

## Полезные ссылки

- Репозиторий: https://github.com/andrewlwn77/kie-ai-mcp-server
- Issues: https://github.com/andrewlwn77/kie-ai-mcp-server/issues
- Kie.ai API Keys: https://kie.ai/api-key
- Kie.ai Docs: https://docs.kie.ai/
