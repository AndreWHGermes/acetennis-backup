<?php
/**
 * Build — собирает index.html из разделов
 * GET /api/build.php — возвращает HTML
 * POST /api/build.php?save=1 — собирает и сохраняет в ../output/index.html
 */

header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');

$dataFile = '/var/www/html/data/sections.json';
$templateFile = __DIR__ . '/../data/template.json';
$outputFile = __DIR__ . '/../output/index.html';

function loadSections() {
    global $dataFile;
    if (!file_exists($dataFile)) return [];
    return json_decode(file_get_contents($dataFile), true) ?: [];
}

function loadTemplate() {
    global $templateFile;
    // Базовая структура на основе оригинального сайта
    $default = [
        'headOpen' => '<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=no,viewport-fit=cover"><title>Школа тенниса «Эйс»</title>',
        'headClose' => '</head><body>',
        'headerOpen' => '',
        'headerClose' => '',
        'menuTitle' => 'Меню',
        'footerHtml' => '',
        'scriptsHtml' => '<script src="https://unpkg.com/lucide@latest"></script><script>lucide.createIcons();</script>',
        'bodyClose' => '</body></html>',
        'customCss' => ''
    ];
    if (!file_exists($templateFile)) return $default;
    $tpl = json_decode(file_get_contents($templateFile), true);
    return array_merge($default, $tpl ?: []);
}

function buildSiteHtml($sections, $template) {
    // Навигация
    $menuItems = '';
    $fullscreenBlocks = '';

    foreach ($sections as $s) {
        $id = htmlspecialchars($s['id']);
        $title = htmlspecialchars($s['title']);
        $menuLabel = htmlspecialchars($s['menuLabel'] ?: $s['title']);
        $menuDesc = htmlspecialchars($s['menuDesc'] ?: '');
        $icon = htmlspecialchars($s['icon'] ?: 'file-text');

        // Элемент меню
        $menuItems .= '
            <li onclick="openFullscreen(\'' . $id . '\')">
                <span class="menu-icon-wrap"><i data-lucide="' . $icon . '"></i></span>
                <span class="menu-label">' . $menuLabel . ($menuDesc ? '<small>' . $menuDesc . '</small>' : '') . '</span>
            </li>';

        // Полноэкранный блок
        $html = $s['html'] ?? '';
        $css = $s['css'] ?? '';
        $styleTag = $css ? '<style>' . $css . '</style>' : '';

        $fullscreenBlocks .= '
        <div class="fullscreen-overlay" id="' . $id . '">
            <div class="fullscreen-bar">
                <span class="fullscreen-bar-left" onclick="closeFullscreen(\'' . $id . '\')"><i data-lucide="chevron-left"></i></span>
                <span class="fullscreen-bar-title">' . $title . '</span>
                <span class="fullscreen-bar-right" onclick="closeFullscreen(\'' . $id . '\')"><i data-lucide="x"></i></span>
            </div>
            <div class="fullscreen-content">
                ' . $styleTag . '
                ' . $html . '
            </div>
        </div>';
    }

    // Собираем HTML
    $html = $template['headOpen'] . "\n";
    $html .= '<style>' . "\n";
    $html .= file_get_contents(__DIR__ . '/../data/site.css') . "\n";
    $html .= $template['customCss'] . "\n";
    $html .= '</style>' . "\n";
    $html .= $template['headClose'] . "\n";

    // Header
    $html .= $template['headerOpen'];

    // Главный контейнер
    $html .= '
    <div class="container">
        <div class="header">
            <div class="header-top">
                <h1 class="logo">Школа тенниса «Эйс»</h1>
            </div>
        </div>
        <div class="menu">
            <ul class="section-menu">
                ' . $menuItems . '
            </ul>
        </div>
    </div>';

    $html .= $template['headerClose'];

    // Fullscreen блоки
    $html .= $fullscreenBlocks;

    // Footer
    $html .= $template['footerHtml'];

    // Скрипты
    $html .= $template['scriptsHtml'];
    $html .= $template['bodyClose'];

    return $html;
}

// ===== MAIN =====
$sections = loadSections();
$template = loadTemplate();

$html = buildSiteHtml($sections, $template);

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_GET['save'])) {
    file_put_contents($outputFile, $html);
    echo json_encode(['ok' => true, 'message' => 'Saved to output/index.html', 'size' => strlen($html)]);
} else {
    header('Content-Type: text/html; charset=utf-8');
    echo $html;
}
