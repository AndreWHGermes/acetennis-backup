<?php
require "/var/www/html/wp-load.php";

$page_content = <<<HTML
<!-- wp:cover {"overlayColor":"brand-darker","isUserOverlayColor":true,"layout":{"type":"constrained"}} -->
<div class="wp-block-cover"><span aria-hidden="true" class="wp-block-cover__background has-brand-darker-background-color has-background-dim-100 has-background-dim"></span><div class="wp-block-cover__inner-container">
<!-- wp:group {"align":"wide","style":{"spacing":{"padding":{"top":"40px","bottom":"40px"}}}} -->
<div class="wp-block-group alignwide" style="padding-top:40px;padding-bottom:40px">
<!-- wp:heading {"textAlign":"center"} -->
<h2 class="wp-block-heading has-text-align-center">Тестовый грид с карточками</h2>
<!-- /wp:heading -->
<!-- wp:paragraph {"align":"center"} -->
<p class="has-text-align-center">Внутри cover → group → grid → card</p>
<!-- /wp:paragraph -->
<!-- wp:group {"layout":{"type":"grid","columnCount":3}} -->
<div class="wp-block-group">
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:image {"sizeSlug":"medium","linkDestination":"none"} -->
<figure class="wp-block-image size-medium"><img src="http://91.132.57.16:8095/wp-content/uploads/2025/01/placeholder.png" alt="img"/></figure>
<!-- /wp:image -->
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Изображение + кнопка</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Картинка, заголовок, текст и кнопка внутри карточки.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons -->
<div class="wp-block-buttons">
<!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#">Кнопка</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Список</h3>
<!-- /wp:heading -->
<!-- wp:list -->
<ul class="wp-block-list"><li>Пункт один</li><li>Пункт два</li><li>Пункт три</li></ul>
<!-- /wp:list -->
<!-- wp:paragraph -->
<p>Текст после списка.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->
<!-- wp:group {"className":"card","style":{"spacing":{"padding":{"top":"20px","right":"20px","bottom":"20px","left":"20px"}}},"backgroundColor":"base"} -->
<div class="wp-block-group card has-base-background-color has-background" style="padding-top:20px;padding-right:20px;padding-bottom:20px;padding-left:20px">
<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading">Текст + цитата</h3>
<!-- /wp:heading -->
<!-- wp:paragraph -->
<p>Обычный <strong>жирный</strong> и <em>курсив</em> текст.</p>
<!-- /wp:paragraph -->
<!-- wp:quote -->
<blockquote class="wp-block-quote"><p>Цитата внутри карточки.</p><cite>Автор</cite></blockquote>
<!-- /wp:quote -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
</div></div>
<!-- /wp:cover -->
HTML;

$post_id = wp_insert_post(wp_slash(array(
    "ID"            => 68,
    "post_title"    => "ТЕСТ — Cover → Grid → Карточки (проверка валидности)",
    "post_content"  => $page_content,
    "post_status"   => "publish",
    "post_type"     => "page",
    "post_author"   => 1
)));

if (is_wp_error($post_id)) {
    echo "ERROR: " . $post_id->get_error_message() . "\n";
} else {
    echo "OK: Post ID = " . $post_id . "\n";
}
