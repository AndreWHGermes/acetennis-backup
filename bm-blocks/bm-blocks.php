<?php
/**
 * Plugin Name: BM Blocks
 * Description: Custom Gutenberg blocks — Card, Slider, Tooltip
 * Version: 1.0.0
 * Requires at least: 6.5
 * Requires PHP: 8.0
 */

defined('ABSPATH') || exit;

/**
 * Register blocks using block.json
 */
function bm_blocks_register() {
    $blocks = [
        __DIR__ . '/blocks/card',
        __DIR__ . '/blocks/slider',
        __DIR__ . '/blocks/tooltip',
    ];

    foreach ($blocks as $block) {
        register_block_type($block);
    }
}
add_action('init', 'bm_blocks_register');

/**
 * Enqueue editor scripts and styles manually with proper deps
 */
function bm_blocks_editor_assets() {
    $blocks = [
        'card' => ['bm-card-editor'],
        'slider' => ['bm-slider-editor'],
        'tooltip' => ['bm-tooltip-editor'],
    ];

    foreach ($blocks as $name => $handles) {
        $handle = $handles[0];
        $js_path = "build/{$name}/index.js";
        $css_path = "build/{$name}/style-index.css";

        wp_enqueue_script(
            $handle,
            plugins_url($js_path, __FILE__),
            ['wp-blocks', 'wp-block-editor', 'wp-components', 'wp-element', 'wp-i18n', 'wp-compose'],
            filemtime(__DIR__ . '/' . $js_path),
            true
        );

        wp_enqueue_style(
            $handle . '-style',
            plugins_url($css_path, __FILE__),
            [],
            filemtime(__DIR__ . '/' . $css_path)
        );
    }
}
add_action('enqueue_block_editor_assets', 'bm_blocks_editor_assets');

/**
 * Enqueue Splide.js for the slider block
 */
function bm_blocks_enqueue_assets() {
    if (has_block('bm/slider')) {
        wp_enqueue_style(
            'splide',
            'https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/css/splide.min.css',
            [],
            '4.1.4'
        );
        wp_enqueue_script(
            'splide',
            'https://cdn.jsdelivr.net/npm/@splidejs/splide@4.1.4/dist/js/splide.min.js',
            [],
            '4.1.4',
            true
        );
        wp_enqueue_script(
            'bm-slider-init',
            plugins_url('blocks/slider/slider-init.js', __FILE__),
            ['splide'],
            '1.0.0',
            true
        );
    }
}
add_action('wp_enqueue_scripts', 'bm_blocks_enqueue_assets');
