<?php
$file = '/var/www/html/wp-content/themes/gblocks/css/gutenberg-styles.css';
$content = file_get_contents($file);
if (!$content) {
    die("Failed to read $file\n");
}

$rule = "
.wp-block-cover > .wp-block-cover__inner-container {
  width: 100%;
  max-width: var(--site-shell-max);
  margin-left: auto;
  margin-right: auto;
  padding-left: var(--site-shell-pad);
  padding-right: var(--site-shell-pad);
  box-sizing: border-box;
}
";

// Insert before the first @media (max-width: 1024px)
$pos = strpos($content, '@media (max-width: 1024px)');
if ($pos === false) {
    die("Could not find insertion point\n");
}
// Insert one line before
$pos = strrpos(substr($content, 0, $pos), "\n");
$content = substr_replace($content, $rule . "\n", $pos + 1, 0);

file_put_contents($file, $content);
echo "OK: rule inserted\n";
