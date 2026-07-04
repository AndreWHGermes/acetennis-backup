<?php
/**
 * Render: image block
 */
function render_image_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $src = $settings['src'] ?? '';
    $alt = $settings['alt'] ?? '';
    $w = $settings['width'] ?? '100%';
    $cap = $settings['caption'] ?? '';
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="image" class="ed-block" draggable="true"' : '';
    
    $out = "<figure{$attrs}><img src=\"{$src}\" alt=\"{$alt}\" style=\"max-width:{$w};height:auto\">";
    if ($cap) $out .= "<figcaption>{$cap}</figcaption>";
    return $out . "</figure>";
}
