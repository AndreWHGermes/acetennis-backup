#!/usr/bin/env python3
"""Прямая XML-RPC публикация статьи в WordPress — без файлов-посредников.
Использовать когда статья собирается в коде Hermes, а не как файлы article.html + article.meta.json.

⚠️ ВАЖНО: не использовать f-строки для всего HTML разом!
Gutenberg-блоки содержат {"key":"value"} — ломает Python f-strings.
Паттерн: parts = []; parts.append(f'...'); '\n'.join(parts)
"""

import xmlrpc.client
import os
import json

# === НАСТРОЙКИ ===
WP_URL = "https://gptconnect.tw1.ru/xmlrpc.php"
WP_USER = "admin"
WP_PASS = "a6b7q3lk"

server = xmlrpc.client.ServerProxy(WP_URL)


# === 1. ЗАГРУЗКА КАРТИНОК ===
def upload_image(path: str) -> dict:
    """Загружает файл в WordPress. Возвращает {'url': ..., 'id': ...}"""
    with open(path, "rb") as f:
        data = f.read()
    ext = os.path.splitext(path)[1]
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    result = server.wp.uploadFile(1, WP_USER, WP_PASS, {
        "name": os.path.basename(path),
        "type": mime,
        "bits": xmlrpc.client.Binary(data),
        "overwrite": True,
    })
    return {"url": result["url"], "id": str(result["id"])}


# Пример использования:
# img = upload_image("/tmp/cover.jpg")
# html_parts.append(f'<img src="{img["url"]}" alt="...">')


# === 2. СБОРКА HTML (без f-строк для всего!) ===
def table_css(html: str) -> str:
    """Авто-инлайн стили для таблиц (border, фон заголовков)"""
    html = html.replace(
        "<table>",
        '<table style="border-collapse:collapse;width:100%;margin:20px 0;font-size:14px">',
    )
    html = html.replace("<thead>", '<thead style="background:#f0f4f8">')
    html = html.replace(
        "<th>",
        '<th style="border:1px solid #cbd5e1;padding:8px 12px;text-align:left;font-weight:600">',
    )
    html = html.replace(
        "<td>",
        '<td style="border:1px solid #e2e8f0;padding:8px 12px">',
    )
    return html


parts = []
# Добавлять части: parts.append(f'<h2>Заголовок</h2>')
# Вставлять URL картинок: parts.append(f'<img src="{img["img1"]["url"]}" ...>')
# В конце: article_html = '\n'.join(parts)


# === 3. ПУБЛИКАЦИЯ ===
def publish(title: str, content: str, excerpt: str = "", featured_image_id: str = None):
    post_id = server.wp.newPost(1, WP_USER, WP_PASS, {
        "post_title": title,
        "post_content": content,
        "post_status": "publish",
        "post_excerpt": excerpt,
        "comment_status": "open",
    })

    if featured_image_id:
        server.wp.editPost(1, WP_USER, WP_PASS, post_id, {
            "post_thumbnail": featured_image_id,
        })

    print(f"✅ post_id={post_id}")
    return post_id


# === 4. ПРОВЕРКА ===
def verify(post_id: int):
    post = server.wp.getPost(1, WP_USER, WP_PASS, post_id)
    print(f"Title: {post['post_title']}")
    print(f"Link: {post.get('link', 'N/A')}")
    print(f"Images: {post['post_content'].count('<img')}")
    print(f"Tables: {post['post_content'].count('<table')}")
