<?php
/**
 * gbm-template functions and definitions
 *
 * @link https://developer.wordpress.org/themes/basics/theme-functions/
 *
 * @package gbm-template
 *
 * Register custom Gutenberg blocks.
 */
require_once get_template_directory() . '/inc/register-blocks.php';

if ( ! defined( '_S_VERSION' ) ) {
	// Replace the version number of the theme on each release.
	define( '_S_VERSION', '1.0.0' );
}

require get_template_directory() . '/inc/gutenberg.php';
require get_template_directory() . '/inc/seo.php';

/**
 * Sets up theme defaults and registers support for various WordPress features.
 *
 * Note that this function is hooked into the after_setup_theme hook, which
 * runs before the init hook. The init hook is too late for some features, such
 * as indicating support for post thumbnails.
 */
function gbm_template_setup() {
	/*
		* Make theme available for translation.
		* Translations can be filed in the /languages/ directory.
 * If you're building a theme based on gbm-template, use a find and replace
 * to change 'gbm-template' to the name of your theme in all the template files.
		*/
	load_theme_textdomain( 'gbm-template', get_template_directory() . '/languages' );

	// Add default posts and comments RSS feed links to head.
	add_theme_support( 'automatic-feed-links' );

	/*
		* Let WordPress manage the document title.
		* By adding theme support, we declare that this theme does not use a
		* hard-coded <title> tag in the document head, and expect WordPress to
		* provide it for us.
		*/
	add_theme_support( 'title-tag' );

	/*
		* Enable support for Post Thumbnails on posts and pages.
		*
		* @link https://developer.wordpress.org/themes/functionality/featured-images-post-thumbnails/
		*/
	add_theme_support( 'post-thumbnails' );
	set_post_thumbnail_size( 1600, 900, true );
	add_image_size( 'gbm-template-blog', 1600, 900, true );
	add_image_size( 'gbm-template-blog-single', 1920, 1080, false );

	add_theme_support( 'editor-color-palette', gbm_template_get_color_palette() );
	add_theme_support( 'editor-gradient-presets', gbm_template_get_gradient_presets() );
	add_theme_support( 'lightbox' );
	add_theme_support( 'custom-spacing' );
	add_theme_support(
		'editor-spacing-sizes',
		array(
			array(
				'name' => __( 'XS', 'gbm-template' ),
				'size' => 'clamp(12px, 1.2vw, 16px)',
				'slug' => 'xs',
			),
			array(
				'name' => __( 'S', 'gbm-template' ),
				'size' => 'clamp(16px, 1.6vw, 24px)',
				'slug' => 's',
			),
			array(
				'name' => __( 'M', 'gbm-template' ),
				'size' => 'clamp(24px, 2vw, 32px)',
				'slug' => 'm',
			),
			array(
				'name' => __( 'L', 'gbm-template' ),
				'size' => 'clamp(32px, 2.8vw, 48px)',
				'slug' => 'l',
			),
			array(
				'name' => __( 'XL', 'gbm-template' ),
				'size' => 'clamp(48px, 4vw, 72px)',
				'slug' => 'xl',
			),
		)
	);

	// This theme uses wp_nav_menu() in one location.
	register_nav_menus(
		array(
			'menu-1'       => esc_html__( 'Primary', 'gbm-template' ),
			'page-sidebar' => esc_html__( 'Page Sidebar', 'gbm-template' ),
			'footer-1'     => esc_html__( 'Footer Column 1', 'gbm-template' ),
			'footer-2'     => esc_html__( 'Footer Column 2', 'gbm-template' ),
		)
	);

	/*
		* Switch default core markup for search form, comment form, and comments
		* to output valid HTML5.
		*/
	add_theme_support(
		'html5',
		array(
			'search-form',
			'comment-form',
			'comment-list',
			'gallery',
			'caption',
			'style',
			'script',
		)
	);

	// Set up the WordPress core custom background feature.
	add_theme_support(
		'custom-background',
		apply_filters(
			'gbm_template_custom_background_args',
			array(
				'default-color' => 'ffffff',
				'default-image' => '',
			)
		)
	);

	// Add theme support for selective refresh for widgets.
	add_theme_support( 'customize-selective-refresh-widgets' );

	/**
	 * Add support for core custom logo.
	 *
	 * @link https://codex.wordpress.org/Theme_Logo
	 */
	add_theme_support(
		'custom-logo',
		array(
			'height'      => 250,
			'width'       => 250,
			'flex-width'  => true,
			'flex-height' => true,
		)
	);
}
add_action( 'after_setup_theme', 'gbm_template_setup' );

function gbm_template_get_resolved_editor_palette() {
	$palette  = gbm_template_get_color_palette();
	$resolved = array();

	foreach ( $palette as $item ) {
		$color = isset( $item['color'] ) ? (string) $item['color'] : '';
		$slug  = isset( $item['slug'] ) ? sanitize_title( $item['slug'] ) : '';
		$hex   = '';

		if ( preg_match( '/var\\(--([a-z0-9-]+)\\)/i', $color, $m ) ) {
			$token = sanitize_key( $m[1] );
			$val   = get_theme_mod( 'gbm_template_color_' . $token, '' );
			$val   = sanitize_hex_color( $val );

			if ( ! empty( $val ) ) {
				$hex = $val;
			} else {
				$hex = gbm_template_get_resolved_color_token( $token );
				if ( empty( $hex ) ) {
					foreach ( gbm_template_get_custom_colors() as $row ) {
						if ( isset( $row['slug'], $row['color'] ) && $row['slug'] === $token ) {
							$hex = sanitize_hex_color( $row['color'] );
							break;
						}
					}
				}
				if ( empty( $hex ) ) {
					$generated = gbm_template_get_generated_palette();
					if ( isset( $generated[ $token ] ) ) {
						$hex = sanitize_hex_color( $generated[ $token ] );
					}
				}
			}
		} else {
			$hex = sanitize_hex_color( $color );
		}

		if ( empty( $hex ) ) {
			continue;
		}

		$resolved[] = array(
			'name'  => isset( $item['name'] ) ? $item['name'] : $slug,
			'slug'  => $slug,
			'color' => $hex,
		);
	}

	return $resolved;
}

function gbm_template_force_editor_palette_settings( $editor_settings, $editor_context ) {
	$theme_palette = gbm_template_get_resolved_editor_palette();
	$editor_settings['colors']    = $theme_palette;
	$editor_settings['gradients'] = gbm_template_get_gradient_presets();

	if ( ! isset( $editor_settings['__experimentalFeatures'] ) || ! is_array( $editor_settings['__experimentalFeatures'] ) ) {
		$editor_settings['__experimentalFeatures'] = array();
	}
	if ( ! isset( $editor_settings['__experimentalFeatures']['color'] ) || ! is_array( $editor_settings['__experimentalFeatures']['color'] ) ) {
		$editor_settings['__experimentalFeatures']['color'] = array();
	}
	if ( ! isset( $editor_settings['__experimentalFeatures']['color']['palette'] ) || ! is_array( $editor_settings['__experimentalFeatures']['color']['palette'] ) ) {
		$editor_settings['__experimentalFeatures']['color']['palette'] = array();
	}
	$editor_settings['__experimentalFeatures']['color']['palette']['theme'] = $theme_palette;

	return $editor_settings;
}
add_filter( 'block_editor_settings_all', 'gbm_template_force_editor_palette_settings', 20, 2 );

