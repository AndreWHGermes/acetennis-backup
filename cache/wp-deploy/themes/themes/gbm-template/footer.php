<?php
/**
 * The template for displaying the footer
 *
 * Contains the closing of the #content div and all content after.
 *
 * @link https://developer.wordpress.org/themes/basics/template-files/#template-partials
 *
 * @package gbm-template
 */

?>

	</div><!-- #content -->

	<footer id="colophon" class="site-footer">
		<div class="site-footer__inner">
			<div class="site-footer__brand">
				<a class="site-logo-custom site-footer__logo site-brand-mark site-brand-mark--footer" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( get_bloginfo( 'name' ) ); ?>">
					<?php if ( has_custom_logo() ) : ?>
						<span class="site-brand-mark__logo"><?php the_custom_logo(); ?></span>
					<?php else : ?>
						<span class="site-brand-mark__title"><?php bloginfo( 'name' ); ?></span>
						<span class="site-brand-mark__subtitle"><?php bloginfo( 'description' ); ?></span>
					<?php endif; ?>
				</a>
				<p class="site-footer__text"><?php echo esc_html( get_bloginfo( 'description', 'display' ) ); ?></p>
			</div>

			<div class="site-footer__widgets">
				<div class="site-footer__column">
					<section class="widget footer-widget">
						<h2 class="widget-title footer-widget-title"><?php esc_html_e( 'Навигация', 'gbm-template' ); ?></h2>
						<?php
						wp_nav_menu(
							array(
								'theme_location' => 'footer-1',
								'container'      => false,
								'menu_class'     => 'footer-menu',
								'fallback_cb'    => false,
								'depth'          => 1,
							)
						);
						?>
					</section>
				</div>

				<div class="site-footer__column">
					<section class="widget footer-widget">
						<h2 class="widget-title footer-widget-title"><?php esc_html_e( 'Для связи', 'gbm-template' ); ?></h2>
						<?php if ( is_active_sidebar( 'sidebar-footer-contacts' ) ) : ?>
							<?php dynamic_sidebar( 'sidebar-footer-contacts' ); ?>
						<?php endif; ?>
					</section>
				</div>
			</div>
		</div>

		<div class="site-info">
			<span class="site-info__copyright">
				<?php echo esc_html( get_bloginfo( 'name' ) ); ?> © <?php echo esc_html( gmdate( 'Y' ) ); ?>
			</span>
			<a href="<?php echo esc_url( home_url( '/politika-konfidentsialnosti/' ) ); ?>">
				<?php esc_html_e( 'Политика конфиденциальности', 'gbm-template' ); ?>
			</a>
		</div><!-- .site-info -->
	</footer><!-- #colophon -->
</div><!-- #page -->

<?php get_template_part( 'widget/callback-widget' ); ?>

<?php wp_footer(); ?>

</body>
</html>
