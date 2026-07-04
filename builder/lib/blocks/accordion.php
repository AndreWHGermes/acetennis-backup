<?php
/**
 * Render: accordion block
 */
function render_accordion_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    
    $items = $settings['items'] ?? [];
    
    $attrs = $editor ? ' data-block-id="' . $id . '" data-type="accordion" class="ed-block" draggable="true"' : '';
    
    $out = "<div{$attrs} class=\"accordion\">";
    foreach ($items as $i => $item) {
        $title = $item['title'] ?? '';
        $content_text = $item['content'] ?? '';
        $out .= "<details" . ($i === 0 ? " open" : "") . "><summary>{$title}</summary><p>{$content_text}</p></details>";
    }
    return $out . "</div>";
}