/**
 * Get allowed typography presets for theme controls.
 *
 * @return array<string, array<string, string>>
 */
function gbm_template_get_font_choices() {
	return array(
		'arial' => array(
			'label' => 'Arial (safe)',
			'stack' => 'Arial, "Helvetica Neue", Helvetica, sans-serif',
			'url'   => '',
		),
		'verdana' => array(
			'label' => 'Verdana (safe)',
			'stack' => 'Verdana, Geneva, sans-serif',
			'url'   => '',
		),
		'tahoma' => array(
			'label' => 'Tahoma (safe)',
			'stack' => 'Tahoma, Verdana, Arial, sans-serif',
			'url'   => '',
		),
		'georgia' => array(
			'label' => 'Georgia (safe)',
			'stack' => 'Georgia, "Times New Roman", Times, serif',
			'url'   => '',
		),
		'trebuchet' => array(
			'label' => 'Trebuchet MS (safe)',
			'stack' => '"Trebuchet MS", Tahoma, Arial, sans-serif',
			'url'   => '',
		),
		'manrope' => array(
			'label' => 'Manrope',
			'stack' => '"Manrope", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Manrope:wght@400;500;600;700;800',
		),
		'montserrat' => array(
			'label' => 'Montserrat',
			'stack' => '"Montserrat", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Montserrat:wght@400;500;600;700;800',
		),
		'commissioner' => array(
			'label' => 'Commissioner',
			'stack' => '"Commissioner", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Commissioner:wght@400;500;600;700;800',
		),
		'roboto' => array(
			'label' => 'Roboto',
			'stack' => '"Roboto", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Roboto:wght@400;500;700;900',
		),
		'open_sans' => array(
			'label' => 'Open Sans',
			'stack' => '"Open Sans", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Open+Sans:wght@400;500;600;700;800',
		),
		'pt_sans' => array(
			'label' => 'PT Sans',
			'stack' => '"PT Sans", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=PT+Sans:wght@400;700',
		),
		'roboto_condensed' => array(
			'label' => 'Roboto Condensed',
			'stack' => '"Roboto Condensed", Tahoma, Arial, sans-serif',
			'url'   => 'family=Roboto+Condensed:wght@400;500;700',
		),
		'ubuntu' => array(
			'label' => 'Ubuntu',
			'stack' => '"Ubuntu", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Ubuntu:wght@400;500;700',
		),
		'exo_2' => array(
			'label' => 'Exo 2',
			'stack' => '"Exo 2", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Exo+2:wght@400;500;600;700;800',
		),
		'rubik' => array(
			'label' => 'Rubik',
			'stack' => '"Rubik", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Rubik:wght@400;500;700;800',
		),
		'inter' => array(
			'label' => 'Inter',
			'stack' => '"Inter", Verdana, Tahoma, Arial, sans-serif',
			'url'   => 'family=Inter:wght@400;500;600;700;800',
		),
		'merriweather' => array(
			'label' => 'Merriweather',
			'stack' => '"Merriweather", Georgia, "Times New Roman", serif',
			'url'   => 'family=Merriweather:wght@400;700;900',
		),
		'playfair_display' => array(
			'label' => 'Playfair Display',
			'stack' => '"Playfair Display", Georgia, serif',
			'url'   => 'family=Playfair+Display:wght@400;500;700;800',
		),
		'lora' => array(
			'label' => 'Lora',
			'stack' => '"Lora", Georgia, "Times New Roman", serif',
			'url'   => 'family=Lora:wght@400;500;600;700',
		),
		'system' => array(
			'label' => 'System (Verdana/Tahoma/Arial)',
			'stack' => 'Verdana, Tahoma, Arial, sans-serif',
			'url'   => '',
		),
	);
}

function gbm_template_get_font_fallback_choices() {
	return array(
		'arial'     => 'Arial, "Helvetica Neue", Helvetica, sans-serif',
		'verdana'   => 'Verdana, Geneva, sans-serif',
		'tahoma'    => 'Tahoma, Verdana, Arial, sans-serif',
		'georgia'   => 'Georgia, "Times New Roman", Times, serif',
		'trebuchet' => '"Trebuchet MS", Tahoma, Arial, sans-serif',
		'system'    => 'Verdana, Tahoma, Arial, sans-serif',
	);
}

function gbm_template_get_font_mod_value( $mod_name, $default = 'manrope' ) {
	$choices = gbm_template_get_font_choices();
	$value   = get_theme_mod( $mod_name, $default );
	return isset( $choices[ $value ] ) ? $value : $default;
}

function gbm_template_get_font_fallback_mod_value( $mod_name, $default = 'system' ) {
	$choices = gbm_template_get_font_fallback_choices();
	$value   = get_theme_mod( $mod_name, $default );
	return isset( $choices[ $value ] ) ? $value : $default;
}

function gbm_template_get_selected_font_css_stacks() {
	$choices = gbm_template_get_font_choices();
	$fallbacks = gbm_template_get_font_fallback_choices();
	$header    = gbm_template_get_font_mod_value( 'gbm_template_header_font', 'manrope' );
	$content   = gbm_template_get_font_mod_value( 'gbm_template_content_font', 'manrope' );
	$header_fb = gbm_template_get_font_fallback_mod_value( 'gbm_template_header_font_fallback', 'system' );
	$content_fb = gbm_template_get_font_fallback_mod_value( 'gbm_template_content_font_fallback', 'system' );

	$header_stack = $choices[ $header ]['stack'];
	$content_stack = $choices[ $content ]['stack'];

	// For Google fonts keep explicit family first, then selected safe fallback stack.
	if ( ! empty( $choices[ $header ]['url'] ) ) {
		$header_stack = '"' . $choices[ $header ]['label'] . '", ' . $fallbacks[ $header_fb ];
	}
	if ( ! empty( $choices[ $content ]['url'] ) ) {
		$content_stack = '"' . $choices[ $content ]['label'] . '", ' . $fallbacks[ $content_fb ];
	}

	return array(
		'header'  => $header_stack,
		'content' => $content_stack,
	);
}

function gbm_template_get_selected_google_fonts_url() {
	$choices = gbm_template_get_font_choices();
	$header  = gbm_template_get_font_mod_value( 'gbm_template_header_font', 'manrope' );
	$content = gbm_template_get_font_mod_value( 'gbm_template_content_font', 'manrope' );
	$families = array();

	if ( ! empty( $choices[ $header ]['url'] ) ) {
		$families[] = $choices[ $header ]['url'];
	}
	if ( ! empty( $choices[ $content ]['url'] ) ) {
		$families[] = $choices[ $content ]['url'];
	}

	$families = array_values( array_unique( $families ) );
	if ( empty( $families ) ) {
		return '';
	}

	return 'https://fonts.googleapis.com/css2?' . implode( '&', $families ) . '&display=swap&subset=cyrillic,cyrillic-ext';
}

