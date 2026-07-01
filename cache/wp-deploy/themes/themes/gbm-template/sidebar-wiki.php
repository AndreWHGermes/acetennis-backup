<?php
/**
 * Sidebar for wiki materials.
 *
 * @package gbm-template
 */

$wiki_items = new WP_Query(
	array(
		'post_type'           => 'wiki',
		'posts_per_page'      => 8,
		'post_status'         => 'publish',
		'ignore_sticky_posts' => true,
		'no_found_rows'       => true,
	)
);
?>

<aside id="secondary" class="widget-area content-sidebar wiki-sidebar" aria-label="<?php esc_attr_e( 'Wiki sidebar', 'gbm-template' ); ?>">
	<div class="wiki-sidebar__inner">
		<section class="widget wiki-widget-card wiki-widget-card--intro">
			<h2 class="widget-title"><?php esc_html_e( 'Справочник по теннису', 'gbm-template' ); ?></h2>
			<p><?php esc_html_e( 'Короткие и понятные материалы по ударам, технике и базовым теннисным терминам.', 'gbm-template' ); ?></p>
		</section>

		<section class="widget wiki-widget-card">
			<h2 class="widget-title"><?php esc_html_e( 'Поиск по материалам', 'gbm-template' ); ?></h2>
			<?php get_search_form(); ?>
		</section>

		<?php if ( $wiki_items->have_posts() ) : ?>
			<section class="widget wiki-widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Все статьи раздела', 'gbm-template' ); ?></h2>
				<ul class="wiki-list">
					<?php
					while ( $wiki_items->have_posts() ) :
						$wiki_items->the_post();
						?>
						<li><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></li>
						<?php
					endwhile;
					?>
				</ul>
			</section>
			<?php wp_reset_postdata(); ?>
		<?php endif; ?>
	</div>
</aside>
