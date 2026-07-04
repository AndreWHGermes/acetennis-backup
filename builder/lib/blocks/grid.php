<?php
/**
 * Render: grid block
 */
function render_grid_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $grid_cols = (int)($settings['columns'] ?? 3);
    $gap = $settings['gap'] ?? '24';
    $items = $settings['items'] ?? [];
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="grid" class="ed-block" draggable="true"' : '';
    
    $out = "<div{$attrs} style=\"display:grid;grid-template-columns:repeat({$grid_cols},1fr);gap:{$gap}px\">";
    foreach ($items as $item) {
        $bg = $item['bg'] ?? '#f8f9fa';
        $content = $item['content'] ?? '';
        $out .= "<div style=\"background:{$bg};border-radius:8px;padding:20px;text-align:center\">{$content}</div>";
    }
    return $out . "</div>";
}
