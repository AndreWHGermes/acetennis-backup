<?php
/**
 * Gutenberg/editor integrations for the theme.
 *
 * @package gblocks
 */

function gblocks_get_color_palette() {
	$palette = array(
		array( 'name' => __( 'White', 'gblocks' ), 'slug' => 'white', 'color' => 'var(--white)' ),
		array( 'name' => __( 'Black', 'gblocks' ), 'slug' => 'black', 'color' => 'var(--black)' ),
	);
	$core = array(
		'brand'   => __( 'Brand', 'gblocks' ),
		'brand-lighter' => __( 'Brand Lighter', 'gblocks' ),
		'brand-light' => __( 'Brand Light', 'gblocks' ),
		'brand-dark'  => __( 'Brand Dark', 'gblocks' ),
		'brand-darker' => __( 'Brand Darker', 'gblocks' ),
		'accent'  => __( 'Accent', 'gblocks' ),
		'accent-lighter' => __( 'Accent Lighter', 'gblocks' ),
		'accent-light' => __( 'Accent Light', 'gblocks' ),
		'accent-dark'  => __( 'Accent Dark', 'gblocks' ),
		'accent-darker' => __( 'Accent Darker', 'gblocks' ),
		'neutral' => __( 'Neutral', 'gblocks' ),
		'neutral-lighter' => __( 'Neutral Lighter', 'gblocks' ),
		'neutral-light' => __( 'Neutral Light', 'gblocks' ),
		'neutral-dark'  => __( 'Neutral Dark', 'gblocks' ),
		'neutral-darker' => __( 'Neutral Darker', 'gblocks' ),
		'success' => __( 'Success', 'gblocks' ),
		'info'    => __( 'Info', 'gblocks' ),
		'warning' => __( 'Warning', 'gblocks' ),
		'danger'  => __( 'Danger', 'gblocks' ),
	);
	foreach ( $core as $slug => $label ) {
		$palette[] = array( 'name' => $label, 'slug' => $slug, 'color' => 'var(--' . $slug . ')' );
	}
	foreach ( gblocks_get_custom_colors() as $row ) {
		$palette[] = array( 'name' => $row['name'], 'slug' => $row['slug'], 'color' => 'var(--' . $row['slug'] . ')' );
	}
	return $palette;
}
function gblocks_get_gradient_presets() {
	return array(
		array( 'name' => __( 'Accent to Base', 'gblocks' ), 'gradient' => 'linear-gradient(180deg, var(--accent-light) 0%, var(--brand) 100%)', 'slug' => 'accent-base' ),
		array( 'name' => __( 'Surface to Base', 'gblocks' ), 'gradient' => 'linear-gradient(180deg, var(--neutral) 0%, var(--brand-darker) 100%)', 'slug' => 'surface-base' ),
		array( 'name' => __( 'Accent Soft', 'gblocks' ), 'gradient' => 'linear-gradient(180deg, var(--accent-lighter) 0%, var(--accent) 100%)', 'slug' => 'accent-soft' ),
	);
}

function gblocks_get_palette_css() {
	$palette = gblocks_get_color_palette();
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

function gblocks_get_shared_block_styles() {
	return array(
		'gblocks-block-hero'       => '/css/blocks/hero.css',
		'gblocks-block-trust'      => '/css/blocks/trust.css',
		'gblocks-block-services'   => '/css/blocks/services.css',
		'gblocks-block-tables'     => '/css/blocks/tables.css',
		'gblocks-block-media'      => '/css/blocks/media-text.css',
		'gblocks-block-reviews'    => '/css/blocks/reviews.css',
		'gblocks-block-faq'        => '/css/blocks/faq.css',
		'gblocks-block-details'    => '/css/blocks/details.css',
		'gblocks-block-steps-list' => '/css/blocks/steps-list.css',
	);
}

function gblocks_block_assets() {
	$theme_dir      = get_template_directory();
	$theme_uri      = get_template_directory_uri();
	$tokens_css_ver = file_exists( $theme_dir . '/css/tokens.css' ) ? filemtime( $theme_dir . '/css/tokens.css' ) : _S_VERSION;
	$theme_css_ver  = file_exists( $theme_dir . '/css/gutenberg-styles.css' ) ? filemtime( $theme_dir . '/css/gutenberg-styles.css' ) : _S_VERSION;
	if ( ! is_admin() ) {
		return;
	}
	$font_url = gblocks_get_selected_google_fonts_url();
	if ( '' !== $font_url ) {
		wp_enqueue_style( 'gblocks-fonts-editor', $font_url, array(), null );
	}
	wp_enqueue_style( 'gblocks-tokens-editor', $theme_uri . '/css/tokens.css', array(), $tokens_css_ver );
	wp_enqueue_style( 'gblocks-gutenberg-styles-editor', $theme_uri . '/css/gutenberg-styles.css', array( 'gblocks-tokens-editor' ), $theme_css_ver );
	$font_stacks = gblocks_get_selected_font_css_stacks();
	$font_css    = ':root{--header-font-family:' . $font_stacks['header'] . ';--content-text-font-family:' . $font_stacks['content'] . ';}';
	wp_add_inline_style( 'gblocks-tokens-editor', $font_css );
	wp_add_inline_style( 'gblocks-tokens-editor', gblocks_get_typography_css_overrides() );
	wp_add_inline_style( 'gblocks-tokens-editor', gblocks_get_customizer_color_css_overrides() );
	wp_add_inline_style( 'gblocks-tokens-editor', gblocks_get_customizer_token_css_overrides() );
	wp_add_inline_style( 'gblocks-gutenberg-styles-editor', gblocks_get_palette_css() );
	foreach ( gblocks_get_shared_block_styles() as $handle => $relative_path ) {
		$file_path = $theme_dir . $relative_path;
		$file_uri  = $theme_uri . $relative_path;
		$version   = file_exists( $file_path ) ? filemtime( $file_path ) : _S_VERSION;
		wp_enqueue_style( $handle . '-editor', $file_uri, array( 'gblocks-gutenberg-styles-editor' ), $version );
	}
}
add_action( 'enqueue_block_assets', 'gblocks_block_assets' );

function gblocks_editor_assets() {
	$theme_dir      = get_template_directory();
	$theme_uri      = get_template_directory_uri();
	$editor_css_ver = file_exists( $theme_dir . '/css/gutenberg-editor.css' ) ? filemtime( $theme_dir . '/css/gutenberg-editor.css' ) : _S_VERSION;
	wp_enqueue_style( 'gblocks-gutenberg-editor-only', $theme_uri . '/css/gutenberg-editor.css', array( 'gblocks-gutenberg-styles-editor' ), $editor_css_ver );
}
add_action( 'enqueue_block_editor_assets', 'gblocks_editor_assets' );

function gblocks_register_block_styles() {
	if ( ! function_exists( 'register_block_style' ) ) {
		return;
	}
	register_block_style( 'core/button', array( 'name' => 'text-brand', 'label' => __( 'Text Brand', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'fill-accent', 'label' => __( 'Fill Accent', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'outline-accent', 'label' => __( 'Outline Accent', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'text-accent', 'label' => __( 'Text Accent', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'fill-white', 'label' => __( 'Fill White', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
	register_block_style( 'core/button', array( 'name' => 'outline-white', 'label' => __( 'Outline White', 'gblocks' ), 'style_handle' => 'gblocks-gutenberg-styles' ) );
}
add_action( 'init', 'gblocks_register_block_styles' );


