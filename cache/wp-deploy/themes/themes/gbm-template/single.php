<?php
/**
 * The template for displaying all single posts.
 *
 * @package gbm-template
 */

get_header();

while ( have_posts() ) :
	the_post();

	$read_time   = max( 1, (int) ceil( str_word_count( wp_strip_all_tags( get_the_content() ) ) / 180 ) );
	$toc_payload = gbm_template_get_single_post_toc_data( get_the_ID() );
	$toc_items   = ! empty( $toc_payload['items'] ) ? $toc_payload['items'] : array();
	$hero_image  = gbm_template_get_attachment_hero_image_url( get_post_thumbnail_id( get_the_ID() ) );

	if ( ! $hero_image ) {
		$hero_image = gbm_template_get_blog_hero_image();
	}

	set_query_var( 'gbm_template_toc_payload', $toc_payload );
	?>

	<section class="blog-article-hero" style="--blog-article-hero-image:url(<?php echo esc_url( $hero_image ); ?>);">
		<div class="blog-article-hero__inner">
			<?php gbm_template_render_breadcrumbs(); ?>

			<?php if ( has_category() ) : ?>
				<div class="entry-taxonomies">
					<?php the_category( ' ' ); ?>
				</div>
			<?php endif; ?>

			<h1 id="article-top" class="blog-article-hero__title"><?php the_title(); ?></h1>

			<div class="entry-meta blog-article-hero__meta">
				<span class="entry-meta__author"><?php the_author(); ?></span>
				<span class="entry-meta__date">
					<time datetime="<?php echo esc_attr( get_the_date( DATE_W3C ) ); ?>"><?php echo esc_html( get_the_date() ); ?></time>
				</span>
				<span class="entry-meta__reading-time">
					<?php
					printf(
						/* translators: %d: reading time in minutes. */
						esc_html__( "\u{0412}\u{0440}\u{0435}\u{043c}\u{044f} \u{0447}\u{0442}\u{0435}\u{043d}\u{0438}\u{044f}: ~%d \u{043c}\u{0438}\u{043d}\u{0443}\u{0442}", 'gbm-template' ),
						$read_time
					);
					?>
				</span>
			</div>
		</div>
	</section>

	<div class="content-layout content-layout--single blog-layout blog-layout--single">
		<?php if ( ! empty( $toc_items ) ) : ?>
			<section class="widget widget-card blog-widget blog-widget--toc blog-layout__toc-mobile">
				<h2 class="widget-title"><?php esc_html_e( "\u{0421}\u{043e}\u{0434}\u{0435}\u{0440}\u{0436}\u{0430}\u{043d}\u{0438}\u{0435}", 'gbm-template' ); ?></h2>
				<label class="screen-reader-text" for="blog-toc-select-mobile"><?php esc_html_e( "\u{0412}\u{044b}\u{0431}\u{0435}\u{0440}\u{0438}\u{0442}\u{0435} \u{0440}\u{0430}\u{0437}\u{0434}\u{0435}\u{043b}", 'gbm-template' ); ?></label>
				<select id="blog-toc-select-mobile" class="blog-toc-select">
					<option value=""><?php esc_html_e( "\u{041f}\u{0435}\u{0440}\u{0435}\u{0439}\u{0442}\u{0438} \u{043a} \u{0440}\u{0430}\u{0437}\u{0434}\u{0435}\u{043b}\u{0443}\u{2026}", 'gbm-template' ); ?></option>
					<?php foreach ( $toc_items as $item ) : ?>
						<option value="<?php echo esc_attr( $item['id'] ); ?>"><?php echo esc_html( $item['title'] ); ?></option>
					<?php endforeach; ?>
				</select>
				<ul class="blog-toc">
					<?php foreach ( $toc_items as $item ) : ?>
						<li>
							<a href="#<?php echo esc_attr( $item['id'] ); ?>"><?php echo esc_html( $item['title'] ); ?></a>
						</li>
					<?php endforeach; ?>
				</ul>
			</section>
		<?php endif; ?>

		<main id="primary" class="site-main content-main blog-main">
			<?php
			get_template_part( 'template-parts/content', get_post_type() );
			$prev_post = get_previous_post();
			$next_post = get_next_post();
			$noimage   = trailingslashit( get_template_directory_uri() ) . 'images/noimage.webp';

			if ( $prev_post || $next_post ) :
				?>
				<nav class="navigation post-navigation blog-post-nav-cards" aria-label="<?php esc_attr_e( "\u{041d}\u{0430}\u{0432}\u{0438}\u{0433}\u{0430}\u{0446}\u{0438}\u{044f} \u{043f}\u{043e} \u{0437}\u{0430}\u{043f}\u{0438}\u{0441}\u{044f}\u{043c}", 'gbm-template' ); ?>">
					<h2 class="screen-reader-text"><?php esc_html_e( "\u{041d}\u{0430}\u{0432}\u{0438}\u{0433}\u{0430}\u{0446}\u{0438}\u{044f} \u{043f}\u{043e} \u{0437}\u{0430}\u{043f}\u{0438}\u{0441}\u{044f}\u{043c}", 'gbm-template' ); ?></h2>
					<div class="blog-post-nav-cards__grid">
						<?php if ( $prev_post ) : ?>
							<a class="blog-post-nav-card blog-post-nav-card--prev" href="<?php echo esc_url( get_permalink( $prev_post ) ); ?>">
								<span class="blog-post-nav-card__thumb">
									<?php
									if ( has_post_thumbnail( $prev_post ) ) {
										echo get_the_post_thumbnail(
											$prev_post,
											'medium_large',
											array(
												'loading'  => 'lazy',
												'decoding' => 'async',
											)
										);
									} else {
										?>
										<img src="<?php echo esc_url( $noimage ); ?>" alt="" loading="lazy" decoding="async" />
										<?php
									}
									?>
								</span>
								<span class="blog-post-nav-card__meta"><?php esc_html_e( "\u{041f}\u{0440}\u{0435}\u{0434}\u{044b}\u{0434}\u{0443}\u{0449}\u{0430}\u{044f} \u{0437}\u{0430}\u{043f}\u{0438}\u{0441}\u{044c}", 'gbm-template' ); ?></span>
								<span class="blog-post-nav-card__title"><?php echo esc_html( get_the_title( $prev_post ) ); ?></span>
							</a>
						<?php else : ?>
							<span class="blog-post-nav-card blog-post-nav-card--empty" aria-hidden="true"></span>
						<?php endif; ?>

						<?php if ( $next_post ) : ?>
							<a class="blog-post-nav-card blog-post-nav-card--next" href="<?php echo esc_url( get_permalink( $next_post ) ); ?>">
								<span class="blog-post-nav-card__thumb">
									<?php
									if ( has_post_thumbnail( $next_post ) ) {
										echo get_the_post_thumbnail(
											$next_post,
											'medium_large',
											array(
												'loading'  => 'lazy',
												'decoding' => 'async',
											)
										);
									} else {
										?>
										<img src="<?php echo esc_url( $noimage ); ?>" alt="" loading="lazy" decoding="async" />
										<?php
									}
									?>
								</span>
								<span class="blog-post-nav-card__meta"><?php esc_html_e( "\u{0421}\u{043b}\u{0435}\u{0434}\u{0443}\u{044e}\u{0449}\u{0430}\u{044f} \u{0437}\u{0430}\u{043f}\u{0438}\u{0441}\u{044c}", 'gbm-template' ); ?></span>
								<span class="blog-post-nav-card__title"><?php echo esc_html( get_the_title( $next_post ) ); ?></span>
							</a>
						<?php else : ?>
							<span class="blog-post-nav-card blog-post-nav-card--empty" aria-hidden="true"></span>
						<?php endif; ?>
					</div>
				</nav>
				<?php
			endif;
			?>
		</main>

		<div class="content-sidebar blog-layout__aside">
			<div class="blog-layout__aside-inner">
				<?php if ( ! empty( $toc_items ) ) : ?>
					<section class="widget widget-card blog-widget blog-widget--toc blog-layout__toc">
						<h2 class="widget-title"><?php esc_html_e( "\u{0421}\u{043e}\u{0434}\u{0435}\u{0440}\u{0436}\u{0430}\u{043d}\u{0438}\u{0435}", 'gbm-template' ); ?></h2>
						<label class="screen-reader-text" for="blog-toc-select-desktop"><?php esc_html_e( "\u{0412}\u{044b}\u{0431}\u{0435}\u{0440}\u{0438}\u{0442}\u{0435} \u{0440}\u{0430}\u{0437}\u{0434}\u{0435}\u{043b}", 'gbm-template' ); ?></label>
						<select id="blog-toc-select-desktop" class="blog-toc-select">
							<option value=""><?php esc_html_e( "\u{041f}\u{0435}\u{0440}\u{0435}\u{0439}\u{0442}\u{0438} \u{043a} \u{0440}\u{0430}\u{0437}\u{0434}\u{0435}\u{043b}\u{0443}\u{2026}", 'gbm-template' ); ?></option>
							<?php foreach ( $toc_items as $item ) : ?>
								<option value="<?php echo esc_attr( $item['id'] ); ?>"><?php echo esc_html( $item['title'] ); ?></option>
							<?php endforeach; ?>
						</select>
						<ul class="blog-toc">
							<?php foreach ( $toc_items as $item ) : ?>
								<li>
									<a href="#<?php echo esc_attr( $item['id'] ); ?>"><?php echo esc_html( $item['title'] ); ?></a>
								</li>
							<?php endforeach; ?>
						</ul>
					</section>
				<?php endif; ?>
				<?php get_sidebar( 'blog' ); ?>
			</div>
		</div>
	</div>
	<?php
endwhile;

get_footer();
