<?php
/**
 * Render: cards block
 */
function render_cards_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $cols = (int)($settings['columns'] ?? 3);
    $items = $settings['items'] ?? [];
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="cards" class="ed-block" draggable="true"' : '';
    
    $out = "<div{$attrs} class=\"cards-grid\" style=\"display:grid;grid-template-columns:repeat({$cols},1fr);gap:24px\">";
    foreach ($items as $item) {
        $img = $item['image'] ?? '';
        $title = $item['title'] ?? '';
        $desc = $item['description'] ?? '';
        $btn = $item['button'] ?? '';
        $btn_url = $item['button_url'] ?? '#';
        $out .= "<div class=\"card\">";
        if ($img) $out .= "<img src=\"{$img}\" alt=\"{$title}\">";
        if ($title) $out .= "<h3>{$title}</h3>";
        if ($desc) $out .= "<p>{$desc}</p>";
        if ($btn) $out .= "<a href=\"{$btn_url}\" class=\"btn-solid\">{$btn}</a>";
        $out .= "</div>";
    }
    return $out . "</div>";
}
