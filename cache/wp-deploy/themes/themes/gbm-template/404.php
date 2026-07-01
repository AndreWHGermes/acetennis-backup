<?php
/**
 * The template for displaying 404 pages (not found).
 *
 * @link https://codex.wordpress.org/Creating_an_Error_404_Page
 *
 * @package gbm-template
 */

get_header();
?>

	<main id="primary" class="site-main utility-page utility-page--404">
		<?php
		gbm_template_render_page_hero(
			array(
				'title'       => esc_html__( 'Страница не найдена', 'gbm-template' ),
				'description' => esc_html__( 'Проверьте адрес страницы или воспользуйтесь навигацией по сайту.', 'gbm-template' ),
				'eyebrow'     => '404',
				'image_url'   => gbm_template_get_default_hero_image(),
			)
		);
		?>

		<section class="error-404 not-found">
			<div class="page-content utility-page__content">
				<p><?php esc_html_e( 'Похоже, по этому адресу ничего не найдено. Попробуйте воспользоваться поиском или перейти в один из разделов ниже.', 'gbm-template' ); ?></p>

				<div class="utility-page__widgets">
					<section class="widget widget-card utility-page__widget utility-page__widget--search">
						<h2 class="widget-title"><?php esc_html_e( 'Поиск по сайту', 'gbm-template' ); ?></h2>
						<?php get_search_form(); ?>
					</section>

					<section class="widget widget-card utility-page__widget">
						<?php the_widget( 'WP_Widget_Recent_Posts' ); ?>
					</section>

					<section class="widget widget-card utility-page__widget widget_categories">
						<h2 class="widget-title"><?php esc_html_e( 'Популярные рубрики', 'gbm-template' ); ?></h2>
						<ul>
							<?php
							wp_list_categories(
								array(
									'orderby'    => 'count',
									'order'      => 'DESC',
									'show_count' => 1,
									'title_li'   => '',
									'number'     => 10,
								)
							);
							?>
						</ul>
					</section>

					<section class="widget widget-card utility-page__widget">
						<?php
						$gbm_template_archive_content = '<p>' . sprintf( esc_html__( 'Попробуйте посмотреть архив по месяцам. %1$s', 'gbm-template' ), convert_smilies( ':)' ) ) . '</p>';
						the_widget( 'WP_Widget_Archives', 'dropdown=1', "after_title=</h2>$gbm_template_archive_content" );
						?>
					</section>

					<section class="widget widget-card utility-page__widget">
						<?php the_widget( 'WP_Widget_Tag_Cloud' ); ?>
					</section>
				</div>
			</div><!-- .page-content -->
		</section><!-- .error-404 -->

	</main><!-- #main -->

<?php
get_footer();
