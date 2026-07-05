<?php
/**
 * Render: cards grid container
 * Сетка, внутри которой обычные блоки (каждый ребёнок = своя ячейка)
 */
function render_cards_block(array $block, bool $editor = false): string {
    $settings = $block['settings'] ?? [];
    $id = $block['id'] ?? 'b_' . uniqid();
    $children = $block['children'] ?? [];
    
    // Миграция со старого формата items[] → children[]
    if (empty($children) && !empty($settings['items'])) {
        foreach ($settings['items'] as $item) {
            if (!empty($item['title'])) {
                $children[] = [
                    'type' => 'heading',
                    'id' => 'h_' . uniqid(),
                    'content' => $item['title'],
                    'settings' => ['level' => 'h3', 'align' => 'center']
                ];
            }
            if (!empty($item['description'])) {
                $children[] = [
                    'type' => 'text',
                    'id' => 't_' . uniqid(),
                    'content' => '<p>' . htmlspecialchars($item['description']) . '</p>',
                    'settings' => ['align' => 'center']
                ];
            }
        }
    }
    
    $cols = max(1, (int)($settings['columns'] ?? 2));
    $gap = (int)($settings['gap'] ?? 24);
    
    $attrs = $editor
        ? ' data-block-id="' . $id . '" data-type="cards" class="ed-block" draggable="true" data-container-id="' . $id . '"'
        : '';
    
    $out = "<div{$attrs} style=\"display:grid;grid-template-columns:repeat({$cols},1fr);gap:{$gap}px\">";
    
    if ($editor) {
        // Режим редактора — data-атрибуты для Sortable
        foreach ($children as $child) {
            $cid = $child['id'] ?? 'c_' . uniqid();
            $ctype = $child['type'] ?? 'text';
            $out .= '<div data-block-id="' . $cid . '" data-type="' . $ctype . '" class="ed-block" draggable="true" style="min-height:60px">';
            $out .= '<div class="drag-handle"><span></span><span></span><span></span></div>';
            $out .= render_block($child, true);
            $out .= '</div>';
        }
    } else {
        // Публичный режим — просто контент
        foreach ($children as $child) {
            $out .= '<div style="min-height:30px">' . render_block($child, false) . '</div>';
        }
    }
    
    // Пустой контейнер — подсказка
    if (empty($children) && $editor) {
        $out .= '<div style="grid-column:1/-1;padding:40px;text-align:center;color:#999;border:2px dashed #ddd;border-radius:8px">Drop blocks here</div>';
    }
    
    return $out . '</div>';
}