function gbm_template_get_typography_css_overrides() {
	$header_weight = get_theme_mod( 'gbm_template_header_font_weight', '800' );
	$content_weight = get_theme_mod( 'gbm_template_content_font_weight', '400' );
	$header_style = get_theme_mod( 'gbm_template_header_font_style', 'normal' );
	$content_style = get_theme_mod( 'gbm_template_content_font_style', 'normal' );
	$header_transform = get_theme_mod( 'gbm_template_header_text_transform', 'none' );
	$header_line_height = get_theme_mod( 'gbm_template_header_line_height', '1.2' );
	$content_line_height = get_theme_mod( 'gbm_template_content_line_height', '1.5' );
	$header_letter_spacing = get_theme_mod( 'gbm_template_header_letter_spacing', '0' );
	$content_letter_spacing = get_theme_mod( 'gbm_template_content_letter_spacing', '0' );
	$h_sizes = array(
		'--content-h1-size' => get_theme_mod( 'gbm_template_h1_size', 'clamp(32px, 3.68vw, 58px)' ),
		'--content-h2-size' => get_theme_mod( 'gbm_template_h2_size', 'clamp(27px, 2.88vw, 45px)' ),
		'--content-h3-size' => get_theme_mod( 'gbm_template_h3_size', 'clamp(21px, 2.24vw, 30px)' ),
		'--content-h4-size' => get_theme_mod( 'gbm_template_h4_size', 'clamp(18px, 1.6vw, 22px)' ),
		'--content-h5-size' => get_theme_mod( 'gbm_template_h5_size', 'clamp(14px, 1.08vw, 17px)' ),
		'--content-h6-size' => get_theme_mod( 'gbm_template_h6_size', 'clamp(11px, 0.88vw, 13px)' ),
		'--wp--preset--font-size--small' => get_theme_mod( 'gbm_template_wp_small', 'clamp(14px, 1.2vw, 26px)' ),
		'--wp--preset--font-size--medium' => get_theme_mod( 'gbm_template_wp_medium', 'clamp(18px, 2.4vw, 42px)' ),
		'--wp--preset--font-size--large' => get_theme_mod( 'gbm_template_wp_large', 'clamp(24px, 3.6vw, 58px)' ),
		'--wp--preset--font-size--x-large' => get_theme_mod( 'gbm_template_wp_xlarge', 'clamp(30px, 5.1vw, 80px)' ),
	);

	$css = ':root{';
	$css .= '--header-font-weight:' . esc_attr( $header_weight ) . ';';
	$css .= '--content-font-weight:' . esc_attr( $content_weight ) . ';';
	$css .= '--header-font-style:' . esc_attr( $header_style ) . ';';
	$css .= '--content-font-style:' . esc_attr( $content_style ) . ';';
	$css .= '--header-text-transform:' . esc_attr( $header_transform ) . ';';
	$css .= '--content-heading-line-height:' . esc_attr( $header_line_height ) . ';';
	$css .= '--content-text-line-height:' . esc_attr( $content_line_height ) . ';';
	$css .= '--content-heading-letter-spacing:' . esc_attr( $header_letter_spacing ) . ';';
	$css .= '--content-text-letter-spacing:' . esc_attr( $content_letter_spacing ) . ';';
	foreach ( $h_sizes as $var => $val ) {
		$css .= $var . ':' . esc_attr( (string) $val ) . ';';
	}
	$css .= '}';
	return $css;
}


function gbm_template_get_customizer_color_css_overrides() {
	$css = ':root{';
	foreach ( gbm_template_get_color_palette() as $color ) {
		$slug = sanitize_title( $color['slug'] );
		$val  = gbm_template_get_resolved_color_token( $slug );
		$token = '';
		if ( isset( $color['color'] ) && is_string( $color['color'] ) && preg_match( '/var\\(--([a-z0-9-]+)\\)/i', $color['color'], $m ) ) {
			$token = $m[1];
		}
		if ( empty( $token ) ) {
			continue;
		}
		if ( ! empty( $val ) ) {
			$css .= '--' . $token . ':' . $val . ';';
		}
	}

	$generated = gbm_template_get_generated_palette();
	foreach ( $generated as $token => $value ) {
		$css .= '--' . sanitize_key( $token ) . ':' . sanitize_hex_color( $value ) . ';';
	}

	$css .= '}';
	return $css;
}

function gbm_template_get_tokens_css_variables() {
	$file = get_template_directory() . '/css/tokens.css';
	if ( ! file_exists( $file ) ) {
		return array();
	}
	$content = file_get_contents( $file );
	if ( false === $content ) {
		return array();
	}
	$tokens = array();
	if ( preg_match_all( '/--([a-z0-9-]+)\s*:\s*([^;]+);/i', $content, $matches, PREG_SET_ORDER ) ) {
		foreach ( $matches as $m ) {
			$name  = sanitize_key( $m[1] );
			$value = trim( preg_replace( '/\s+/', ' ', $m[2] ) );
			if ( '' === $name || '' === $value ) {
				continue;
			}
			$tokens[ $name ] = $value;
		}
	}
	return $tokens;
}

function gbm_template_get_customizer_token_css_overrides() {
	$tokens = gbm_template_get_tokens_css_variables();
	if ( empty( $tokens ) ) {
		return '';
	}
	$allowed_tokens = array(
		'content-card-radius',
		'content-card-shadow',
		'content-card-padding',
		'content-card-padding-fluid',
		'content-card-padding-large',
		'content-card-padding-mobile',
		'content-block-gap',
		'section-gap',
		'section-gap-wide',
		'section-gap-wide-mobile',
		'section-pad-y',
		'section-pad-y-mobile',
		'sidebar-gap',
		'content-layout-gap',
		'content-layout-gap-mobile',
		'content-layout-pad-bottom',
		'content-layout-pad-bottom-mobile',
		'site-header-bg',
		'site-header-bg-mobile',
		'main-bg',
		'oc-panel-bg',
		'offcanvas-backdrop-bg',
		'site-header-link-color',
		'site-header-link-active-color',
		'site-header-active-line-bg',
		'site-header-dropdown-link-color',
		'site-header-dropdown-link-hover-color',
		'site-header-dropdown-link-hover-bg',
		'site-header-dropdown-dot-color',
		'button-primary-bg',
		'button-primary-text',
		'button-primary-bg-hover',
		'button-outline-text',
		'button-outline-border',
		'button-outline-bg',
		'button-outline-text-hover',
		'button-outline-border-hover',
		'button-outline-bg-hover',
		'base-button-bg',
		'base-button-text',
		'base-button-border',
	);
	$css = ':root{';
	foreach ( $tokens as $token_name => $default_value ) {
		if ( ! in_array( $token_name, $allowed_tokens, true ) ) {
			continue;
		}
		$setting_id = 'gbm_template_token_' . sanitize_key( str_replace( '-', '_', $token_name ) );
		$token_pick = sanitize_key( (string) get_theme_mod( $setting_id . '_token', '' ) );
		$opacity    = (int) get_theme_mod( $setting_id . '_opacity', 100 );
		$opacity    = max( 0, min( 100, $opacity ) );
		if ( '' !== $token_pick ) {
			$picked_expr = 'var(--' . $token_pick . ')';
			if ( $opacity >= 100 ) {
				$val = $picked_expr;
			} else {
				$val = 'color-mix(in srgb, ' . $picked_expr . ' ' . $opacity . '%, transparent)';
			}
		} else {
			$val = trim( (string) get_theme_mod( $setting_id, $default_value ) );
		}
		if ( '' === $val ) {
			continue;
		}
		if ( 'content-card-radius' === $token_name && preg_match( '/^\d+$/', $val ) ) {
			$val .= 'px';
		}
		$css .= '--' . $token_name . ':' . esc_attr( $val ) . ';';
	}
	$css .= '}';
	return $css;
}

