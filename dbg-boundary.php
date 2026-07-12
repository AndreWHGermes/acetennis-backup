<?php
require "/var/www/html/wp-load.php";
$c = get_post(60)->post_content;

// Show a detailed breakdown of the section boundary 
// between "помогаем развивать" cover and the next cover
$pos = strpos($c, "помогаем развивать");
$before = strrpos(substr($c, 0, $pos), "<!-- wp:cover");
$section_end = strpos($c, "<!-- /wp:cover -->", $before);
// Get the next 200 chars after this section ends
$boundary = substr($c, $section_end, 300);
echo "=== Boundary after 'помогаем развивать' cover ===\n";
echo json_encode($boundary) . "\n\n";

// Check the "Правильная техника" cover block's inner structure
$pos2 = strpos($c, "Правильная техника");
$cover_start2 = strrpos(substr($c, 0, $pos2), "<!-- wp:cover");
$cover_end2 = strpos($c, "<!-- /wp:cover -->", $cover_start2);
$section2 = substr($c, $cover_start2, $cover_end2 - $cover_start2 + 20);
echo "=== Правильная техника cover ===\n";
echo json_encode($section2) . "\n\n";

// Check for any unusual characters or encoding issues
echo "=== Chars 4000-6000 ===\n";
echo json_encode(substr($c, 4000, 2000)) . "\n";
