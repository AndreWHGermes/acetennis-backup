<?php
/**
 * Register custom Gutenberg blocks.
 *
 * @package gbm-template
 */

/**
 * Helper: build CSS class string from card block attributes.
 *
 * @param array $attrs Block attributes.
 * @return string
 */
function gbm_template_card_get_classnames( $attrs ) {
	$classes = array( 'wp-block-gbm-template-card' );

	if ( ! empty( $attrs['variant'] ) && 'default' !== $attrs['variant'] ) {
		$classes[] = sanitize_html_class( $attrs['variant'] );
	}

	// Additional CSS class from the editor.
	if ( ! empty( $attrs['className'] ) ) {
		$extra = explode( ' ', $attrs['className'] );
		foreach ( $extra as $c ) {
			$c = trim( $c );
			if ( '' !== $c ) {
				$classes[] = sanitize_html_class( $c );
			}
		}
	}

	return implode( ' ', $classes );
}

/**
 * Get the path to a block's render.php file.
 *
 * @param string $block_name Block name (e.g. 'card').
 * @return string Full path.
 */
function gbm_template_block_path( $block_name ) {
	return get_template_directory() . '/blocks/' . $block_name . '/block.json';
}

/**
 * Register the editor script for the card block with proper dependencies.
 */
function gbm_template_register_card_block_editor_script() {
	$script_path = get_template_directory() . '/blocks/card/index.js';
	$script_uri  = get_template_directory_uri() . '/blocks/card/index.js';
	$version     = file_exists( $script_path ) ? filemtime( $script_path ) : '1.0.0';

	wp_register_script(
		'gbm-template-card-editor-script',
		$script_uri,
		array(
			'wp-blocks',
			'wp-element',
			'wp-block-editor',
			'wp-components',
			'wp-i18n',
			'wp-data',
		),
		$version,
		true
	);
}
add_action( 'init', 'gbm_template_register_card_block_editor_script', 5 );

/**
 * Register all custom blocks found in /blocks/.
 */
function gbm_template_register_blocks() {
	$blocks_dir = get_template_directory() . '/blocks/';
	if ( ! is_dir( $blocks_dir ) ) {
		return;
	}

	$block_dirs = glob( $blocks_dir . '*', GLOB_ONLYDIR );
	if ( empty( $block_dirs ) ) {
		return;
	}

	foreach ( $block_dirs as $dir ) {
		$block_json = $dir . '/block.json';
		if ( ! file_exists( $block_json ) ) {
			continue;
		}

		register_block_type( $block_json );
	}

	// Make sure the card block uses our manually registered script.
	// We need to re-apply the editor script handle after block registration.
	$card_block_type = \WP_Block_Type_Registry::get_instance()->get_registered( 'gbm-template/card' );
	if ( $card_block_type ) {
		$card_block_type->editor_script = 'gbm-template-card-editor-script';
	}
}
add_action( 'init', 'gbm_template_register_blocks', 20 );
