<?php
/**
 * The template for displaying single wiki entries.
 *
 * @package gblocks
 */

get_header();
?>

	<?php
	gblocks_render_page_hero(
		array(
			'title'       => get_the_title(),
			'description' => '',
			'eyebrow'     => 'Wiki',
			'image_url'   => gblocks_get_context_hero_image_url(),
		)
	);
	?>

	<div class="content-layout content-layout--single wiki-layout wiki-layout--single">
		<main id="primary" class="site-main content-main wiki-main">
			<?php
			while ( have_posts() ) :
				the_post();
				get_template_part( 'template-parts/content', 'wiki' );

				the_post_navigation(
					array(
						'prev_text' => '<span class="nav-subtitle">' . esc_html__( 'Предыдущий материал:', 'gblocks' ) . '</span> <span class="nav-title">%title</span>',
						'next_text' => '<span class="nav-subtitle">' . esc_html__( 'Следующий материал:', 'gblocks' ) . '</span> <span class="nav-title">%title</span>',
					)
				);
			endwhile;
			?>
		</main><!-- #main -->

		<?php get_sidebar( 'wiki' ); ?>
	</div>

<?php
get_footer();