function gbm_template_hex_to_rgb_components( $hex ) {
	$hex = ltrim( (string) $hex, '#' );
	if ( 3 === strlen( $hex ) ) {
		$hex = $hex[0] . $hex[0] . $hex[1] . $hex[1] . $hex[2] . $hex[2];
	}
	if ( 6 !== strlen( $hex ) || ! ctype_xdigit( $hex ) ) {
		return null;
	}
	return array(
		hexdec( substr( $hex, 0, 2 ) ),
		hexdec( substr( $hex, 2, 2 ) ),
		hexdec( substr( $hex, 4, 2 ) ),
	);
}

function gbm_template_rgb_components_to_hex( $r, $g, $b ) {
	$r = max( 0, min( 255, (int) round( $r ) ) );
	$g = max( 0, min( 255, (int) round( $g ) ) );
	$b = max( 0, min( 255, (int) round( $b ) ) );
	return sprintf( '#%02x%02x%02x', $r, $g, $b );
}

function gbm_template_mix_hex_colors( $hex_a, $hex_b, $ratio ) {
	$rgb_a = gbm_template_hex_to_rgb_components( $hex_a );
	$rgb_b = gbm_template_hex_to_rgb_components( $hex_b );
	if ( null === $rgb_a || null === $rgb_b ) {
		return '';
	}
	$ratio = max( 0, min( 1, (float) $ratio ) );
	return gbm_template_rgb_components_to_hex(
		$rgb_a[0] * ( 1 - $ratio ) + $rgb_b[0] * $ratio,
		$rgb_a[1] * ( 1 - $ratio ) + $rgb_b[1] * $ratio,
		$rgb_a[2] * ( 1 - $ratio ) + $rgb_b[2] * $ratio
	);
}

function gbm_template_get_default_color_seeds() {
	return array(
		'brand'   => '#1d3454',
		'brand-lighter' => '#7085a0',
		'brand-light' => '#4a607d',
		'brand-dark'  => '#122238',
		'brand-darker' => '#0b1628',
		'accent'  => '#68b435',
		'accent-lighter' => '#a2d987',
		'accent-light' => '#8bc864',
		'accent-dark'  => '#4a8a25',
		'accent-darker' => '#2f5f12',
		'neutral' => '#6b7280',
		'neutral-lighter' => '#b2b7c1',
		'neutral-light' => '#8c93a0',
		'neutral-dark'  => '#4b5360',
		'neutral-darker' => '#313946',
		'success' => '#3e8f6a',
		'info'    => '#3d6fd1',
		'warning' => '#c98a33',
		'danger'  => '#c44e4e',
		'white'   => '#ffffff',
		'black'   => '#000000',
	);
}
function gbm_template_get_custom_colors() {
	$raw = get_theme_mod( 'gbm_template_custom_colors', '[]' );
	$decoded = json_decode( (string) $raw, true );
	if ( ! is_array( $decoded ) ) { return array(); }
	$out = array();
	foreach ( $decoded as $row ) {
		if ( ! is_array( $row ) ) { continue; }
		$name = isset( $row['name'] ) ? sanitize_text_field( (string) $row['name'] ) : '';
		$slug = isset( $row['slug'] ) ? sanitize_key( (string) $row['slug'] ) : '';
		$hex  = isset( $row['color'] ) ? sanitize_hex_color( $row['color'] ) : '';
		if ( '' === $name || '' === $slug || '' === $hex ) { continue; }
		$out[] = array( 'name' => $name, 'slug' => $slug, 'color' => $hex );
	}
	return $out;
}

function gbm_template_get_generated_palette() {
	return array();
}

function gbm_template_get_resolved_color_token( $slug ) {
	$defaults = gbm_template_get_default_color_seeds();
	$manual   = get_theme_mod( 'gbm_template_color_' . $slug, '' );
	$manual   = sanitize_hex_color( $manual );
	if ( ! empty( $manual ) ) {
		return $manual;
	}

	if ( in_array( $slug, array( 'brand', 'brand-lighter', 'brand-light', 'brand-dark', 'brand-darker', 'accent', 'accent-lighter', 'accent-light', 'accent-dark', 'accent-darker', 'neutral', 'neutral-lighter', 'neutral-light', 'neutral-dark', 'neutral-darker', 'success', 'info', 'warning', 'danger' ), true ) ) {
		$seed = get_theme_mod( 'gbm_template_color_seed_' . $slug, $defaults[ $slug ] );
		$seed = sanitize_hex_color( $seed );
		return ! empty( $seed ) ? $seed : $defaults[ $slug ];
	}

	if ( isset( $defaults[ $slug ] ) ) {
		return $defaults[ $slug ];
	}

	return '';
}

/**
 * Set the content width in pixels, based on the theme's design and stylesheet.
 *
 * Priority 0 to make it available to lower priority callbacks.
 *
 * @global int $content_width
 */
function gbm_template_content_width() {
	$GLOBALS['content_width'] = apply_filters( 'gbm_template_content_width', 640 );
}
add_action( 'after_setup_theme', 'gbm_template_content_width', 0 );

/**
 * Register widget area.
 *
 * @link https://developer.wordpress.org/themes/functionality/sidebars/#registering-a-sidebar
 */
