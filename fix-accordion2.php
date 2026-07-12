<?php
require "/var/www/html/wp-load.php";

$content = get_post(60)->post_content;

// Build correct accordion items HTML
$accordion_items = [
    ["Нужна ли своя ракетка?", "Нет. Для первого занятия необходимый инвентарь можно получить в школе."],
    ["Можно ли заниматься без подготовки?", "Да. Большой теннис для начинающих детей подходит детям без опыта."],
    ["Что взять на первое занятие?", "Спортивную форму, удобную обувь и воду."],
    ["Сколько детей в группе?", "Количество зависит от возраста и уровня подготовки. Мы формируем группы так, чтобы тренер мог уделять внимание каждому."],
    ["Как быстро научится играть?", "Скорость индивидуальна. Первые результаты видны через несколько недель регулярных тренировок."],
    ["Нужно ли покупать форму сразу?", "Нет. На первых занятиях достаточно удобной спортивной одежды. Тренер поможет подобрать инвентарь."],
    ["Можно ли начать в середине сезона?", "Да. Ребёнок может присоединиться в течение года."],
    ["Что если ребёнок никогда не занимался спортом?", "Это не проблема. Наши программы подходят для детей без опыта."],
    ["Сколько раз в неделю заниматься?", "Для начинающих рекомендуется 2–3 тренировки в неделю."],
    ["Участвуют ли дети в соревнованиях?", "Да. По мере подготовки дети участвуют во внутренних турнирах."],
    ["Групповые или индивидуальные?", "Оба формата решают разные задачи. Групповые — игровые навыки, индивидуальные — работа над техникой."],
];

$items_html = '';
$idx = 0;
foreach ($accordion_items as [$question, $answer]) {
    $idx++;
    $items_html .= <<<ITEM
<!-- wp:accordion-item -->
<div class="wp-block-accordion-item">
<!-- wp:accordion-heading {"title":"{$question}","level":3} -->
<div class="wp-block-accordion-heading"><button aria-expanded="false" class="wp-block-accordion-heading__toggle" id="accordion-{$idx}"><span class="wp-block-accordion-heading__toggle-title">{$question}</span></button></div>
<!-- /wp:accordion-heading -->
<!-- wp:accordion-panel -->
<div class="wp-block-accordion-panel">
<!-- wp:paragraph -->
<p>{$answer}</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:accordion-panel -->
</div>
<!-- /wp:accordion-item -->

ITEM;
}

// Replace empty accordion with proper items
$pattern = '/<!-- wp:accordion \{"autoclose":true\} -->\s*<div class="wp-block-accordion">\s*<\/div>\s*<!-- \/wp:accordion -->/s';
$replacement = '<!-- wp:accordion {"autoclose":true} -->' . "\n" . '<div class="wp-block-accordion">' . "\n" . $items_html . '</div>' . "\n" . '<!-- /wp:accordion -->';

$new_content = preg_replace($pattern, $replacement, $content, 1);

if ($new_content === $content) {
    echo "ERROR: Pattern not found\n";
    // Debug: show what's around the accordion area
    if (preg_match('/Часто задаваемые вопросы.*?<!-- \\/wp:cover -->/s', $content, $m)) {
        echo "Found FAQ section:\n" . substr($m[0], 0, 1000) . "\n";
    }
    exit(1);
}

$result = wp_update_post(wp_slash(array(
    'ID' => 60,
    'post_content' => $new_content
)));

if (is_wp_error($result)) {
    echo "ERROR: " . $result->get_error_message() . "\n";
} else {
    echo "OK: Post 60 updated with " . count($accordion_items) . " accordion items\n";
    echo "Content length: " . strlen($new_content) . "\n";
}
