<?php
$file = '/var/www/html/wp-content/themes/gblocks/inc/customizer.php';
$content = file_get_contents($file);
if (!$content) {
    die("Failed to read $file\n");
}
// Insert return after the first block (selective_refresh)
$search = '$font_choices_raw = gblocks_get_font_choices();';
$insert = "\t// DISABLED: custom sections (Theme colors, Design tokens, Button colors, Main menu colors, Typography) — moved to CSS files\n\treturn;\n\n\t";
$content = str_replace($search, $insert . $search, $content);
if (file_put_contents($file, $content)) {
    echo "OK: patched $file\n";
} else {
    die("Failed to write $file\n");
}