function gbm_template_widgets_init() {
	register_sidebar(
		array(
			'name'          => esc_html__( 'Sidebar', 'gbm-template' ),
			'id'            => 'sidebar-1',
			'description'   => esc_html__( 'Add widgets here.', 'gbm-template' ),
			'before_widget' => '<section id="%1$s" class="widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h2 class="widget-title">',
			'after_title'   => '</h2>',
		)
	);

	register_sidebar(
		array(
			'name'          => esc_html__( 'Blog Sidebar', 'gbm-template' ),
			'id'            => 'sidebar-blog',
			'description'   => esc_html__( 'Widgets in this area will be shown on blog archive and single post pages.', 'gbm-template' ),
			'before_widget' => '<section id="%1$s" class="widget widget-card %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h2 class="widget-title">',
			'after_title'   => '</h2>',
		)
	);

	register_sidebar(
		array(
			'name'          => esc_html__( 'Footer Contacts', 'gbm-template' ),
			'id'            => 'sidebar-footer-contacts',
			'description'   => esc_html__( 'Widgets in this area will be shown in the "For You Today" footer section.', 'gbm-template' ),
			'before_widget' => '<section id="%1$s" class="widget footer-widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h2 class="widget-title footer-widget-title">',
			'after_title'   => '</h2>',
		)
	);

	register_sidebar(
		array(
			'name'          => esc_html__( 'Callback Modal', 'gbm-template' ),
			'id'            => 'sidebar-callback-modal',
			'description'   => esc_html__( 'Widgets in this area are shown inside the callback modal window.', 'gbm-template' ),
			'before_widget' => '<section id="%1$s" class="widget %2$s">',
			'after_widget'  => '</section>',
			'before_title'  => '<h2 class="widget-title">',
			'after_title'   => '</h2>',
		)
	);
}
add_action( 'widgets_init', 'gbm_template_widgets_init' );

/**
 * Enqueue scripts and styles.
 */
function gbm_template_scripts() {
	$theme_dir = get_template_directory();
	$theme_uri = get_template_directory_uri();
	$tokens_css_ver = file_exists( $theme_dir . '/css/tokens.css' ) ? filemtime( $theme_dir . '/css/tokens.css' ) : _S_VERSION;
	$reset_css_ver = file_exists( $theme_dir . '/css/reset.css' ) ? filemtime( $theme_dir . '/css/reset.css' ) : _S_VERSION;
	$theme_css_ver = file_exists( $theme_dir . '/css/gutenberg-styles.css' ) ? filemtime( $theme_dir . '/css/gutenberg-styles.css' ) : _S_VERSION;
	$theme_js_ver  = file_exists( $theme_dir . '/js/gutenberg-scripts.js' ) ? filemtime( $theme_dir . '/js/gutenberg-scripts.js' ) : _S_VERSION;
	$swiper_css_ver = file_exists( $theme_dir . '/css/vendor/swiper/swiper-bundle.min.css' ) ? filemtime( $theme_dir . '/css/vendor/swiper/swiper-bundle.min.css' ) : _S_VERSION;
	$swiper_js_ver  = file_exists( $theme_dir . '/js/vendor/swiper/swiper-bundle.min.js' ) ? filemtime( $theme_dir . '/js/vendor/swiper/swiper-bundle.min.js' ) : _S_VERSION;
	$off_canvas_css_ver = file_exists( $theme_dir . '/css/off-canvas-menu.css' ) ? filemtime( $theme_dir . '/css/off-canvas-menu.css' ) : _S_VERSION;
	$off_canvas_js_ver  = file_exists( $theme_dir . '/js/off-canvas-menu.js' ) ? filemtime( $theme_dir . '/js/off-canvas-menu.js' ) : _S_VERSION;
	$callback_css_ver = file_exists( $theme_dir . '/css/callback-widget.css' ) ? filemtime( $theme_dir . '/css/callback-widget.css' ) : _S_VERSION;
	$callback_js_ver  = file_exists( $theme_dir . '/js/callback-widget.js' ) ? filemtime( $theme_dir . '/js/callback-widget.js' ) : _S_VERSION;
	$gallery_lightbox_overrides_css_ver = file_exists( $theme_dir . '/css/gallery-lightbox-overrides.css' ) ? filemtime( $theme_dir . '/css/gallery-lightbox-overrides.css' ) : _S_VERSION;
	$gallery_lightbox_js_ver  = file_exists( $theme_dir . '/js/gallery-lightbox.js' ) ? filemtime( $theme_dir . '/js/gallery-lightbox.js' ) : _S_VERSION;
	$form_controls_css_ver = file_exists( $theme_dir . '/css/form-controls.css' ) ? filemtime( $theme_dir . '/css/form-controls.css' ) : _S_VERSION;
	$cf7_styles_css_ver = file_exists( $theme_dir . '/css/cf7-styles.css' ) ? filemtime( $theme_dir . '/css/cf7-styles.css' ) : _S_VERSION;
	$page_layout_css_ver = file_exists( $theme_dir . '/css/page-layout.css' ) ? filemtime( $theme_dir . '/css/page-layout.css' ) : _S_VERSION;
	$content_components_css_ver = file_exists( $theme_dir . '/css/content-components.css' ) ? filemtime( $theme_dir . '/css/content-components.css' ) : _S_VERSION;
	$navigation_css_ver = file_exists( $theme_dir . '/css/navigation.css' ) ? filemtime( $theme_dir . '/css/navigation.css' ) : _S_VERSION;

	$font_url = gbm_template_get_selected_google_fonts_url();
	if ( '' !== $font_url ) {
		wp_enqueue_style( 'gbm-template-fonts', $font_url, array(), null );
	} else {
		// Keep handle registered for dependent styles when only safe fonts are selected.
		wp_register_style( 'gbm-template-fonts', false, array(), null );
		wp_enqueue_style( 'gbm-template-fonts' );
	}

	wp_enqueue_style( 'gbm-template-tokens', $theme_uri . '/css/tokens.css', array(), $tokens_css_ver );
	$font_stacks = gbm_template_get_selected_font_css_stacks();
	$font_css    = ':root{--header-font-family:' . $font_stacks['header'] . ';--content-text-font-family:' . $font_stacks['content'] . ';}';
	wp_add_inline_style( 'gbm-template-tokens', $font_css );
	wp_add_inline_style( 'gbm-template-tokens', gbm_template_get_typography_css_overrides() );
	wp_add_inline_style( 'gbm-template-tokens', gbm_template_get_customizer_color_css_overrides() );
	wp_add_inline_style( 'gbm-template-tokens', gbm_template_get_customizer_token_css_overrides() );
	wp_enqueue_style( 'gbm-template-reset', $theme_uri . '/css/reset.css', array(), $reset_css_ver );
	wp_enqueue_style( 'gbm-template-style', get_stylesheet_uri(), array( 'gbm-template-tokens', 'gbm-template-reset' ), _S_VERSION );
	wp_style_add_data( 'gbm-template-style', 'rtl', 'replace' );
	wp_enqueue_style( 'gbm-template-form-controls', $theme_uri . '/css/form-controls.css', array( 'gbm-template-style', 'gbm-template-fonts' ), $form_controls_css_ver );
	wp_enqueue_style( 'gbm-template-content-components', $theme_uri . '/css/content-components.css', array( 'gbm-template-form-controls' ), $content_components_css_ver );
	wp_enqueue_style( 'gbm-template-cf7-styles', $theme_uri . '/css/cf7-styles.css', array( 'gbm-template-form-controls' ), $cf7_styles_css_ver );
	wp_enqueue_style( 'gbm-template-swiper', $theme_uri . '/css/vendor/swiper/swiper-bundle.min.css', array( 'gbm-template-style' ), $swiper_css_ver );

	// ────────────────────────────────────────────────────────────
	// Кастомные стили gbm-template (всегда после базовых/внешних)
	// Должны загружаться последними для правильного каскада.
	// ────────────────────────────────────────────────────────────

	wp_enqueue_style( 'gbm-template-gutenberg-styles', $theme_uri . '/css/gutenberg-styles.css', array( 'gbm-template-style', 'gbm-template-fonts' ), $theme_css_ver );
	foreach ( gbm_template_get_shared_block_styles() as $handle => $relative_path ) {
		$file_path = $theme_dir . $relative_path;
		$file_uri  = $theme_uri . $relative_path;
		$version   = file_exists( $file_path ) ? filemtime( $file_path ) : _S_VERSION;

		wp_enqueue_style( $handle, $file_uri, array( 'gbm-template-gutenberg-styles' ), $version );
	}
	$footer_css_ver = file_exists( $theme_dir . '/css/footer.css' ) ? filemtime( $theme_dir . '/css/footer.css' ) : _S_VERSION;
	wp_enqueue_style( 'gbm-template-footer', $theme_uri . '/css/footer.css', array( 'gbm-template-style' ), $footer_css_ver );
	wp_enqueue_style( 'gbm-template-navigation', $theme_uri . '/css/navigation.css', array( 'gbm-template-style' ), $navigation_css_ver );
	wp_enqueue_style( 'gbm-template-off-canvas-menu', $theme_uri . '/css/off-canvas-menu.css', array( 'gbm-template-style' ), $off_canvas_css_ver );
	wp_enqueue_style( 'gbm-template-callback-widget', $theme_uri . '/css/callback-widget.css', array( 'gbm-template-style', 'gbm-template-form-controls' ), $callback_css_ver );
	wp_enqueue_style( 'gbm-template-gallery-lightbox-overrides', $theme_uri . '/css/gallery-lightbox-overrides.css', array( 'gbm-template-gutenberg-styles' ), $gallery_lightbox_overrides_css_ver );
	wp_add_inline_style( 'gbm-template-gutenberg-styles', gbm_template_get_palette_css() );

	if ( is_page() && ! is_page_template( 'page-landing.php' ) ) {
		wp_enqueue_style( 'gbm-template-page-layout', $theme_uri . '/css/page-layout.css', array( 'gbm-template-style', 'gbm-template-content-components' ), $page_layout_css_ver );
	}

	if ( is_home() || is_archive() || is_singular( 'post' ) ) {
		$blog_css_ver = file_exists( $theme_dir . '/css/blog-layout.css' ) ? filemtime( $theme_dir . '/css/blog-layout.css' ) : _S_VERSION;
		wp_enqueue_style( 'gbm-template-blog-layout', $theme_uri . '/css/blog-layout.css', array( 'gbm-template-content-components' ), $blog_css_ver );
	}

	if ( is_singular( 'wiki' ) || is_post_type_archive( 'wiki' ) ) {
		$wiki_css_ver = file_exists( $theme_dir . '/css/wiki-layout.css' ) ? filemtime( $theme_dir . '/css/wiki-layout.css' ) : _S_VERSION;
		wp_enqueue_style( 'gbm-template-wiki-layout', $theme_uri . '/css/wiki-layout.css', array( 'gbm-template-content-components' ), $wiki_css_ver );
	}

	wp_enqueue_script( 'gbm-template-navigation', get_template_directory_uri() . '/js/navigation.js', array(), _S_VERSION, true );
	wp_enqueue_script( 'gbm-template-swiper', $theme_uri . '/js/vendor/swiper/swiper-bundle.min.js', array(), $swiper_js_ver, true );
	wp_enqueue_script( 'gbm-template-gutenberg-scripts', $theme_uri . '/js/gutenberg-scripts.js', array( 'gbm-template-swiper' ), $theme_js_ver, true );
	wp_enqueue_script( 'gbm-template-off-canvas-menu', $theme_uri . '/js/off-canvas-menu.js', array(), $off_canvas_js_ver, true );
	wp_enqueue_script( 'gbm-template-callback-widget', $theme_uri . '/js/callback-widget.js', array(), $callback_js_ver, true );
	wp_enqueue_script( 'gbm-template-gallery-lightbox', $theme_uri . '/js/gallery-lightbox.js', array(), $gallery_lightbox_js_ver, true );

	if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
		wp_enqueue_script( 'comment-reply' );
	}
}
add_action( 'wp_enqueue_scripts', 'gbm_template_scripts', 999 );

