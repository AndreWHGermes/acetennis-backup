<?php
/**
 * Render: text block
 */
function render_text_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $content = $block['content'] ?? '';
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $align = $settings['align'] ?? 'left';
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="text" class="ed-block" draggable="true"' : '';
    
    return "<div{$attrs} style=\"text-align:{$align}\">{$content}</div>";
}
