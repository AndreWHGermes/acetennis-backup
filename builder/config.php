<?php
/**
 * AI Page Builder — Configuration
 * Только константы. Функции — в lib/helpers.php, рендер — в lib/render.php
 */
define('DEV_MODE', true);          // true = no auth, false = password required
define('DATA_DIR', __DIR__ . '/data/pages');
define('SITE_TITLE', 'AI Page Builder');
define('SITE_DESC', 'Built with PHP + vanilla JS');
define('ADMIN_PASSWORD_HASH', password_hash('admin123', PASSWORD_DEFAULT));

// Block definitions (type => config)
define('BLOCKS', json_encode([
    'heading' => [
        'label' => 'Heading',
        'icon' => 'H',
        'fields' => ['content', 'level', 'align', 'color', 'size']
    ],
    'text' => [
        'label' => 'Text',
        'icon' => 'T',
        'fields' => ['content', 'align']
    ],
    'image' => [
        'label' => 'Image',
        'icon' => '🖼',
        'fields' => ['src', 'alt', 'width', 'caption']
    ],
    'button' => [
        'label' => 'Button',
        'icon' => '🔘',
        'fields' => ['text', 'url', 'style', 'align']
    ],
    'section' => [
        'label' => 'Section',
        'icon' => '▣',
        'fields' => ['bgColor', 'bgImage', 'paddingTop', 'paddingBottom']
    ],
    'divider' => [
        'label' => 'Divider',
        'icon' => '—',
        'fields' => ['style', 'color', 'width']
    ],
    'spacer' => [
        'label' => 'Spacer',
        'icon' => '⬚',
        'fields' => ['height']
    ],
    'cards' => [
        'label' => 'Cards',
        'icon' => '⊞',
        'fields' => ['columns', 'items']
    ],
    'accordion' => [
        'label' => 'Accordion',
        'icon' => '≡',
        'fields' => ['items']
    ],
    'grid' => [
        'label' => 'Grid',
        'icon' => '⊞',
        'fields' => ['columns', 'gap', 'items']
    ]
]));
