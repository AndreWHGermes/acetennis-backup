<?php
/**
 * Blog sidebar with widget area and archive fallbacks.
 *
 * @package gblocks
 */
?>

<aside id="secondary" class="widget-area content-sidebar blog-sidebar" aria-label="<?php esc_attr_e( 'Боковая колонка', 'gblocks' ); ?>">
	<div class="blog-sidebar__inner">
		<?php if ( is_active_sidebar( 'sidebar-blog' ) ) : ?>
			<?php dynamic_sidebar( 'sidebar-blog' ); ?>
		<?php elseif ( ! is_singular( 'post' ) ) : ?>
			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Поиск', 'gblocks' ); ?></h2>
				<?php get_search_form(); ?>
			</section>

			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Рубрики', 'gblocks' ); ?></h2>
				<ul>
					<?php wp_list_categories( array( 'title_li' => '' ) ); ?>
				</ul>
			</section>

			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Свежие записи', 'gblocks' ); ?></h2>
				<ul>
					<?php
					wp_get_archives(
						array(
							'type'            => 'postbypost',
							'limit'           => 5,
							'show_post_count' => 0,
						)
					);
					?>
				</ul>
			</section>

			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Метки', 'gblocks' ); ?></h2>
				<div class="tagcloud">
					<?php wp_tag_cloud(); ?>
				</div>
			</section>
		<?php endif; ?>
	</div>
</aside>
