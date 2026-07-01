<?php
/**
 * The template for displaying search results pages.
 *
 * @link https://developer.wordpress.org/themes/basics/template-hierarchy/#search-result
 *
 * @package gblocks
 */

get_header();
?>

	<main id="primary" class="site-main utility-page utility-page--search">
		<?php
		gblocks_render_page_hero(
			array(
				'title'       => sprintf( esc_html__( 'Результаты поиска: %s', 'gblocks' ), get_search_query() ),
				'description' => esc_html__( 'Подобрали все страницы и материалы сайта по вашему запросу.', 'gblocks' ),
				'eyebrow'     => esc_html__( 'Поиск', 'gblocks' ),
				'image_url'   => gblocks_get_default_hero_image(),
			)
		);
		?>

		<?php if ( have_posts() ) : ?>
			<?php
			while ( have_posts() ) :
				the_post();
				get_template_part( 'template-parts/content', 'search' );
			endwhile;

			the_posts_navigation();
			?>
		<?php else : ?>
			<?php get_template_part( 'template-parts/content', 'none' ); ?>
		<?php endif; ?>

	</main><!-- #main -->

<?php
get_sidebar();
get_footer();
