<?php
// ============================================================
// Стартовая страница Теннисной школы «Эйс»
// site.ru/start/ — пользовательская часть
// ============================================================
// Просто загружаем сгенерированный сайт
$siteFile = __DIR__ . '/output/index.html';

if (file_exists($siteFile)) {
    readfile($siteFile);
} else {
    echo '<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">';
    echo '<title>Школа тенниса «Эйс»</title>';
    echo '<style>body{font-family:sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;background:#F7F9FC;color:#1A202C}</style>';
    echo '</head><body><div style="text-align:center;padding:40px"><h1>Школа тенниса «Эйс»</h1>';
    echo '<p style="color:#64748B">Сайт временно недоступен. Попробуйте обновить страницу позже.</p>';
    echo '</div></body></html>';
}
