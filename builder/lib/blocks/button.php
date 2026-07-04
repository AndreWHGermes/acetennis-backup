<?php
/**
 * Render: button block
 */
function render_button_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $text = $settings['text'] ?? 'Button';
    $url = $settings['url'] ?? '#';
    $style_type = $settings['style'] ?? 'solid';
    $align = $settings['align'] ?? 'center';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="button" class="ed-block" draggable="true"' : '';
    $btn_class = $style_type === 'outline' ? 'btn-outline' : 'btn-solid';
    
    return "<div{$attrs} style=\"text-align:{$align}\"><a href=\"{$url}\" class=\"{$btn_class}\">{$text}</a></div>";
}
