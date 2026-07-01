<?php
/**
 * Template part for displaying wiki entries.
 *
 * @package gblocks
 */
?>

<article id="post-<?php the_ID(); ?>" <?php post_class( is_singular( 'wiki' ) ? 'wiki-article wiki-article--single' : 'wiki-article wiki-article--card' ); ?>>
	<header class="entry-header wiki-entry-header">
		<?php if ( ! is_singular( 'wiki' ) ) : ?>
			<p class="wiki-entry-kicker"><?php esc_html_e( 'Материал', 'gblocks' ); ?></p>
			<?php the_title( '<h2 class="entry-title"><a href="' . esc_url( get_permalink() ) . '" rel="bookmark">', '</a></h2>' ); ?>
		<?php endif; ?>
	</header>

	<?php if ( ! is_singular( 'wiki' ) ) : ?>
		<?php gblocks_post_thumbnail(); ?>
	<?php endif; ?>

	<div class="entry-content wiki-entry-content">
		<?php if ( is_singular( 'wiki' ) ) : ?>
			<?php the_content(); ?>
		<?php else : ?>
			<?php the_excerpt(); ?>
			<p class="entry-read-more">
				<a href="<?php echo esc_url( get_permalink() ); ?>" class="read-more-link">
					<?php esc_html_e( 'Открыть материал', 'gblocks' ); ?>
				</a>
			</p>
		<?php endif; ?>
	</div>
</article>
