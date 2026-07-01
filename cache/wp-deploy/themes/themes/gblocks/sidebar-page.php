<?php
/**
 * The sidebar used for standard pages when a page navigation menu is assigned.
 *
 * @package gblocks
 */

if ( ! has_nav_menu( 'page-sidebar' ) ) {
	return;
}
?>

<aside id="secondary" class="widget-area content-sidebar page-sidebar" aria-label="<?php esc_attr_e( 'Page navigation', 'gblocks' ); ?>">
	<section class="widget widget-card page-sidebar__widget">
		<h2 class="widget-title"><?php esc_html_e( 'Разделы страницы', 'gblocks' ); ?></h2>
		<?php
		wp_nav_menu(
			array(
				'theme_location' => 'page-sidebar',
				'container'      => false,
				'menu_class'     => 'page-sidebar-menu',
				'fallback_cb'    => false,
				'depth'          => 2,
			)
		);
		?>
	</section>
</aside><!-- #secondary -->
