<?php
header('Content-Type: text/html; charset=utf-8');
$content = file_get_contents(__DIR__ . '/editor.html');
if ($content) {
    echo $content;
} else {
    echo "Error loading editor.html";
}
