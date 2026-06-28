<?php
/**
 * Theme functions and definitions
 *
 * @package BM_Theme
 * @since 1.0.1
 */

if ( ! defined( 'BM_THEME_VERSION' ) ) {
	define( "BM_THEME_VERSION", "1.0.9" );
}

/**
 * Theme setup
 */
function bm_theme_setup() {
	// Add theme support
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script' ) );
	add_theme_support( 'custom-logo', array(
		'height'      => 60,
		'width'       => 200,
		'flex-height' => true,
		'flex-width'  => true,
	) );
	add_theme_support( 'align-wide' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'editor-styles' );
	add_theme_support( 'wp-block-styles' );

	// Load theme textdomain
	load_theme_textdomain( 'bm-theme', get_template_directory() . '/languages' );

	// Register navigation menus
	register_nav_menus(
		array(
			'primary' => esc_html__( 'Primary Menu', 'bm-theme' ),
			'footer'  => esc_html__( 'Footer Menu', 'bm-theme' ),
		)
	);
}
add_action( 'after_setup_theme', 'bm_theme_setup' );

/**
 * Register widget areas
 */
function bm_theme_widgets_init() {
	register_sidebar(
		array(
			'name'          => esc_html__( 'Footer Widget Area', 'bm-theme' ),
			'id'            => 'footer-1',
			'description'   => esc_html__( 'Add widgets here.', 'bm-theme' ),
			'before_widget' => '<div id="%1$s" class="widget %2$s">',
			'after_widget'  => '</div>',
			'before_title'  => '<h3 class="widget-title">',
			'after_title'   => '</h3>',
		)
	);
}
add_action( 'widgets_init', 'bm_theme_widgets_init' );

/**
 * Enqueue scripts and styles
 */
function bm_theme_scripts() {
	$theme_version = BM_THEME_VERSION;

	// Enqueue styles
	wp_enqueue_style( 'bm-theme-variables', get_template_directory_uri() . '/assets/css/variables.css', array(), $theme_version );
	wp_enqueue_style( 'bm-theme-general', get_template_directory_uri() . '/assets/css/general.css', array( 'bm-theme-variables' ), $theme_version );
	wp_enqueue_style( 'bm-theme-header', get_template_directory_uri() . '/assets/css/header.css', array( 'bm-theme-variables' ), $theme_version );
	wp_enqueue_style( 'bm-theme-sections', get_template_directory_uri() . '/assets/css/sections.css', array( 'bm-theme-variables' ), $theme_version );
	wp_enqueue_style( 'bm-theme-cards', get_template_directory_uri() . '/assets/css/cards.css', array( 'bm-theme-variables' ), $theme_version );
	wp_enqueue_style( 'bm-theme-buttons', get_template_directory_uri() . '/assets/css/buttons.css', array( 'bm-theme-variables' ), $theme_version );
	wp_enqueue_style( 'bm-theme-style', get_stylesheet_uri(), array(), $theme_version );

	// Enqueue fonts (Inter from Google Fonts CDN)
	wp_enqueue_style( 'bm-theme-fonts', 'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap', array(), $theme_version );

	// Enqueue Swiper (if needed)
	wp_enqueue_style( 'swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.css', array(), '11.0.1' );

	// Enqueue scripts
	wp_enqueue_script( 'swiper', 'https://cdn.jsdelivr.net/npm/swiper@11/swiper-bundle.min.js', array(), '11.0.1', true );
	wp_enqueue_script( 'bm-theme-header-js', get_template_directory_uri() . '/assets/js/header.js', array(), $theme_version, true );
	wp_enqueue_script( 'bm-theme-navigation-js', get_template_directory_uri() . '/assets/js/navigation.js', array(), $theme_version, true );
	// REMOVED: conflicts with gblocks frontend.js

	// Localize script for AJAX if needed
	wp_localize_script(
		'bm-theme-header-js',
		'bmThemeData',
		array(
			'headerHeight' => 80,
		)
	);
}
add_action( 'wp_enqueue_scripts', 'bm_theme_scripts' );

/**
 * Custom body classes
 */
function bm_theme_body_classes( $classes ) {
	if ( is_singular() ) {
		$classes[] = 'singular';
	}
	return $classes;
}
add_filter( 'body_class', 'bm_theme_body_classes' );

/**
 * Editor styles
 */
function bm_theme_add_editor_styles() {
	add_editor_style( 'assets/css/variables.css' );
	add_editor_style( 'assets/css/general.css' );
}
add_action( 'admin_init', 'bm_theme_add_editor_styles' );

/**
 * 🚫 Отключаем генерацию block-style-variation-styles от WordPress 7.0
 * Тема BM Theme уже контролирует все стили кнопок (outline, outline--1 и т.д.)
 * через buttons.css. WordPress 7.0 генерирует конкурирующий инлайн CSS
 * с color: currentColor для is-style-outline--1, который перебивает тему.
 */
function bm_theme_dequeue_block_style_variations() {
	wp_dequeue_style( 'block-style-variation-styles' );
	wp_deregister_style( 'block-style-variation-styles' );
}
add_action( 'wp_enqueue_scripts', 'bm_theme_dequeue_block_style_variations', 100 );
