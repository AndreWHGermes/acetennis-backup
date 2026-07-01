<?php
/**
 * The template for displaying the comments area.
 *
 * For blog posts, the default WordPress comments UI is replaced with a
 * consultation form block.
 *
 * @package gbm-template
 */

if ( post_password_required() ) {
	return;
}

if ( is_singular( 'post' ) ) :
	?>
	<div id="comments" class="comments-area comments-area--question-form">
		<div class="comment-respond comment-respond--question-form">
			<h3 class="comment-reply-title"><?php esc_html_e( 'Задайте вопрос риэлтору и юристу по недвижимости', 'gbm-template' ); ?></h3>
			<p class="comment-notes">
				<?php esc_html_e( 'Задайте вопрос риэлтору и юристу по недвижимости с опытом 17 лет и более 500 сделок успешно завершённых.', 'gbm-template' ); ?>
			</p>
			<div class="comment-form-shortcode">
				<?php echo do_shortcode( '[contact-form-7 id="28eeb49" title="Форма Задать вопрос"]' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
			</div>
		</div>
	</div>
	<?php
	return;
endif;

if ( ! comments_open() && ! have_comments() ) {
	return;
}
?>

<div id="comments" class="comments-area">
	<?php if ( have_comments() ) : ?>
		<h2 class="comments-title">
			<?php
			$gbm_template_comment_count = get_comments_number();

			if ( 1 === (int) $gbm_template_comment_count ) {
				printf(
					/* translators: %s: post title. */
					esc_html__( 'Один комментарий к записи «%s»', 'gbm-template' ),
					wp_kses_post( get_the_title() )
				);
			} else {
				printf(
					/* translators: 1: comments count, 2: post title. */
					esc_html(
						_nx(
							'%1$s комментарий к записи «%2$s»',
							'%1$s комментария к записи «%2$s»',
							$gbm_template_comment_count,
							'comments title',
							'gbm-template'
						)
					),
					number_format_i18n( $gbm_template_comment_count ),
					wp_kses_post( get_the_title() )
				);
			}
			?>
		</h2>

		<?php the_comments_navigation(); ?>

		<ol class="comment-list">
			<?php
			wp_list_comments(
				array(
					'style'       => 'ol',
					'short_ping'  => true,
					'avatar_size' => 56,
				)
			);
			?>
		</ol>

		<?php the_comments_navigation(); ?>
	<?php endif; ?>
</div>
