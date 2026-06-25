# Надёжные источники PNG с реальной прозрачностью

## pngimg.com (⭐ — самый надёжный)
- Все PNG с реальным альфа-каналом (Color type 6 RGBA)
- URL: `https://pngimg.com/uploads/<category>/<image>_PNG<number>.png`
- Пример: `https://pngimg.com/uploads/strawberry/strawberry_PNG2623.png`
- Категории: strawberry, vegetables, fruits, food
- URL-схема: проверена PNG2623–2637 (все RGBA)
- Проверка: есть ли PNG → curl -sI URL | head -1

## pngwing.com (⚠️ — часто без альфа-канала)
- Многие PNG — Color type 2 (RGB) или 3 без tRNS
- Перед скачиванием ОБЯЗАТЕЛЬНО проверять на альфа-канал
- CDN: w7.pngwing.com

## pngegg.com
- Редиректит на CleanPNG
- Изображения через JS, сложно извлечь прямые ссылки

## cleanpng.com
- Хорошие изображения, но JS-рендеринг
- Нужно извлекать URL из DevTools

## pixabay.com
- Блокируется Cloudflare (бот-детекция)
- Есть PNG с прозрачностью, но сложно достать

## freepik.com
- 403 Forbidden для автоматических запросов

## unsplash.com
- Только JPG/фото, нет PNG с прозрачностью
- Использовать как fallback если PNG не нужен
