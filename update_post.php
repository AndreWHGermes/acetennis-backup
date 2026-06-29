<?php
$backup = file_get_contents("/tmp/post_159_restore.html");
$content = str_replace(
    '"className":"gbm-scroll swiper","layout":{"type":"flex","flexWrap":"nowrap"}',
    '"className":"gbm-scroll swiper","layout":{"type":"grid","columnCount":4}',
    $backup
);
$content = str_replace(
    '"className":"gbm-scroll-sm swiper","layout":{"type":"flex","flexWrap":"nowrap"}',
    '"className":"gbm-scroll-sm swiper","layout":{"type":"grid","columnCount":4}',
    $content
);
file_put_contents("/tmp/post_159_final.html", $content);
echo "Modified content saved.\n";
if (strpos($content, 'gbm-scroll swiper","layout":{"type":"grid"') !== false) {
    echo "OK gbm-scroll\n";
}
if (strpos($content, 'gbm-scroll-sm swiper","layout":{"type":"grid"') !== false) {
    echo "OK gbm-scroll-sm\n";
}
echo "LENGTH: " . strlen($content) . "\n";