/**
 * Prevent critical WordPress and CF7 scripts from being deferred/async-loaded.
 *
 * Some optimization layers can add async/defer globally, which breaks inline
 * translation bootstrapping that expects the global `wp` namespace to exist.
 *
 * @param string $tag    The script tag.
 * @param string $handle Registered script handle.
 * @param string $src    Script source.
 * @return string
 */
function gbm_template_preserve_wp_script_order( $tag, $handle, $src ) {
	$protected_handles = array(
		'wp-hooks',
		'wp-i18n',
		'contact-form-7',
		'swv',
		'admin-bar',
		'gbm-template-gutenberg-scripts-editor',
	);

	if ( ! in_array( $handle, $protected_handles, true ) ) {
		return $tag;
	}

	$tag = str_replace( ' defer="defer"', '', $tag );
	$tag = str_replace( ' defer', '', $tag );
	$tag = str_replace( ' async="async"', '', $tag );
	$tag = str_replace( ' async', '', $tag );

	return $tag;
}
add_filter( 'script_loader_tag', 'gbm_template_preserve_wp_script_order', 20, 3 );

/**
 * Remove legacy page templates from the editor template selector.
 *
 * @param array $page_templates Theme page templates.
 * @return array
 */
function gbm_template_filter_legacy_page_templates( $page_templates ) {
	unset( $page_templates['page-full-width.php'] );
	unset( $page_templates['gbm-template/page-full-width.php'] );

	// Guard against duplicated template labels (can happen after file renames/cache).
	$seen_labels = array();
	foreach ( $page_templates as $template_file => $template_label ) {
		$label_key = sanitize_title( (string) $template_label );
		if ( isset( $seen_labels[ $label_key ] ) ) {
			unset( $page_templates[ $template_file ] );
			continue;
		}
		$seen_labels[ $label_key ] = true;
	}

	return $page_templates;
}
add_filter( 'theme_page_templates', 'gbm_template_filter_legacy_page_templates' );

/**
 * Recursively force core/gallery inner core/image blocks to use full size.
 *
 * @param array $block Parsed block.
 * @return array
 */
