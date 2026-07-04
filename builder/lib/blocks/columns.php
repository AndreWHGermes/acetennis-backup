<?php
/**
 * Render: columns block (flex columns container with children)
 */
function render_columns_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    $children = $block['children'] ?? [];
    
    $count = (int)($settings['count'] ?? count($children) ?: 2);
    $gap = $settings['gap'] ?? '16';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="columns" class="ed-block" draggable="true"' : '';
    
    $html = "<div{$attrs} style=\"display:grid;grid-template-columns:repeat({$count},1fr);gap:{$gap}px\">";
    foreach ($children as $child) {
        $html .= "<div style=\"min-height:30px\">" . render_block($child, $editor) . "</div>";
    }
    return $html . "</div>";
}
