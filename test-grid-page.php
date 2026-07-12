<?php
require "/var/www/html/wp-load.php";

$page_content = <<<HTML
<!-- wp:group {"align":"full","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}},"backgroundColor":"brand-darker"} -->
<div class="wp-block-group alignfull has-brand-darker-background-color has-background" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading {"textAlign":"center"} -->
<h2 class="wp-block-heading has-text-align-center">Тестовый грид — карточки с разным контентом</h2>
<!-- /wp:heading -->

<!-- wp:paragraph {"align":"center"} -->
<p class="has-text-align-center">Проверяем валидность Gutenberg-блоков: текст, изображения, списки, кнопки</p>
<!-- /wp:paragraph -->

<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:image {"sizeSlug":"medium","linkDestination":"none"} -->
<figure class="wp-block-image size-medium"><img src="http://91.132.57.16:8095/wp-content/uploads/2025/01/placeholder.png" alt="картинка 1"/></figure>
<!-- /wp:image -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Карточка с изображением</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Это текст внутри карточки с картинкой сверху.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Подробнее</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Список преимуществ</h3>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list">
<li>Первый пункт списка</li>
<li>Второй пункт списка с длинным текстом</li>
<li>Третий пункт</li>
</ul>
<!-- /wp:list -->
<!-- wp:paragraph -->
<p>Текст после списка.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Только текст</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Карточка с параграфами. <strong>Жирный</strong>, <em>курсив</em>, <a href="#">ссылка</a>.</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph -->
<p>Второй абзац внутри карточки.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:image {"sizeSlug":"medium","linkDestination":"none"} -->
<figure class="wp-block-image size-medium"><img src="http://91.132.57.16:8095/wp-content/uploads/2025/01/placeholder.png" alt="картинка 2"/></figure>
<!-- /wp:image -->
<!-- wp:paragraph -->
<p>Картинка + текст, без заголовка.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Цитата</h3>
<!-- /wp:heading -->
<!-- wp:quote -->
<blockquote class="wp-block-quote"><p>Тестовая цитата внутри карточки грида.</p><cite>— Автор</cite></blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->

<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:paragraph -->
<p>Кол 1</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:column -->
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:paragraph -->
<p>Кол 2</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->
<!-- wp:paragraph -->
<p>Columns внутри карточки.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
HTML;

$post_data = array(
    "post_title"    => "ТЕСТ — Грид с карточками (проверка валидности блоков)",
    "post_content"  => $page_content,
    "post_status"   => "publish",
    "post_type"     => "page",
    "post_author"   => 1
);

$post_id = wp_insert_post(wp_slash($post_data));

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
} else {
    echo "OK: Post ID = " . $post_id . "\n";
    echo "URL: http://91.132.57.16:8095/?page_id=" . $post_id . "\n";
    echo "Edit: http://91.132.57.16:8095/wp-admin/post.php?post=" . $post_id . "&action=edit\n";
}
