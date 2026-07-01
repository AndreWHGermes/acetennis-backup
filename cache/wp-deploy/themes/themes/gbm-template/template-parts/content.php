<?php
/**
 * Template part for displaying posts.
 *
 * @package gbm-template
 */
?>

<article id="post-<?php the_ID(); ?>" <?php post_class(); ?>>
	<?php if ( ! is_singular() ) : ?>
		<?php
		$archive_excerpt   = wp_trim_words( wp_strip_all_tags( get_the_excerpt() ), 12, '...' );
		$archive_read_time = max( 1, (int) ceil( str_word_count( wp_strip_all_tags( get_the_excerpt() . ' ' . get_the_content() ) ) / 180 ) );
		?>
		<?php gbm_template_post_thumbnail(); ?>

		<header class="entry-header">
			<div class="entry-kicker">
				<?php if ( 'post' === get_post_type() && has_category() ) : ?>
					<div class="entry-taxonomies">
						<?php the_category( ' ' ); ?>
					</div>
				<?php endif; ?>
			</div>

			<?php the_title( '<h2 class="entry-title"><a href="' . esc_url( get_permalink() ) . '" rel="bookmark">', '</a></h2>' ); ?>
		</header>
	<?php endif; ?>

	<div class="entry-content">
		<?php
		if ( is_singular() ) {
			$toc_payload = get_query_var( 'gbm_template_toc_payload', array() );

			if ( empty( $toc_payload['content'] ) ) {
				$toc_payload = gbm_template_get_single_post_toc_data( get_the_ID() );
			}

			if ( ! empty( $toc_payload['content'] ) ) {
				echo apply_filters( 'the_content', $toc_payload['content'] ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
		} else {
			printf( '<p>%s</p>', esc_html( $archive_excerpt ) );
			?>
			<div class="entry-meta">
				<span class="posted-on">
					<time class="entry-date published" datetime="<?php echo esc_attr( get_the_date( DATE_W3C ) ); ?>">
						<?php echo esc_html( get_the_date() ); ?>
					</time>
				</span>
				<span class="entry-meta__reading-time">
					<?php
					printf(
						/* translators: %d: reading time in minutes. */
						esc_html__( "~%d \u{043c}\u{0438}\u{043d} \u{0447}\u{0442}\u{0435}\u{043d}\u{0438}\u{044f}", 'gbm-template' ),
						$archive_read_time
					);
					?>
				</span>
			</div>
			<p class="entry-read-more">
				<a href="<?php echo esc_url( get_permalink() ); ?>" class="read-more-link">
					<?php esc_html_e( "\u{0427}\u{0438}\u{0442}\u{0430}\u{0442}\u{044c} \u{0434}\u{0430}\u{043b}\u{0435}\u{0435}", 'gbm-template' ); ?>
					<span aria-hidden="true">→</span>
				</a>
			</p>
			<?php
		}

		wp_link_pages(
			array(
				'before' => '<div class="page-links">' . esc_html__( "\u{0421}\u{0442}\u{0440}\u{0430}\u{043d}\u{0438}\u{0446}\u{044b}:", 'gbm-template' ),
				'after'  => '</div>',
			)
		);
		?>
	</div>

	<?php if ( is_singular() ) : ?>
		<footer class="entry-footer">
			<?php gbm_template_entry_footer(); ?>
		</footer>
	<?php endif; ?>
</article>
