<?php
/**
 * Render: spacer block
 */
function render_spacer_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $h = $settings['height'] ?? '40';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="spacer" class="ed-block" draggable="true"' : '';
    
    return "<div{$attrs} style=\"height:{$h}px\"></div>";
}
