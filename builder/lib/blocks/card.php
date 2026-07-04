<?php
/**
 * Render: card block (single card wrapper with children)
 */
function render_card_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    $children = $block['children'] ?? [];
    
    $bg = $settings['bgColor'] ?? 'transparent';
    $padding = $settings['padding'] ?? '20';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="card" class="ed-block" draggable="true"' : '';
    
    $html = "<div{$attrs} style=\"background:{$bg};padding:{$padding}px;border-radius:12px\">";
    foreach ($children as $child) {
        $html .= render_block($child, $editor);
    }
    return $html . "</div>";
}
