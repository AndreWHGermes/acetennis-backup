<?php
/**
 * Gutenberg/editor integrations for the theme.
 *
 * @package gbm-template
 */

function gbm_template_get_color_palette() {
	$palette = array(
		array( 'name' => __( 'White', 'gbm-template' ), 'slug' => 'white', 'color' => 'var(--white)' ),
		array( 'name' => __( 'Black', 'gbm-template' ), 'slug' => 'black', 'color' => 'var(--black)' ),
	);
	$core = array(
		'brand'   => __( 'Brand', 'gbm-template' ),
		'brand-lighter' => __( 'Brand Lighter', 'gbm-template' ),
		'brand-light' => __( 'Brand Light', 'gbm-template' ),
		'brand-dark'  => __( 'Brand Dark', 'gbm-template' ),
		'brand-darker' => __( 'Brand Darker', 'gbm-template' ),
		'accent'  => __( 'Accent', 'gbm-template' ),
		'accent-lighter' => __( 'Accent Lighter', 'gbm-template' ),
		'accent-light' => __( 'Accent Light', 'gbm-template' ),
		'accent-dark'  => __( 'Accent Dark', 'gbm-template' ),
		'accent-darker' => __( 'Accent Darker', 'gbm-template' ),
		'neutral' => __( 'Neutral', 'gbm-template' ),
		'neutral-lighter' => __( 'Neutral Lighter', 'gbm-template' ),
		'neutral-light' => __( 'Neutral Light', 'gbm-template' ),
		'neutral-dark'  => __( 'Neutral Dark', 'gbm-template' ),
		'neutral-darker' => __( 'Neutral Darker', 'gbm-template' ),
		'success' => __( 'Success', 'gbm-template' ),
		'info'    => __( 'Info', 'gbm-template' ),
		'warning' => __( 'Warning', 'gbm-template' ),
		'danger'  => __( 'Danger', 'gbm-template' ),
	);
	foreach ( $core as $slug => $label ) {
		$palette[] = array( 'name' => $label, 'slug' => $slug, 'color' => 'var(--' . $slug . ')' );
	}
	foreach ( gbm_template_get_custom_colors() as $row ) {
		$palette[] = array( 'name' => $row['name'], 'slug' => $row['slug'], 'color' => 'var(--' . $row['slug'] . ')' );
	}
	return $palette;
}
function gbm_template_get_gradient_presets() {
	return array(
		array( 'name' => __( 'Accent to Base', 'gbm-template' ), 'gradient' => 'linear-gradient(180deg, var(--accent-light) 0%, var(--brand) 100%)', 'slug' => 'accent-base' ),
		array( 'name' => __( 'Surface to Base', 'gbm-template' ), 'gradient' => 'linear-gradient(180deg, var(--neutral) 0%, var(--brand-darker) 100%)', 'slug' => 'surface-base' ),
		array( 'name' => __( 'Accent Soft', 'gbm-template' ), 'gradient' => 'linear-gradient(180deg, var(--accent-lighter) 0%, var(--accent) 100%)', 'slug' => 'accent-soft' ),
	);
}

function gbm_template_get_palette_css() {
	$palette = gbm_template_get_color_palette();
	$css     = ":root {\n";
	foreach ( $palette as $color ) {
		$slug = sanitize_title( $color['slug'] );
		$val  = trim( (string) $color['color'] );
		$css .= sprintf( "\t--acet-color-%s: %s;\n", $slug, $val );
	}
	$css .= "}\n";
	foreach ( $palette as $color ) {
		$slug = sanitize_title( $color['slug'] );
		$val  = trim( (string) $color['color'] );
		$css .= sprintf( ".has-%1\$s-color { color: %2\$s !important; }\n", $slug, $val );
		$css .= sprintf( ".has-%1\$s-background-color { background-color: %2\$s !important; }\n", $slug, $val );
		$css .= sprintf( ".has-%1\$s-border-color { border-color: %2\$s !important; }\n", $slug, $val );
	}
	return $css;
}

