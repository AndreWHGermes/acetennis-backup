<?php
/**
 * Card block render template.
 *
 * @package gbm-template
 *
 * @var array    $attributes Block attributes.
 * @var string   $content    Inner blocks HTML (pre-rendered by WordPress).
 * @var WP_Block $block      Block instance.
 */

$wrapper_attributes = get_block_wrapper_attributes( array(
	'class' => gbm_template_card_get_classnames( $attributes ?? array() ),
) );

// Background image styles.
$bg_styles = '';
$overlay_styles = '';

if ( ! empty( $attributes['bgImageUrl'] ) ) {
	$bg_styles .= 'background-image: url(' . esc_url( $attributes['bgImageUrl'] ) . ');';
	$bg_styles .= 'background-size: cover;';
	$bg_styles .= 'background-repeat: no-repeat;';
	$bg_styles .= 'background-position: center;';

	if ( ! empty( $attributes['bgImageFixed'] ) ) {
		$bg_styles .= 'background-attachment: fixed;';
	}
}

if ( ! empty( $attributes['bgImageUrl'] ) && ! empty( $attributes['bgImageOverlay'] ) && ! empty( $attributes['bgImageOverlayColor'] ) ) {
	$opacity = isset( $attributes['bgImageOverlayOpacity'] ) ? intval( $attributes['bgImageOverlayOpacity'] ) / 100 : 0.4;
	$overlay_styles .= 'background-color: ' . sanitize_hex_color( $attributes['bgImageOverlayColor'] ) . ';';
	$overlay_styles .= 'opacity: ' . $opacity . ';';
}
?>

<div <?php echo $wrapper_attributes; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?> style="<?php echo esc_attr( $bg_styles ); ?>">
	<?php if ( ! empty( $overlay_styles ) ) : ?>
		<div class="wp-block-gbm-template-card__overlay" style="<?php echo esc_attr( $overlay_styles ); ?>" aria-hidden="true"></div>
	<?php endif; ?>
	<div class="wp-block-gbm-template-card__inner">
		<?php echo $content; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
	</div>
</div>
