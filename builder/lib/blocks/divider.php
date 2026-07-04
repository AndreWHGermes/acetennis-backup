<?php
/**
 * Render: divider block
 */
function render_divider_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $div_style = $settings['style'] ?? 'solid';
    $color = $settings['color'] ?? '#ccc';
    $width = $settings['width'] ?? '100';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="divider" class="ed-block" draggable="true"' : '';
    
    return "<hr{$attrs} style=\"border:none;border-top:1px {$div_style} {$color};width:{$width}%;margin:20px auto\">";
}
