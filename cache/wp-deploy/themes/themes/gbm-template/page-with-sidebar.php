<?php
/**
 * Template Name: Страница с сайдбаром
 * Template Post Type: page
 *
 * Page template with the page sidebar area.
 *
 * @package gbm-template
 */

get_header();

$page_has_sidebar = has_nav_menu( 'page-sidebar' );
?>

<div class="content-layout content-layout--single page-layout page-layout--single<?php echo $page_has_sidebar ? '' : ' content-layout--no-sidebar page-layout--no-sidebar'; ?>">
	<main id="primary" class="site-main content-main page-main">
		<?php
		while ( have_posts() ) :
			the_post();

			get_template_part( 'template-parts/content', 'page' );

			if ( comments_open() || get_comments_number() ) :
				comments_template();
			endif;

		endwhile;
		?>
	</main><!-- #main -->

	<?php if ( $page_has_sidebar ) : ?>
		<?php get_sidebar( 'page' ); ?>
	<?php endif; ?>
</div>

<?php
get_footer();
