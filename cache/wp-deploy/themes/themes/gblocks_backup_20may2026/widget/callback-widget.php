<?php
/**
 * Global callback modal widget.
 *
 * @package gblocks
 */

?>
<div class="callback-widget" data-callback-widget hidden>
	<div class="callback-widget__overlay" data-callback-close></div>
	<div class="callback-widget__panel">
		<button class="callback-widget__close" type="button" aria-label="<?php esc_attr_e( 'Close', 'gblocks' ); ?>" data-callback-close>
			<span aria-hidden="true">&times;</span>
		</button>
		<div class="callback-widget__dialog" role="dialog" aria-modal="true" aria-labelledby="callback-widget-title">
			<h3 id="callback-widget-title" class="callback-widget__title"><?php esc_html_e( 'Leave a request', 'gblocks' ); ?></h3>
			<div class="callback-widget__content">
				<?php if ( is_active_sidebar( 'sidebar-callback-modal' ) ) : ?>
					<?php dynamic_sidebar( 'sidebar-callback-modal' ); ?>
				<?php else : ?>
					<p class="callback-widget__note"><?php esc_html_e( 'Add widgets to Callback Modal in Appearance -> Widgets.', 'gblocks' ); ?></p>
				<?php endif; ?>
			</div>
		</div>
	</div>
</div>