function gbm_template_force_gallery_image_size_full_recursive( $block ) {
	if ( ! is_array( $block ) ) {
		return $block;
	}

	if ( isset( $block['blockName'] ) && 'core/image' === $block['blockName'] ) {
		if ( ! isset( $block['attrs'] ) || ! is_array( $block['attrs'] ) ) {
			$block['attrs'] = array();
		}
		$block['attrs']['sizeSlug'] = 'full';
		$block['attrs']['linkDestination'] = 'media';
		$block['attrs']['linkTo'] = 'media';
		if ( ! isset( $block['attrs']['lightbox'] ) || ! is_array( $block['attrs']['lightbox'] ) ) {
			$block['attrs']['lightbox'] = array();
		}
		$block['attrs']['lightbox']['enabled'] = true;
	}

	if ( ! empty( $block['innerBlocks'] ) && is_array( $block['innerBlocks'] ) ) {
		foreach ( $block['innerBlocks'] as $index => $inner_block ) {
			$block['innerBlocks'][ $index ] = gbm_template_force_gallery_image_size_full_recursive( $inner_block );
		}
	}

	return $block;
}

/**
 * Force gallery images to render in full size on the frontend.
 *
 * @param array $parsed_block Parsed block data.
 * @return array
 */
function gbm_template_force_gallery_images_full_size( $parsed_block ) {
	if ( is_admin() ) {
		return $parsed_block;
	}

	if ( empty( $parsed_block['blockName'] ) || 'core/gallery' !== $parsed_block['blockName'] ) {
		return $parsed_block;
	}

	if ( ! isset( $parsed_block['attrs'] ) || ! is_array( $parsed_block['attrs'] ) ) {
		$parsed_block['attrs'] = array();
	}
	if ( ! isset( $parsed_block['attrs']['lightbox'] ) || ! is_array( $parsed_block['attrs']['lightbox'] ) ) {
		$parsed_block['attrs']['lightbox'] = array();
	}
	$parsed_block['attrs']['lightbox']['enabled'] = true;
	$parsed_block['attrs']['linkTo'] = 'media';
	$parsed_block['attrs']['linkDestination'] = 'media';
	$parsed_block['attrs']['imageCrop'] = true;

	return gbm_template_force_gallery_image_size_full_recursive( $parsed_block );
}
add_filter( 'render_block_data', 'gbm_template_force_gallery_images_full_size', 10, 1 );

/**
 * Force gallery markup to be linkable for WP lightbox in all Gutenberg variants.
 *
 * Some WP/Gutenberg combinations ignore gallery link attrs for nested images and
 * output plain <img> without <a>. This fallback rewrites only core/gallery HTML.
 *
 * @param string $block_content Rendered block HTML.
 * @param array  $block         Parsed block.
 * @return string
 */
function gbm_template_force_gallery_markup_links( $block_content, $block ) {
	if ( is_admin() ) {
		return $block_content;
	}

	if ( empty( $block['blockName'] ) || 'core/gallery' !== $block['blockName'] ) {
		return $block_content;
	}

	if ( false === strpos( $block_content, 'wp-block-gallery' ) || false === strpos( $block_content, '<img' ) ) {
		return $block_content;
	}

	$callback = static function( $m ) {
		$figure_open = $m[1];
		$img_html    = $m[2];
		$figure_end  = $m[3];

		$src = '';
		if ( preg_match( '/\s(?:src|data-src)=["\']([^"\']+)["\']/i', $img_html, $src_match ) ) {
			$src = $src_match[1];
		}

		$attachment_id = 0;
		if ( preg_match( '/\sdata-id=["\'](\d+)["\']/i', $img_html, $id_match ) ) {
			$attachment_id = (int) $id_match[1];
		}

		$width  = 0;
		$height = 0;
		$href   = $src;

		if ( $attachment_id > 0 ) {
			$full = wp_get_attachment_image_src( $attachment_id, 'full' );
			if ( is_array( $full ) && ! empty( $full[0] ) ) {
				$href   = (string) $full[0];
				$width  = isset( $full[1] ) ? (int) $full[1] : 0;
				$height = isset( $full[2] ) ? (int) $full[2] : 0;
			}
		}

		if ( '' === $href ) {
			return $m[0];
		}

		$anchor_attrs = 'href="' . esc_url( $href ) . '"';
		if ( $width > 0 && $height > 0 ) {
			$anchor_attrs .= ' data-pswp-width="' . esc_attr( (string) $width ) . '" data-pswp-height="' . esc_attr( (string) $height ) . '"';
		}

		$content = $img_html;
		if ( preg_match( '/<a\b[^>]*>/i', $m[0] ) ) {
			// If anchor already exists, keep existing content to avoid nesting links.
			return $m[0];
		}

		return $figure_open . '<a ' . $anchor_attrs . '>' . $content . '</a>' . $figure_end;
	};

	$pattern = '/(<figure\b[^>]*class="[^"]*\bwp-block-image\b[^"]*"[^>]*>\s*)(<img\b[^>]*>\s*)(<\/figure>)/i';
	$updated = preg_replace_callback( $pattern, $callback, $block_content );

	return is_string( $updated ) ? $updated : $block_content;
}
add_filter( 'render_block', 'gbm_template_force_gallery_markup_links', 20, 2 );

/**
 * Ensure the wiki post type exposes a public archive for /wiki.
 *
 * @param array  $args      Post type registration arguments.
 * @param string $post_type Post type key.
 * @return array
 */
function gbm_template_enable_wiki_archive( $args, $post_type ) {
	if ( 'wiki' !== $post_type ) {
		return $args;
	}

	$args['has_archive'] = true;
	$args['public']      = true;
	$args['rewrite']     = isset( $args['rewrite'] ) && is_array( $args['rewrite'] )
		? array_merge(
			$args['rewrite'],
			array(
				'slug'       => 'wiki',
				'with_front' => false,
			)
		)
		: array(
			'slug'       => 'wiki',
			'with_front' => false,
		);

	return $args;
}
add_filter( 'register_post_type_args', 'gbm_template_enable_wiki_archive', 10, 2 );

/**
 * Detect the plain /wiki request path.
 *
 * @return bool
 */
function gbm_template_is_wiki_request() {
	$request_uri = isset( $_SERVER['REQUEST_URI'] ) ? wp_parse_url( wp_unslash( $_SERVER['REQUEST_URI'] ), PHP_URL_PATH ) : '';
	$home_path   = wp_parse_url( home_url( '/' ), PHP_URL_PATH );

	$request_uri = trim( (string) $request_uri, '/' );
	$home_path   = trim( (string) $home_path, '/' );

	if ( '' !== $home_path && 0 === strpos( $request_uri, $home_path ) ) {
		$request_uri = trim( substr( $request_uri, strlen( $home_path ) ), '/' );
	}

	return 'wiki' === $request_uri;
}

/**
 * Detect any wiki section request, including single wiki entries.
 *
 * @return bool
 */
