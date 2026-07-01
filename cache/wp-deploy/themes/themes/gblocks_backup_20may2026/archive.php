<?php
/**
 * The template for displaying archive pages.
 *
 * @link https://developer.wordpress.org/themes/basics/template-hierarchy/
 *
 * @package gblocks
 */

get_header();

$gblocks_archive_title       = wp_strip_all_tags( get_the_archive_title(), true );
$gblocks_archive_description = wp_strip_all_tags( get_the_archive_description(), true );
$gblocks_blog_stats          = wp_count_posts( 'post' );
$gblocks_blog_terms          = get_categories(
	array(
		'taxonomy'   => 'category',
		'hide_empty' => true,
		'number'     => 5,
	)
);
$gblocks_blog_index_url      = get_permalink( get_option( 'page_for_posts' ) );

if ( ! $gblocks_blog_index_url ) {
	$gblocks_blog_index_url = home_url( '/blog/' );
}
?>

<?php if ( have_posts() ) : ?>
	<section class="blog-archive-hero">
		<div class="blog-archive-hero__inner">
			<?php gblocks_render_breadcrumbs(); ?>

			<h1 class="blog-archive-hero__title"><?php echo esc_html( $gblocks_archive_title ); ?></h1>

			<?php if ( ! empty( $gblocks_archive_description ) ) : ?>
				<p class="blog-archive-hero__description"><?php echo esc_html( $gblocks_archive_description ); ?></p>
			<?php else : ?>
				<p class="blog-archive-hero__description"><?php esc_html_e( 'Пишу о недвижимости в Петербурге так, как объяснил бы другу. Без воды, без рекламы — только практика.', 'gblocks' ); ?></p>
			<?php endif; ?>

			<div class="blog-archive-hero__stats" aria-label="<?php esc_attr_e( 'Ключевые показатели блога', 'gblocks' ); ?>">
				<div class="blog-archive-hero__stat">
					<strong><?php echo esc_html( isset( $gblocks_blog_stats->publish ) ? (int) $gblocks_blog_stats->publish : 0 ); ?></strong>
					<span class="tiny"><?php esc_html_e( 'статей опубликовано', 'gblocks' ); ?></span>
				</div>
				<div class="blog-archive-hero__stat">
					<strong>17</strong>
					<span class="tiny"><?php esc_html_e( 'лет опыта', 'gblocks' ); ?></span>
				</div>
				<div class="blog-archive-hero__stat">
					<strong>500+</strong>
					<span class="tiny"><?php esc_html_e( 'сделок', 'gblocks' ); ?></span>
				</div>
			</div>

			<div class="blog-archive-hero__filters" aria-label="<?php esc_attr_e( 'Рубрики блога', 'gblocks' ); ?>">
				<a class="blog-archive-hero__filter<?php echo is_category() ? '' : ' is-active'; ?>" href="<?php echo esc_url( $gblocks_blog_index_url ); ?>">
					<?php esc_html_e( 'Все статьи', 'gblocks' ); ?>
				</a>

				<?php foreach ( $gblocks_blog_terms as $gblocks_blog_term ) : ?>
					<?php $gblocks_is_active = is_category( $gblocks_blog_term->term_id ); ?>
					<a class="blog-archive-hero__filter<?php echo $gblocks_is_active ? ' is-active' : ''; ?>" href="<?php echo esc_url( get_category_link( $gblocks_blog_term ) ); ?>">
						<?php echo esc_html( $gblocks_blog_term->name ); ?>
					</a>
				<?php endforeach; ?>
			</div>
		</div>
	</section>
<?php endif; ?>

<div class="content-layout content-layout--archive blog-layout blog-layout--archive">
	<main id="primary" class="site-main content-main blog-main">

		<?php if ( have_posts() ) : ?>
			<div class="blog-feed">
				<?php
				while ( have_posts() ) :
					the_post();
					get_template_part( 'template-parts/content', get_post_type() );
				endwhile;
				?>
			</div>

			<?php the_posts_navigation(); ?>

		<?php else : ?>

			<?php get_template_part( 'template-parts/content', 'none' ); ?>

		<?php endif; ?>

	</main>

	<?php get_sidebar( 'blog' ); ?>
</div>

<?php
get_footer();
