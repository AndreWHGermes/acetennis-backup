<?php
/**
 * Blog sidebar with widget area and archive fallbacks.
 *
 * @package gbm-template
 */
?>

<aside id="secondary" class="widget-area content-sidebar blog-sidebar" aria-label="<?php esc_attr_e( 'Боковая колонка', 'gbm-template' ); ?>">
	<div class="blog-sidebar__inner">
		<?php if ( is_active_sidebar( 'sidebar-blog' ) ) : ?>
			<?php dynamic_sidebar( 'sidebar-blog' ); ?>
		<?php elseif ( ! is_singular( 'post' ) ) : ?>
			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Поиск', 'gbm-template' ); ?></h2>
				<?php get_search_form(); ?>
			</section>

			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Рубрики', 'gbm-template' ); ?></h2>
				<ul>
					<?php wp_list_categories( array( 'title_li' => '' ) ); ?>
				</ul>
			</section>

			<section class="widget widget-card">
				<h2 class="widget-title"><?php esc_html_e( 'Свежие записи', 'gbm-template' ); ?></h2>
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
				<h2 class="widget-title"><?php esc_html_e( 'Метки', 'gbm-template' ); ?></h2>
				<div class="tagcloud">
					<?php wp_tag_cloud(); ?>
				</div>
			</section>
		<?php endif; ?>
	</div>
</aside>
