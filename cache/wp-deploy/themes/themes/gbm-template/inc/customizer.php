<?php
/**
 * gbm-template Theme Customizer
 *
 * @package gbm-template
 */

if ( class_exists( 'WP_Customize_Control' ) && ! class_exists( 'GBM_Template_Customize_Heading_Control' ) ) {
	class GBM_Template_Customize_Heading_Control extends WP_Customize_Control {
		public $type = 'gbm-template-heading';

		public function render_content() {
			if ( empty( $this->label ) ) {
				return;
			}
			echo '<strong class="gbm-template-control-heading">' . esc_html( $this->label ) . '</strong>';
		}
	}
}

function gbm_template_customize_register( $wp_customize ) {
	$wp_customize->get_setting( 'blogname' )->transport         = 'postMessage';
	$wp_customize->get_setting( 'blogdescription' )->transport  = 'postMessage';
	$wp_customize->get_setting( 'header_textcolor' )->transport = 'postMessage';

	if ( isset( $wp_customize->selective_refresh ) ) {
		$wp_customize->selective_refresh->add_partial(
			'blogname',
			array(
				'selector'        => '.site-title a',
				'render_callback' => 'gbm_template_customize_partial_blogname',
			)
		);
		$wp_customize->selective_refresh->add_partial(
			'blogdescription',
			array(
				'selector'        => '.site-description',
				'render_callback' => 'gbm_template_customize_partial_blogdescription',
			)
		);
	}

	$font_choices_raw = gbm_template_get_font_choices();
	$font_choices     = array();
	foreach ( $font_choices_raw as $key => $data ) {
		$font_choices[ $key ] = $data['label'];
	}

	$fallback_choices = array(
		'arial'     => 'Arial',
		'verdana'   => 'Verdana',
		'tahoma'    => 'Tahoma',
		'georgia'   => 'Georgia',
		'trebuchet' => 'Trebuchet MS',
		'system'    => 'System (Verdana/Tahoma/Arial)',
	);

	$weight_choices    = array( '300' => '300', '400' => '400', '500' => '500', '600' => '600', '700' => '700', '800' => '800', '900' => '900' );
	$style_choices     = array( 'normal' => 'normal', 'italic' => 'italic' );
	$transform_choices = array( 'none' => 'normal', 'uppercase' => 'UPPERCASE', 'lowercase' => 'lowercase', 'capitalize' => 'Capitalize' );

	$wp_customize->add_section( 'gbm_template_typography_headings', array( 'title' => 'Typography: Headings', 'priority' => 35 ) );
	$wp_customize->add_setting( 'gbm_template_header_font', array( 'default' => 'manrope', 'sanitize_callback' => 'gbm_template_sanitize_font_choice', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_font', array( 'label' => 'Primary heading font', 'section' => 'gbm_template_typography_headings', 'type' => 'select', 'choices' => $font_choices ) );
	$wp_customize->add_setting( 'gbm_template_header_font_fallback', array( 'default' => 'system', 'sanitize_callback' => 'gbm_template_sanitize_font_fallback_choice', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_font_fallback', array( 'label' => 'Heading fallback font', 'section' => 'gbm_template_typography_headings', 'type' => 'select', 'choices' => $fallback_choices ) );
	$wp_customize->add_setting( 'gbm_template_header_font_weight', array( 'default' => '800', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_font_weight', array( 'label' => 'Heading weight', 'section' => 'gbm_template_typography_headings', 'type' => 'select', 'choices' => $weight_choices ) );
	$wp_customize->add_setting( 'gbm_template_header_font_style', array( 'default' => 'normal', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_font_style', array( 'label' => 'Heading style', 'section' => 'gbm_template_typography_headings', 'type' => 'select', 'choices' => $style_choices ) );
	$wp_customize->add_setting( 'gbm_template_header_text_transform', array( 'default' => 'none', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_text_transform', array( 'label' => 'Heading text transform', 'section' => 'gbm_template_typography_headings', 'type' => 'select', 'choices' => $transform_choices ) );
	$wp_customize->add_setting( 'gbm_template_header_line_height', array( 'default' => '1.2', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_line_height', array( 'label' => 'Heading line-height', 'section' => 'gbm_template_typography_headings', 'type' => 'text' ) );
	$wp_customize->add_setting( 'gbm_template_header_letter_spacing', array( 'default' => '0', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_header_letter_spacing', array( 'label' => 'Heading letter-spacing', 'section' => 'gbm_template_typography_headings', 'type' => 'text' ) );

	$wp_customize->add_section( 'gbm_template_typography_body', array( 'title' => 'Typography: Body text', 'priority' => 36 ) );
	$wp_customize->add_setting( 'gbm_template_content_font', array( 'default' => 'manrope', 'sanitize_callback' => 'gbm_template_sanitize_font_choice', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_content_font', array( 'label' => 'Primary body font', 'section' => 'gbm_template_typography_body', 'type' => 'select', 'choices' => $font_choices ) );
	$wp_customize->add_setting( 'gbm_template_content_font_fallback', array( 'default' => 'system', 'sanitize_callback' => 'gbm_template_sanitize_font_fallback_choice', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_content_font_fallback', array( 'label' => 'Body fallback font', 'section' => 'gbm_template_typography_body', 'type' => 'select', 'choices' => $fallback_choices ) );
	$wp_customize->add_setting( 'gbm_template_content_font_weight', array( 'default' => '400', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_content_font_weight', array( 'label' => 'Body weight', 'section' => 'gbm_template_typography_body', 'type' => 'select', 'choices' => $weight_choices ) );
	$wp_customize->add_setting( 'gbm_template_content_font_style', array( 'default' => 'normal', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_content_font_style', array( 'label' => 'Body style', 'section' => 'gbm_template_typography_body', 'type' => 'select', 'choices' => $style_choices ) );

	$wp_customize->add_section( 'gbm_template_colors_full', array( 'title' => 'Theme colors', 'priority' => 38 ) );
	$wp_customize->add_setting( 'gbm_template_color_heading_base', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control( new GBM_Template_Customize_Heading_Control( $wp_customize, 'gbm_template_color_heading_base', array( 'label' => 'Core colors', 'section' => 'gbm_template_colors_full' ) ) );
	$default_seeds = gbm_template_get_default_color_seeds();
	$core_colors = array(
		'brand' => 'Brand',
		'brand-lighter' => 'Brand Lighter',
		'brand-light' => 'Brand Light',
		'brand-dark' => 'Brand Dark',
		'brand-darker' => 'Brand Darker',
		'accent' => 'Accent',
		'accent-lighter' => 'Accent Lighter',
		'accent-light' => 'Accent Light',
		'accent-dark' => 'Accent Dark',
		'accent-darker' => 'Accent Darker',
		'neutral' => 'Neutral',
		'neutral-lighter' => 'Neutral Lighter',
		'neutral-light' => 'Neutral Light',
		'neutral-dark' => 'Neutral Dark',
		'neutral-darker' => 'Neutral Darker',
		'success' => 'Success',
		'info' => 'Info',
		'warning' => 'Warning',
		'danger' => 'Danger',
	);
	foreach ( $core_colors as $slug => $label ) {
		$default_color = isset( $default_seeds[ $slug ] ) ? $default_seeds[ $slug ] : '#000000';
		$wp_customize->add_setting( 'gbm_template_color_seed_' . $slug, array( 'default' => $default_color, 'sanitize_callback' => 'sanitize_hex_color', 'transport' => 'refresh' ) );
		$wp_customize->add_control( new WP_Customize_Color_Control( $wp_customize, 'gbm_template_color_seed_' . $slug, array( 'label' => $label, 'section' => 'gbm_template_colors_full' ) ) );
	}
	$wp_customize->add_setting( 'gbm_template_core_colors_editor', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control(
		'gbm_template_core_colors_editor',
		array(
			'type'        => 'hidden',
			'section'     => 'gbm_template_colors_full',
			'description' => '<div id="gbm-template-core-colors-editor"></div>',
		)
	);

	$wp_customize->add_setting( 'gbm_template_color_heading_system', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control( new GBM_Template_Customize_Heading_Control( $wp_customize, 'gbm_template_color_heading_system', array( 'label' => 'Additional Colors', 'section' => 'gbm_template_colors_full' ) ) );
	$wp_customize->add_setting( 'gbm_template_custom_colors', array( 'default' => '[]', 'sanitize_callback' => 'sanitize_textarea_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_custom_colors', array( 'type' => 'hidden', 'section' => 'gbm_template_colors_full' ) );
	$wp_customize->add_setting( 'gbm_template_palette_generate_button', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control(
		'gbm_template_palette_generate_button',
		array(
			'type'        => 'hidden',
			'section'     => 'gbm_template_colors_full',
			'description' => '<div id="gbm-template-custom-colors-editor"></div>',
		)
	);

	$wp_customize->add_section( 'gbm_template_tokens_all', array( 'title' => 'Design tokens', 'priority' => 39 ) );
	$tokens_defaults = gbm_template_get_tokens_css_variables();
	$card_radius_default = '2';
	$card_shadow_default = isset( $tokens_defaults['content-card-shadow'] ) ? $tokens_defaults['content-card-shadow'] : '0 18px 42px rgba(17, 24, 39, 0.08)';
	$wp_customize->add_setting( 'gbm_template_tokens_heading_cards', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control( new GBM_Template_Customize_Heading_Control( $wp_customize, 'gbm_template_tokens_heading_cards', array( 'label' => 'Card settings', 'section' => 'gbm_template_tokens_all' ) ) );
	$wp_customize->add_setting( 'gbm_template_token_content_card_radius', array( 'default' => $card_radius_default, 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control(
		'gbm_template_token_content_card_radius',
		array(
			'label'       => '--content-card-radius (px)',
			'description' => 'Range: 0-50px',
			'section'     => 'gbm_template_tokens_all',
			'type'        => 'range',
			'input_attrs' => array(
				'min'  => 0,
				'max'  => 50,
				'step' => 1,
			),
		)
	);
	$wp_customize->add_setting( 'gbm_template_token_content_card_shadow', array( 'default' => $card_shadow_default, 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
	$wp_customize->add_control( 'gbm_template_token_content_card_shadow', array( 'label' => '--content-card-shadow', 'section' => 'gbm_template_tokens_all', 'type' => 'text' ) );

	$wp_customize->add_setting( 'gbm_template_tokens_heading_spacing', array( 'sanitize_callback' => '__return_empty_string' ) );
	$wp_customize->add_control( new GBM_Template_Customize_Heading_Control( $wp_customize, 'gbm_template_tokens_heading_spacing', array( 'label' => 'Block and spacing tokens', 'section' => 'gbm_template_tokens_all' ) ) );
	$allowed_tokens  = array(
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
	);
	foreach ( $allowed_tokens as $token_name ) {
		$setting_id    = 'gbm_template_token_' . sanitize_key( str_replace( '-', '_', $token_name ) );
		$default_value = isset( $tokens_defaults[ $token_name ] ) ? $tokens_defaults[ $token_name ] : '';
		$wp_customize->add_setting( $setting_id, array( 'default' => '', 'sanitize_callback' => 'sanitize_text_field', 'transport' => 'refresh' ) );
		$wp_customize->add_control( $setting_id, array( 'label' => '--' . $token_name, 'description' => '' !== $default_value ? 'Default: ' . $default_value : '', 'section' => 'gbm_template_tokens_all', 'type' => 'text' ) );
	}

	$wp_customize->add_section( 'gbm_template_menu_colors', array( 'title' => 'Main menu colors', 'priority' => 40 ) );
	$zen_color_choices = gbm_template_get_zen_color_choices();
	$menu_color_tokens = array(
		'site-header-bg'                  => 'Header background (desktop)',
		'site-header-bg-mobile'           => 'Header background (mobile)',
		'main-bg'                         => 'Dropdown background (all levels)',
		'oc-panel-bg'                     => 'Off-canvas panel background',
		'offcanvas-backdrop-bg'           => 'Off-canvas backdrop background',
		'site-header-link-color'          => 'Main link color',
		'site-header-link-active-color'   => 'Main active link color',
		'site-header-active-line-bg'      => 'Active line color',
		'site-header-dropdown-link-color' => 'Dropdown link color',
		'site-header-dropdown-link-hover-color' => 'Dropdown hover text color',
		'site-header-dropdown-link-hover-bg'    => 'Dropdown hover background',
		'site-header-dropdown-dot-color'  => 'Parent marker dots color',
	);
	foreach ( $menu_color_tokens as $token_name => $label ) {
		$base_id = 'gbm_template_token_' . sanitize_key( str_replace( '-', '_', $token_name ) );
		$wp_customize->add_setting( $base_id . '_token', array( 'default' => '', 'sanitize_callback' => 'sanitize_key', 'transport' => 'refresh' ) );
		$wp_customize->add_control( $base_id . '_token', array( 'label' => $label . ' (Zen color)', 'section' => 'gbm_template_menu_colors', 'type' => 'select', 'choices' => $zen_color_choices ) );
		$wp_customize->add_setting( $base_id . '_opacity', array( 'default' => 100, 'sanitize_callback' => 'absint', 'transport' => 'refresh' ) );
		$wp_customize->add_control( $base_id . '_opacity', array( 'label' => $label . ' opacity (%)', 'section' => 'gbm_template_menu_colors', 'type' => 'range', 'input_attrs' => array( 'min' => 0, 'max' => 100, 'step' => 1 ) ) );
	}

	$wp_customize->add_section( 'gbm_template_button_colors', array( 'title' => 'Button colors', 'priority' => 41 ) );
	$button_color_tokens = array(
		'button-primary-bg'           => 'Primary background',
		'button-primary-text'         => 'Primary text',
		'button-primary-bg-hover'     => 'Primary hover background',
		'button-outline-text'         => 'Outline text',
		'button-outline-border'       => 'Outline border',
		'button-outline-bg'           => 'Outline background',
		'button-outline-text-hover'   => 'Outline hover text',
		'button-outline-border-hover' => 'Outline hover border',
		'button-outline-bg-hover'     => 'Outline hover background',
		'base-button-bg'              => 'Base button background',
		'base-button-text'            => 'Base button text',
		'base-button-border'          => 'Base button border',
	);
	foreach ( $button_color_tokens as $token_name => $label ) {
		$base_id = 'gbm_template_token_' . sanitize_key( str_replace( '-', '_', $token_name ) );
		$wp_customize->add_setting( $base_id . '_token', array( 'default' => '', 'sanitize_callback' => 'sanitize_key', 'transport' => 'refresh' ) );
		$wp_customize->add_control( $base_id . '_token', array( 'label' => $label . ' (Zen color)', 'section' => 'gbm_template_button_colors', 'type' => 'select', 'choices' => $zen_color_choices ) );
		$wp_customize->add_setting( $base_id . '_opacity', array( 'default' => 100, 'sanitize_callback' => 'absint', 'transport' => 'refresh' ) );
		$wp_customize->add_control( $base_id . '_opacity', array( 'label' => $label . ' opacity (%)', 'section' => 'gbm_template_button_colors', 'type' => 'range', 'input_attrs' => array( 'min' => 0, 'max' => 100, 'step' => 1 ) ) );
	}
		}
add_action( 'customize_register', 'gbm_template_customize_register' );

function gbm_template_get_zen_color_choices() {
	$choices = array( '' => 'Theme default' );
	$hex_map = gbm_template_get_zen_color_hex_map();
	foreach ( gbm_template_get_color_palette() as $item ) {
		if ( empty( $item['slug'] ) || empty( $item['name'] ) ) {
			continue;
		}
		$slug  = sanitize_key( (string) $item['slug'] );
		$label = wp_strip_all_tags( (string) $item['name'] );
		$hex   = isset( $hex_map[ $slug ] ) ? $hex_map[ $slug ] : '';
		$choices[ $slug ] = $hex ? ( $label . ' — ' . $hex ) : $label;
	}
	return $choices;
}

function gbm_template_get_zen_color_hex_map() {
	$map = array();
	foreach ( gbm_template_get_color_palette() as $item ) {
		if ( empty( $item['slug'] ) ) {
			continue;
		}
		$slug  = sanitize_key( (string) $item['slug'] );
		$color = isset( $item['color'] ) ? (string) $item['color'] : '';
		$hex   = '';
		if ( preg_match( '/var\\(--([a-z0-9-]+)\\)/i', $color, $m ) ) {
			$token = sanitize_key( $m[1] );
			$hex   = gbm_template_get_resolved_color_token( $token );
			if ( empty( $hex ) ) {
				foreach ( gbm_template_get_custom_colors() as $row ) {
					if ( $row['slug'] === $token ) {
						$hex = $row['color'];
						break;
					}
				}
			}
		} else {
			$hex = sanitize_hex_color( $color );
		}
		if ( ! empty( $hex ) ) {
			$map[ $slug ] = $hex;
		}
	}
	return $map;
}

function gbm_template_sanitize_font_choice( $value ) { $choices = gbm_template_get_font_choices(); return isset( $choices[ $value ] ) ? $value : 'manrope'; }
function gbm_template_sanitize_font_fallback_choice( $value ) { $choices = gbm_template_get_font_fallback_choices(); return isset( $choices[ $value ] ) ? $value : 'system'; }
function gbm_template_customize_partial_blogname() { bloginfo( 'name' ); }
function gbm_template_customize_partial_blogdescription() { bloginfo( 'description' ); }
function gbm_template_customize_preview_js() { wp_enqueue_script( 'gbm-template-customizer', get_template_directory_uri() . '/js/customizer.js', array( 'customize-preview' ), _S_VERSION, true ); }
add_action( 'customize_preview_init', 'gbm_template_customize_preview_js' );

function gbm_template_customize_controls_js() {
	wp_enqueue_script( 'gbm-template-customizer-controls', get_template_directory_uri() . '/js/customizer.js', array( 'jquery', 'customize-controls' ), _S_VERSION, true );
	wp_enqueue_style( 'gbm-template-customizer-controls-style', get_template_directory_uri() . '/css/customizer-controls.css', array(), _S_VERSION );
		wp_localize_script(
			'gbm-template-customizer-controls',
			'gbmTemplateCustomizerData',
			array(
				'ajaxUrl' => admin_url( 'admin-ajax.php' ),
				'nonce'   => wp_create_nonce( 'gbm_template_generate_palette' ),
				'zenColorHexMap' => gbm_template_get_zen_color_hex_map(),
			)
		);
}
add_action( 'customize_controls_enqueue_scripts', 'gbm_template_customize_controls_js' );
