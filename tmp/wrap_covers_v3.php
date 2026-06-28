<?php
require_once '/var/www/html/wp-load.php';
$post = get_post(111);
$c = $post->post_content;
file_put_contents('/tmp/bak.txt', $c);
echo "BAK ".strlen($c)."\n";

// Colors
$colors = [
  'accent','vivid-cyan-blue','vivid-purple',
  'luminous-vivid-orange','pale-cyan-blue','vivid-green-cyan',
  'accent','vivid-cyan-blue','vivid-purple'
];

// For each section 1-9: find "X. Name" and wrap the heading block in cover
// We'll match on the h2 text content which is unique
$searches = [
  '1. Сетка 2 колонки',
  '2. Сетка 3 колонки',
  '3. Сетка 4 колонки',
  '4. Сетка 2 колонки разной ширины',
  '5. Сетка gbm-grid-2-mob',
  '6. Карточка сплит',
  '7. Слайдер gbm-slider',
  '8. Слайдер gbm-slider-2',
  '9. Слайдер gbm-slider-3'
];

$ci = 0;
foreach ($searches as $s) {
  $pos = strpos($c, $s);
  if ($pos === false) { echo "NF: $s\n"; continue; }
  
  // Find start of the heading block before this text
  $hstart = strrpos(substr($c, 0, $pos), '<!-- wp:heading');
  if ($hstart === false) { echo "NH: $s\n"; continue; }
  
  // Find end: next heading or spacer
  $next_h = strpos($c, '<!-- wp:heading', $hstart + 20);
  if ($next_h === false) $next_h = strlen($c);
  
  $section = substr($c, $hstart, $next_h - $hstart);
  $col = $colors[$ci % count($colors)];
  
  $cover = "\n<!-- wp:cover {".'"overlayColor":"'.$col.'","dimRatio":20,"minHeight":200,"align":"full","tagName":"div"}'." -->\n"
    .'<div class="wp-block-cover" style="min-height:200px">'
    .'<span aria-hidden="true" class="wp-block-cover__background has-'.$col.'-background-color has-background-dim-20 has-background-dim"></span>'
    .'<div class="wp-block-cover__inner-container">'."\n"
    .$section."\n"
    .'</div></div>'."\n"
    .'<!-- /wp:cover -->'."\n";
  
  $c = substr_replace($c, $cover, $hstart, $next_h - $hstart);
  $ci++;
  echo "OK $ci: $s -> $col\n";
}

wp_update_post(['ID'=>111,'post_content'=>$c]);
echo "DONE: $ci covers\n";
