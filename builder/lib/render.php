<?php
/**
 * AI Page Builder — Render Engine
 * Подключает все блоки и предоставляет render_block() и render_blocks()
 */

// Загружаем все файлы блоков
$blocks_dir = __DIR__ . '/blocks';
foreach (glob($blocks_dir . '/*.php') as $file) {
    require_once $file;
}

function render_block(array $block, bool $editor = false): string {
    $type = $block['type'] ?? 'text';
    
    switch ($type) {
        case 'heading':   return render_heading_block($block, $editor);
        case 'text':      return render_text_block($block, $editor);
        case 'image':     return render_image_block($block, $editor);
        case 'button':    return render_button_block($block, $editor);
        case 'divider':   return render_divider_block($block, $editor);
        case 'spacer':    return render_spacer_block($block, $editor);
        case 'cards':     return render_cards_block($block, $editor);
        case 'grid':      return render_grid_block($block, $editor);
        case 'accordion': return render_accordion_block($block, $editor);
        case 'card':     return render_card_block($block, $editor);
        case 'columns':  return render_columns_block($block, $editor);
        default:
            $id = $block['id'] ?? 'b_' . uniqid();
            $attrs = $editor ? " data-block-id=\"{$id}\" data-type=\"{$type}\" class=\"ed-block\" draggable=\"true\"" : '';
            return "<div{$attrs}>Unknown block: {$type}</div>";
    }
}

function render_blocks(array $blocks, bool $editor = false): string {
    $html = '';
    foreach ($blocks as $block) {
        if ($block['type'] === 'section') {
            $settings = $block['settings'] ?? [];
            $style = '';
            if (!empty($settings['bgColor'])) $style .= "background-color:{$settings['bgColor']};";
            if (!empty($settings['bgImage'])) $style .= "background-image:url({$settings['bgImage']});background-size:cover;";
            $pt = $settings['paddingTop'] ?? '40';
            $pb = $settings['paddingBottom'] ?? '40';
            $style .= "padding-top:{$pt}px;padding-bottom:{$pb}px;";
            $cols = $block['columns'] ?? [];
            $id = $block['id'] ?? 's_' . uniqid();
            
            $grid_cols = count($cols) ? implode(' ', array_map(fn($c) => "{$c['width']}fr", $cols)) : '1fr';
            
            $html .= "<section" . ($editor ? " data-section-id=\"{$id}\" class=\"ed-section\"" : "") . " style=\"{$style}\"><div class=\"container\"><div class=\"section-grid\" style=\"display:grid;grid-template-columns:{$grid_cols};gap:24px\">";
            foreach ($cols as $col) {
                $col_blocks = $col['blocks'] ?? [];
                $cid = $col['id'] ?? 'c_' . uniqid();
                $html .= "<div" . ($editor ? " data-col-id=\"{$cid}\" class=\"ed-column\"" : "") . ">";
                foreach ($col_blocks as $b) {
                    $html .= render_block($b, $editor);
                }
                $html .= "</div>";
            }
            $html .= "</div></div></section>";
        } else {
            $html .= render_block($block, $editor);
        }
    }
    return $html;
}