function gbm_template_is_wiki_context() {
	if ( is_post_type_archive( 'wiki' ) || is_singular( 'wiki' ) || gbm_template_is_wiki_request() ) {
		return true;
	}

	$request_uri = isset( $_SERVER['REQUEST_URI'] ) ? wp_parse_url( wp_unslash( $_SERVER['REQUEST_URI'] ), PHP_URL_PATH ) : '';
	$home_path   = wp_parse_url( home_url( '/' ), PHP_URL_PATH );

	$request_uri = trim( (string) $request_uri, '/' );
	$home_path   = trim( (string) $home_path, '/' );

	if ( '' !== $home_path && 0 === strpos( $request_uri, $home_path ) ) {
		$request_uri = trim( substr( $request_uri, strlen( $home_path ) ), '/' );
	}

	return 0 === strpos( $request_uri, 'wiki/' );
}

/**
 * Force /wiki to behave like a wiki archive even if the CPT archive is not registered correctly.
 *
 * @param WP_Query $query Main query instance.
 * @return void
 */
function gbm_template_force_wiki_archive_query( $query ) {
	if ( is_admin() || ! $query->is_main_query() || ! gbm_template_is_wiki_request() ) {
		return;
	}

	$query->set( 'post_type', 'wiki' );
	$query->set( 'posts_per_page', 12 );
	$query->set( 'name', '' );
	$query->set( 'pagename', '' );
	$query->set( 'page_id', '' );

	$query->is_home              = false;
	$query->is_page              = false;
	$query->is_singular          = false;
	$query->is_single            = false;
	$query->is_404               = false;
	$query->is_archive           = true;
	$query->is_post_type_archive = true;
}
add_action( 'pre_get_posts', 'gbm_template_force_wiki_archive_query' );

/**
 * Route the forced /wiki request into the custom archive template.
 *
 * @param string $template Template path.
 * @return string
 */
function gbm_template_wiki_archive_template( $template ) {
	if ( gbm_template_is_wiki_request() ) {
		$wiki_template = locate_template( 'archive-wiki.php' );

		if ( $wiki_template ) {
			return $wiki_template;
		}
	}

	return $template;
}
add_filter( 'template_include', 'gbm_template_wiki_archive_template' );

/**
 * Force the wiki navigation item active for the whole /wiki section and prevent the blog item from being highlighted.
 *
 * @param string[]  $classes Menu item classes.
 * @param WP_Post   $item    Menu item object.
 * @return string[]
 */
function gbm_template_fix_wiki_menu_classes( $classes, $item ) {
	if ( ! gbm_template_is_wiki_context() ) {
		return $classes;
	}

	$item_url   = isset( $item->url ) ? wp_parse_url( $item->url, PHP_URL_PATH ) : '';
	$home_path  = wp_parse_url( home_url( '/' ), PHP_URL_PATH );
	$item_url   = trim( (string) $item_url, '/' );
	$home_path  = trim( (string) $home_path, '/' );
	$is_wiki    = false;
	$is_blog    = false;
	$active_set = array(
		'current-menu-item',
		'current_page_item',
		'current-menu-parent',
		'current_page_parent',
		'current-menu-ancestor',
		'current_page_ancestor',
	);

	if ( '' !== $home_path && 0 === strpos( $item_url, $home_path ) ) {
		$item_url = trim( substr( $item_url, strlen( $home_path ) ), '/' );
	}

	$is_wiki = ( 'wiki' === $item_url );
	$is_blog = ( 'informatsiya-o-tennise' === $item_url );

	if ( $is_wiki ) {
		$classes = array_unique( array_merge( $classes, $active_set ) );
	} elseif ( $is_blog ) {
		$classes = array_values( array_diff( $classes, $active_set ) );
	}

	return $classes;
}
add_filter( 'nav_menu_css_class', 'gbm_template_fix_wiki_menu_classes', 20, 2 );

/**
 * Keep aria-current aligned with the corrected wiki menu state.
 *
 * @param array    $atts Menu link attributes.
 * @param WP_Post  $item Menu item object.
 * @return array
 */
function gbm_template_fix_wiki_menu_link_atts( $atts, $item ) {
	if ( ! gbm_template_is_wiki_context() ) {
		return $atts;
	}

	$item_url  = isset( $item->url ) ? wp_parse_url( $item->url, PHP_URL_PATH ) : '';
	$home_path = wp_parse_url( home_url( '/' ), PHP_URL_PATH );

	$item_url  = trim( (string) $item_url, '/' );
	$home_path = trim( (string) $home_path, '/' );

	if ( '' !== $home_path && 0 === strpos( $item_url, $home_path ) ) {
		$item_url = trim( substr( $item_url, strlen( $home_path ) ), '/' );
	}

	if ( 'wiki' === $item_url ) {
		$atts['aria-current'] = 'page';
	} elseif ( 'informatsiya-o-tennise' === $item_url && isset( $atts['aria-current'] ) ) {
		unset( $atts['aria-current'] );
	}

	return $atts;
}
add_filter( 'nav_menu_link_attributes', 'gbm_template_fix_wiki_menu_link_atts', 20, 2 );

/**
 * Disable automatic <p> wrappers in Contact Form 7 markup.
 *
 * @return bool
 */
function gbm_template_disable_cf7_autop() {
	return false;
}
add_filter( 'wpcf7_autop_or_not', 'gbm_template_disable_cf7_autop' );

/**
 * Disable bundled Contact Form 7 stylesheet so only theme styles are used.
 *
 * @return bool
 */
function gbm_template_disable_cf7_css() {
	return false;
}
add_filter( 'wpcf7_load_css', 'gbm_template_disable_cf7_css' );

/**
 * Force-remove bundled Contact Form 7 stylesheet after all plugins enqueue assets.
 *
 * Some optimization layers or plugin hooks can still enqueue the style even when
 * the standard wpcf7_load_css filter returns false.
 *
 * @return void
 */
function gbm_template_force_remove_cf7_css() {
	wp_dequeue_style( 'contact-form-7' );
	wp_deregister_style( 'contact-form-7' );
}
add_action( 'wp_enqueue_scripts', 'gbm_template_force_remove_cf7_css', 9999 );

/**
 * Provide the Yandex Maps API key for the quick contact widget.
 *
 * @return string
 */
function gbm_template_yandex_maps_api_key() {
	return '5e78d23d-00d8-4072-9068-0d8e73689717';
}
add_filter( 'gbm_template_yandex_maps_api_key', 'gbm_template_yandex_maps_api_key' );

/**
 * Implement the Custom Header feature.
 */
require get_template_directory() . '/inc/custom-header.php';

/**
 * Custom template tags for this theme.
 */
require get_template_directory() . '/inc/template-tags.php';

/**
 * Functions which enhance the theme by hooking into WordPress.
 */
require get_template_directory() . '/inc/template-functions.php';

/**
 * Customizer additions.
 */
require get_template_directory() . '/inc/customizer.php';

/**
 * Load Jetpack compatibility file.
 */
if ( defined( 'JETPACK__VERSION' ) ) {
	require get_template_directory() . '/inc/jetpack.php';
}







