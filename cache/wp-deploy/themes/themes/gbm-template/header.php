<?php
/**
 * The header for our theme.
 *
 * @package gbm-template
 */

?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
	<?php wp_head(); ?>
</head>

<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<header id="masthead" class="site-header">
	<div class="site-header__inner">
		<div class="site-branding">
			<a class="site-logo-custom site-brand-mark" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php echo esc_attr( get_bloginfo( 'name' ) ); ?>">
				<?php if ( has_custom_logo() ) : ?>
					<span class="site-brand-mark__logo"><?php the_custom_logo(); ?></span>
				<?php else : ?>
					<span class="site-brand-mark__title"><?php bloginfo( 'name' ); ?></span>
					<span class="site-brand-mark__subtitle"><?php bloginfo( 'description' ); ?></span>
				<?php endif; ?>
			</a>
			<?php
			$gbm_template_description = get_bloginfo( 'description', 'display' );
			if ( $gbm_template_description || is_customize_preview() ) :
				?>
				<p class="site-description"><?php echo $gbm_template_description; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></p>
			<?php endif; ?>
		</div>

		<?php if ( has_nav_menu( 'menu-1' ) ) : ?>
			<nav id="site-navigation" class="main-navigation">
				<button class="menu-toggle" aria-controls="primary-menu" aria-expanded="false" aria-label="<?php esc_attr_e( 'Открыть меню', 'gbm-template' ); ?>">
					<span class="menu-toggle__label-text"><?php esc_html_e( 'Меню', 'gbm-template' ); ?></span>
				</button>
				<?php
				wp_nav_menu(
					array(
						'theme_location' => 'menu-1',
						'menu_id'        => 'primary-menu',
						'fallback_cb'    => false,
					)
				);
				?>
			</nav>
		<?php endif; ?>
	</div>
</header>

<div id="page" class="site">
	<a class="skip-link screen-reader-text" href="#primary"><?php esc_html_e( 'Перейти к содержимому', 'gbm-template' ); ?></a>

	<div id="content" class="site-content">
