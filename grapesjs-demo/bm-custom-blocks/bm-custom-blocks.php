<?php
/**
 * Plugin Name: BM Custom Blocks
 * Description: Свои блоки: Card, Slider, Details
 * Version: 1.0
 */

defined('ABSPATH') || exit;

// Подключаем Splide (лёгкий слайдер)
function bm_enqueue_splide() {
  wp_enqueue_style('splide', plugin_dir_url(__FILE__) . 'assets/splide/splide.min.css', [], '4.1.3');
  wp_enqueue_script('splide', plugin_dir_url(__FILE__) . 'assets/splide/splide.min.js', [], '4.1.3', true);
}
add_action('wp_enqueue_scripts', 'bm_enqueue_splide');
add_action('admin_enqueue_scripts', 'bm_enqueue_splide');

// ===== BM CARD =====
function bm_card_block_init() {
  wp_register_script('bm-card-editor', plugin_dir_url(__FILE__) . 'blocks/card/block.js', 
    ['wp-blocks', 'wp-element', 'wp-editor', 'wp-components', 'wp-i18n', 'wp-block-editor'], '1.0');
  wp_register_style('bm-card-style', plugin_dir_url(__FILE__) . 'blocks/card/style.css', [], '1.0');
  
  register_block_type('bm/card', [
    'editor_script' => 'bm-card-editor',
    'style' => 'bm-card-style',
    'render_callback' => 'bm_card_render',
    'attributes' => [
      'padding' => ['type' => 'number', 'default' => 24],
      'bgColor' => ['type' => 'string', 'default' => '#ffffff'],
      'radius' => ['type' => 'number', 'default' => 12],
      'shadow' => ['type' => 'string', 'default' => '0 1px 3px rgba(0,0,0,0.1)'],
      'border' => ['type' => 'string', 'default' => '1px solid #e5e7eb'],
    ]
  ]);
}
add_action('init', 'bm_card_block_init');

function bm_card_render($attributes, $content) {
  $p = $attributes['padding'];
  $bg = $attributes['bgColor'];
  $r = $attributes['radius'];
  $s = $attributes['shadow'];
  $b = $attributes['border'];
  $style = "padding:{$p}px;background:{$bg};border-radius:{$r}px;box-shadow:{$s};border:{$b};";
  return "<div class='bm-card' style='$style'>$content</div>";
}

// ===== BM SLIDER =====
function bm_slider_block_init() {
  wp_register_script('bm-slider-editor', plugin_dir_url(__FILE__) . 'blocks/slider/block.js',
    ['wp-blocks', 'wp-element', 'wp-editor', 'wp-components', 'wp-i18n', 'wp-block-editor'], '1.0');
  wp_register_style('bm-slider-style', plugin_dir_url(__FILE__) . 'blocks/slider/style.css', ['splide'], '1.0');
  wp_register_script('bm-slider-frontend', plugin_dir_url(__FILE__) . 'blocks/slider/frontend.js', ['splide'], '1.0', true);
  
  register_block_type('bm/slider', [
    'editor_script' => 'bm-slider-editor',
    'style' => 'bm-slider-style',
    'render_callback' => 'bm_slider_render',
    'attributes' => [
      'perViewDesktop' => ['type' => 'number', 'default' => 3],
      'perViewTablet' => ['type' => 'number', 'default' => 2],
      'perViewMobile' => ['type' => 'number', 'default' => 1],
      'gap' => ['type' => 'number', 'default' => 16],
      'autoplay' => ['type' => 'boolean', 'default' => false],
      'arrows' => ['type' => 'boolean', 'default' => true],
      'pagination' => ['type' => 'boolean', 'default' => true],
      'height' => ['type' => 'string', 'default' => 'auto'],
    ]
  ]);
  wp_enqueue_script('bm-slider-frontend');
}
add_action('init', 'bm_slider_block_init');

function bm_slider_render($attributes, $content) {
  $id = 'bm-slider-' . wp_unique_id();
  $desk = $attributes['perViewDesktop'];
  $tab = $attributes['perViewTablet'];
  $mob = $attributes['perViewMobile'];
  $gap = $attributes['gap'];
  $auto = $attributes['autoplay'] ? 'true' : 'false';
  $arr = $attributes['arrows'] ? 'true' : 'false';
  $pag = $attributes['pagination'] ? 'true' : 'false';
  $h = $attributes['height'];
  
  // Убираем контейнер-обёртку из content (wp.block.editor добавляет свой)
  $slides = $content;
  
  $html = '<div class="bm-slider-wrap" id="' . $id . '" 
    data-per-desk="' . $desk . '" data-per-tab="' . $tab . '" data-per-mob="' . $mob . '"
    data-gap="' . $gap . '" data-auto="' . $auto . '" data-arrows="' . $arr . '" data-pag="' . $pag . '">
    <div class="splide">
      <div class="splide__track">
        <div class="splide__list">' . $slides . '</div>
      </div>
    </div>
  </div>';
  
  return $html;
}

// ===== BM DETAILS =====
function bm_details_block_init() {
  wp_register_script('bm-details-editor', plugin_dir_url(__FILE__) . 'blocks/details/block.js',
    ['wp-blocks', 'wp-element', 'wp-editor', 'wp-components', 'wp-i18n', 'wp-block-editor'], '1.0');
  wp_register_style('bm-details-style', plugin_dir_url(__FILE__) . 'blocks/details/style.css', [], '1.0');
  
  register_block_type('bm/details', [
    'editor_script' => 'bm-details-editor',
    'style' => 'bm-details-style',
    'render_callback' => 'bm_details_render',
    'attributes' => [
      'title' => ['type' => 'string', 'default' => 'Подробнее'],
      'open' => ['type' => 'boolean', 'default' => false],
      'tooltip' => ['type' => 'boolean', 'default' => false],
    ]
  ]);
}
add_action('init', 'bm_details_block_init');

function bm_details_render($attributes, $content) {
  $title = esc_html($attributes['title']);
  $open = $attributes['open'] ? 'open' : '';
  $tooltip = $attributes['tooltip'] ? 'bm-tooltip' : '';
  $class = 'bm-details ' . $tooltip;
  return "<details class='$class' $open><summary>$title</summary><div class='bm-details-content'>$content</div></details>";
}