function gbm_template_get_shared_block_styles() {
	return array(
		'gbm-template-block-hero'       => '/css/blocks/hero.css',
		'gbm-template-block-trust'      => '/css/blocks/trust.css',
		'gbm-template-block-services'   => '/css/blocks/services.css',
		'gbm-template-block-tables'     => '/css/blocks/tables.css',
		'gbm-template-block-media'      => '/css/blocks/media-text.css',
		'gbm-template-block-reviews'    => '/css/blocks/reviews.css',
		'gbm-template-block-faq'        => '/css/blocks/faq.css',
		'gbm-template-block-details'    => '/css/blocks/details.css',
		'gbm-template-block-steps-list' => '/css/blocks/steps-list.css',
	);
}

function gbm_template_block_assets() {
	$theme_dir      = get_template_directory();
	$theme_uri      = get_template_directory_uri();
	$tokens_css_ver = file_exists( $theme_dir . '/css/tokens.css' ) ? filemtime( $theme_dir . '/css/tokens.css' ) : _S_VERSION;
	$theme_css_ver  = file_exists( $theme_dir . '/css/gutenberg-styles.css' ) ? filemtime( $theme_dir . '/css/gutenberg-styles.css' ) : _S_VERSION;
	if ( ! is_admin() ) {
		return;
	}
	$font_url = gbm_template_get_selected_google_fonts_url();
	if ( '' !== $font_url ) {
		wp_enqueue_style( 'gbm-template-fonts-editor', $font_url, array(), null );
	}
	wp_enqueue_style( 'gbm-template-tokens-editor', $theme_uri . '/css/tokens.css', array(), $tokens_css_ver );
	wp_enqueue_style( 'gbm-template-gutenberg-styles-editor', $theme_uri . '/css/gutenberg-styles.css', array( 'gbm-template-tokens-editor' ), $theme_css_ver );
	$font_stacks = gbm_template_get_selected_font_css_stacks();
	$font_css    = ':root{--header-font-family:' . $font_stacks['header'] . ';--content-text-font-family:' . $font_stacks['content'] . ';}';
	wp_add_inline_style( 'gbm-template-tokens-editor', $font_css );
	wp_add_inline_style( 'gbm-template-tokens-editor', gbm_template_get_typography_css_overrides() );
	wp_add_inline_style( 'gbm-template-tokens-editor', gbm_template_get_customizer_color_css_overrides() );
	wp_add_inline_style( 'gbm-template-tokens-editor', gbm_template_get_customizer_token_css_overrides() );
	wp_add_inline_style( 'gbm-template-gutenberg-styles-editor', gbm_template_get_palette_css() );
	foreach ( gbm_template_get_shared_block_styles() as $handle => $relative_path ) {
		$file_path = $theme_dir . $relative_path;
		$file_uri  = $theme_uri . $relative_path;
		$version   = file_exists( $file_path ) ? filemtime( $file_path ) : _S_VERSION;
		wp_enqueue_style( $handle . '-editor', $file_uri, array( 'gbm-template-gutenberg-styles-editor' ), $version );
	}
}
add_action( 'enqueue_block_assets', 'gbm_template_block_assets' );

function gbm_template_editor_assets() {
	$theme_dir      = get_template_directory();
	$theme_uri      = get_template_directory_uri();
	$editor_css_ver = file_exists( $theme_dir . '/css/gutenberg-editor.css' ) ? filemtime( $theme_dir . '/css/gutenberg-editor.css' ) : _S_VERSION;
	wp_enqueue_style( 'gbm-template-gutenberg-editor-only', $theme_uri . '/css/gutenberg-editor.css', array( 'gbm-template-gutenberg-styles-editor' ), $editor_css_ver );
}
add_action( 'enqueue_block_editor_assets', 'gbm_template_editor_assets' );

function gbm_template_register_block_styles() {
	if ( ! function_exists( 'register_block_style' ) ) {
		return;
	}
	register_block_style( 'core/button', array( 'name' => 'text-brand', 'label' => __( 'Text Brand', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'fill-accent', 'label' => __( 'Fill Accent', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'outline-accent', 'label' => __( 'Outline Accent', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'text-accent', 'label' => __( 'Text Accent', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'fill-white', 'label' => __( 'Fill White', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'outline-white', 'label' => __( 'Outline White', 'gbm-template' ), 'style_handle' => 'gbm-template-gutenberg-styles' ) );
}
add_action( 'init', 'gbm_template_register_block_styles' );


