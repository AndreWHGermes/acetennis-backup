<?php
/**
 * The template for displaying wiki archives.
 *
 * @package gbm-template
 */

get_header();
?>

	<?php if ( have_posts() ) : ?>
		<?php
		gbm_template_render_page_hero(
			array(
				'title'       => esc_html__( 'Справочник по теннису', 'gbm-template' ),
				'description' => esc_html__( 'Объясняем теннисные удары, базовые элементы техники и важные термины простым языком.', 'gbm-template' ),
				'eyebrow'     => 'Wiki',
				'image_url'   => gbm_template_get_default_hero_image(),
			)
		);
		?>
	<?php endif; ?>

	<div class="content-layout content-layout--archive wiki-layout wiki-layout--archive">
		<main id="primary" class="site-main content-main wiki-main">
			<?php if ( have_posts() ) : ?>
				<div class="wiki-feed">
					<?php
					while ( have_posts() ) :
						the_post();
						get_template_part( 'template-parts/content', 'wiki' );
					endwhile;
					?>
				</div>

				<?php the_posts_navigation(); ?>
			<?php else : ?>
				<?php get_template_part( 'template-parts/content', 'none' ); ?>
			<?php endif; ?>
		</main><!-- #main -->

		<?php get_sidebar( 'wiki' ); ?>
	</div>

<?php
get_footer();
