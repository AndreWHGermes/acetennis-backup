<?php
// Read current CSS
$path = '/var/www/html/wp-content/plugins/gblocks-block-modes/assets/frontend.css';
$css = file_get_contents($path);

// Add at the end - equal height on mobile for scroll blocks
$add = "\n
/* Равная высота скролл-блоков на мобильном */
@media (max-width: 781px) {
    .gbm-scroll > *,
    .gbm-scroll-sm > * {
        display: flex;
        flex-direction: column;
        justify-content: stretch;
    }
    .gbm-scroll .wp-block-cover,
    .gbm-scroll-sm .wp-block-cover {
        min-height: 100% !important;
    }
}
";
$css .= $add;
file_put_contents($path, $css);
echo "OK " . strlen($css) . " bytes\n";
