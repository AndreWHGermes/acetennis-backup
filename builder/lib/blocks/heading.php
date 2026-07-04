<?php
/**
 * Render: heading block
 */
function render_heading_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $content = $block['content'] ?? '';
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $level = $settings['level'] ?? 'h2';
    $align = $settings['align'] ?? 'left';
    $color = $settings['color'] ?? '';
    $size = $settings['size'] ?? '';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="heading" class="ed-block" draggable="true"' : '';
    $s = "text-align:{$align};" . ($color ? "color:{$color};" : '') . ($size ? "font-size:{$size};" : '');
    
    return "<{$level}{$attrs} style=\"{$s}\">" . htmlspecialchars($content) . "</{$level}>";
}
