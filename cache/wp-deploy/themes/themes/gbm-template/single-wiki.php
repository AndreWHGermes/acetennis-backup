<?php
/**
 * The template for displaying single wiki entries.
 *
 * @package gbm-template
 */

get_header();
?>

	<?php
	gbm_template_render_page_hero(
		array(
			'title'       => get_the_title(),
			'description' => '',
			'eyebrow'     => 'Wiki',
			'image_url'   => gbm_template_get_context_hero_image_url(),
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
						'prev_text' => '<span class="nav-subtitle">' . esc_html__( 'Предыдущий материал:', 'gbm-template' ) . '</span> <span class="nav-title">%title</span>',
						'next_text' => '<span class="nav-subtitle">' . esc_html__( 'Следующий материал:', 'gbm-template' ) . '</span> <span class="nav-title">%title</span>',
					)
				);
			endwhile;
			?>
		</main><!-- #main -->

		<?php get_sidebar( 'wiki' ); ?>
	</div>

<?php
get_footer();
