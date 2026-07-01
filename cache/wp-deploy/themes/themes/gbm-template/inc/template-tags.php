<?php
/**
 * Custom template tags for this theme
 *
 * Eventually, some of the functionality here could be replaced by core features.
 *
 * @package gbm-template
 */

if ( ! function_exists( 'gbm_template_posted_on' ) ) :
	/**
	 * Prints HTML with meta information for the current post-date/time.
	 */
	function gbm_template_posted_on() {
		$time_string = '<time class="entry-date published updated" datetime="%1$s">%2$s</time>';
		if ( get_the_time( 'U' ) !== get_the_modified_time( 'U' ) ) {
			$time_string = '<time class="entry-date published" datetime="%1$s">%2$s</time><time class="updated" datetime="%3$s">%4$s</time>';
		}

		$time_string = sprintf(
			$time_string,
			esc_attr( get_the_date( DATE_W3C ) ),
			esc_html( get_the_date() ),
			esc_attr( get_the_modified_date( DATE_W3C ) ),
			esc_html( get_the_modified_date() )
		);

		$posted_on = sprintf(
			/* translators: %s: post date. */
			esc_html_x( "\u{041E}\u{043F}\u{0443}\u{0431}\u{043B}\u{0438}\u{043A}\u{043E}\u{0432}\u{0430}\u{043D}\u{043E} %s", 'post date', 'gbm-template' ),
			'<a href="' . esc_url( get_permalink() ) . '" rel="bookmark">' . $time_string . '</a>'
		);

		echo '<span class="posted-on">' . $posted_on . '</span>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped

	}
endif;

if ( ! function_exists( 'gbm_template_posted_by' ) ) :
	/**
	 * Prints HTML with meta information for the current author.
	 */
	function gbm_template_posted_by() {
		$byline = sprintf(
			/* translators: %s: post author. */
			esc_html_x( "\u{0430}\u{0432}\u{0442}\u{043E}\u{0440}: %s", 'post author', 'gbm-template' ),
			'<span class="author vcard"><a class="url fn n" href="' . esc_url( get_author_posts_url( get_the_author_meta( 'ID' ) ) ) . '">' . esc_html( get_the_author() ) . '</a></span>'
		);

		echo '<span class="byline"> ' . $byline . '</span>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped

	}
endif;

if ( ! function_exists( 'gbm_template_entry_footer' ) ) :
	/**
	 * Prints HTML with meta information for the categories, tags and comments.
	 */
	function gbm_template_entry_footer() {
		// Hide category and tag text for pages.
		if ( 'post' === get_post_type() ) {
			/* translators: used between list items, there is a space after the comma */
			$categories_list = get_the_category_list( esc_html__( ', ', 'gbm-template' ) );
			if ( $categories_list ) {
				/* translators: 1: list of categories. */
				printf( '<span class="cat-links">' . esc_html__( "\u{0420}\u{0443}\u{0431}\u{0440}\u{0438}\u{043A}\u{0430}: %1\$s", 'gbm-template' ) . '</span>', $categories_list ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}

			/* translators: used between list items, there is a space after the comma */
			$tags_list = get_the_tag_list( '', esc_html_x( ', ', 'list item separator', 'gbm-template' ) );
			if ( $tags_list ) {
				/* translators: 1: list of tags. */
				printf( '<span class="tags-links">' . esc_html__( "\u{041C}\u{0435}\u{0442}\u{043A}\u{0438}: %1\$s", 'gbm-template' ) . '</span>', $tags_list ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
			}
		}

		if ( ! is_single() && ! post_password_required() && ( comments_open() || get_comments_number() ) ) {
			echo '<span class="comments-link">';
			comments_popup_link(
				sprintf(
					wp_kses(
						/* translators: %s: post title */
						__( "\u{041E}\u{0441}\u{0442}\u{0430}\u{0432}\u{0438}\u{0442}\u{044C} \u{043A}\u{043E}\u{043C}\u{043C}\u{0435}\u{043D}\u{0442}\u{0430}\u{0440}\u{0438}\u{0439}<span class=\"screen-reader-text\"> \u{043A} %s</span>", 'gbm-template' ),
						array(
							'span' => array(
								'class' => array(),
							),
						)
					),
					wp_kses_post( get_the_title() )
				)
			);
			echo '</span>';
		}

		edit_post_link(
			sprintf(
				wp_kses(
					/* translators: %s: Name of current post. Only visible to screen readers */
					__( "\u{0420}\u{0435}\u{0434}\u{0430}\u{043A}\u{0442}\u{0438}\u{0440}\u{043E}\u{0432}\u{0430}\u{0442}\u{044C} <span class=\"screen-reader-text\">%s</span>", 'gbm-template' ),
					array(
						'span' => array(
							'class' => array(),
						),
					)
				),
				wp_kses_post( get_the_title() )
			),
			'<span class="edit-link">',
			'</span>'
		);
	}
endif;

if ( ! function_exists( 'gbm_template_post_thumbnail' ) ) :
	/**
	 * Displays an optional post thumbnail.
	 *
	 * Wraps the post thumbnail in an anchor element on index views, or a div
	 * element when on single views.
	 */
	function gbm_template_post_thumbnail() {
		if ( post_password_required() || is_attachment() ) {
			return;
		}

		$image_alt = the_title_attribute(
			array(
				'echo' => false,
			)
		);

		if ( has_post_thumbnail() ) {
			$image_id   = get_post_thumbnail_id();
			$image_data = wp_get_attachment_image_src( $image_id, 'large' );

			if ( ! $image_data ) {
				$image_data = wp_get_attachment_image_src( $image_id, 'full' );
			}

			if ( ! $image_data ) {
				return;
			}

			$custom_alt = trim( wp_strip_all_tags( get_post_meta( $image_id, '_wp_attachment_image_alt', true ) ) );

			if ( '' !== $custom_alt ) {
				$image_alt = $custom_alt;
			}
		} elseif ( ! is_singular() ) {
			$fallback_image = get_template_directory_uri() . '/images/noimage.webp';

			if ( ! file_exists( get_template_directory() . '/images/noimage.webp' ) ) {
				$fallback_image = gbm_template_get_default_hero_image();
			}

			$image_data = array(
				$fallback_image,
				0,
				0,
			);
		} else {
			return;
		}

		if ( is_singular() ) :
			?>

			<div class="post-thumbnail">
				<img
					src="<?php echo esc_url( $image_data[0] ); ?>"
					width="<?php echo esc_attr( $image_data[1] ); ?>"
					height="<?php echo esc_attr( $image_data[2] ); ?>"
					alt="<?php echo esc_attr( $image_alt ); ?>"
					decoding="async"
				/>
			</div><!-- .post-thumbnail -->

		<?php else : ?>

			<a class="post-thumbnail" href="<?php the_permalink(); ?>" aria-hidden="true" tabindex="-1">
				<img
					src="<?php echo esc_url( $image_data[0] ); ?>"
					width="<?php echo esc_attr( $image_data[1] ); ?>"
					height="<?php echo esc_attr( $image_data[2] ); ?>"
					alt="<?php echo esc_attr( $image_alt ); ?>"
					decoding="async"
				/>
			</a>

			<?php
		endif; // End is_singular().
	}
endif;

if ( ! function_exists( 'wp_body_open' ) ) :
	/**
	 * Shim for sites older than 5.2.
	 *
	 * @link https://core.trac.wordpress.org/ticket/12563
	 */
	function wp_body_open() {
		do_action( 'wp_body_open' );
	}
endif;

if ( ! function_exists( 'gbm_template_get_default_hero_image' ) ) :
	/**
	 * Returns the shared hero image URL from the local theme images directory.
	 *
	 * @return string
	 */
	function gbm_template_get_default_hero_image() {
		$hero_image_1920_path = get_template_directory() . '/images/hero-1920.webp';
		$hero_image_path      = get_template_directory() . '/images/hero.webp';

		if ( file_exists( $hero_image_1920_path ) ) {
			return trailingslashit( get_template_directory_uri() ) . 'images/hero-1920.webp';
		}

		if ( ! file_exists( $hero_image_path ) ) {
			return 'https://fedorkap.tw1.su/wp-content/uploads/tennis-raketka-kastner-shteffi.jpg';
		}

		return trailingslashit( get_template_directory_uri() ) . 'images/hero.webp';
	}
endif;

if ( ! function_exists( 'gbm_template_get_blog_hero_image' ) ) :
	/**
	 * Returns the blog hero image URL from the local theme images directory.
	 *
	 * @return string
	 */
	function gbm_template_get_blog_hero_image() {
		$blog_hero_image_1920_path = get_template_directory() . '/images/blog-1920.webp';
		$blog_hero_image_path      = get_template_directory() . '/images/blog.webp';

		if ( file_exists( $blog_hero_image_1920_path ) ) {
			return trailingslashit( get_template_directory_uri() ) . 'images/blog-1920.webp';
		}

		if ( ! file_exists( $blog_hero_image_path ) ) {
			return gbm_template_get_default_hero_image();
		}

		return trailingslashit( get_template_directory_uri() ) . 'images/blog.webp';
	}
endif;

if ( ! function_exists( 'gbm_template_get_attachment_hero_image_url' ) ) :
	/**
	 * Returns attachment image URL constrained to hero target size.
	 *
	 * @param int $attachment_id Attachment ID.
	 * @return string
	 */
	function gbm_template_get_attachment_hero_image_url( $attachment_id ) {
		$attachment_id = (int) $attachment_id;

		if ( $attachment_id <= 0 ) {
			return '';
		}

		$image_url = wp_get_attachment_image_url( $attachment_id, array( 1920, 1920 ) );

		if ( ! $image_url ) {
			$image_url = wp_get_attachment_image_url( $attachment_id, 'full' );
		}

		return $image_url ? $image_url : '';
	}
endif;

if ( ! function_exists( 'gbm_template_get_context_hero_image_url' ) ) :
	/**
	 * Returns a hero image URL for the current context.
	 *
	 * @return string
	 */
	function gbm_template_get_context_hero_image_url() {
		$post_id = get_queried_object_id();

		if ( is_singular() ) {
			if ( has_post_thumbnail( $post_id ) ) {
				$image_url = gbm_template_get_attachment_hero_image_url( get_post_thumbnail_id( $post_id ) );
				if ( $image_url ) {
					return $image_url;
				}
			}

			if ( is_page() ) {
				$page_hero_image = get_children(
					array(
						'post_parent'    => $post_id,
						'post_type'      => 'attachment',
						'post_mime_type' => 'image',
						'numberposts'    => 1,
						'orderby'        => 'menu_order ID',
						'order'          => 'ASC',
					)
				);

				if ( ! empty( $page_hero_image ) ) {
					$page_hero_image = array_shift( $page_hero_image );
					$image_url       = gbm_template_get_attachment_hero_image_url( $page_hero_image->ID );

					if ( $image_url ) {
						return $image_url;
					}
				}
			}
		}

		if ( is_home() || is_archive() || is_singular( 'post' ) ) {
			return gbm_template_get_blog_hero_image();
		}

		return gbm_template_get_default_hero_image();
	}
endif;

if ( ! function_exists( 'gbm_template_get_single_post_toc_data' ) ) :
	/**
	 * Prepare single post content for TOC and return TOC items.
	 *
	 * Generates ids for all H2 headings in post content and returns a TOC
	 * that starts with the hero H1/title.
	 *
	 * @param int $post_id Post ID.
	 * @return array{content:string,items:array<int,array{id:string,title:string}>}
	 */
	function gbm_template_get_single_post_toc_data( $post_id = 0 ) {
		static $cache = array();

		$post_id = $post_id ? (int) $post_id : get_the_ID();

		if ( ! $post_id ) {
			return array(
				'content' => '',
				'items'   => array(),
			);
		}

		if ( isset( $cache[ $post_id ] ) ) {
			return $cache[ $post_id ];
		}

		$post = get_post( $post_id );

		if ( ! $post instanceof WP_Post ) {
			return array(
				'content' => '',
				'items'   => array(),
			);
		}

		$content  = (string) $post->post_content;
		$items    = array();
		$used_ids = array( 'article-top' );

		$items[] = array(
			'id'    => 'article-top',
			'title' => get_the_title( $post_id ),
		);

		$content = preg_replace_callback(
			'/<h2\b([^>]*)>(.*?)<\/h2>/is',
			static function ( $matches ) use ( &$items, &$used_ids ) {
				$attrs = isset( $matches[1] ) ? (string) $matches[1] : '';
				$inner = isset( $matches[2] ) ? (string) $matches[2] : '';
				$title = trim( wp_strip_all_tags( $inner, true ) );

				if ( '' === $title ) {
					return $matches[0];
				}

				$id = '';

				if ( preg_match( '/\sid=(["\'])(.*?)\1/i', $attrs, $id_match ) ) {
					$id = sanitize_title( $id_match[2] );
				}

				if ( '' === $id ) {
					$id = sanitize_title( $title );
				}

				if ( '' === $id ) {
					$id = 'section';
				}

				$base_id = $id;
				$suffix  = 2;

				while ( in_array( $id, $used_ids, true ) ) {
					$id = $base_id . '-' . $suffix;
					$suffix++;
				}

				$used_ids[] = $id;
				$items[]    = array(
					'id'    => $id,
					'title' => $title,
				);

				$attrs = preg_replace( '/\sid=(["\']).*?\1/i', '', $attrs );
				$attrs = rtrim( $attrs );

				return sprintf(
					'<h2%s id="%s">%s</h2>',
					$attrs,
					esc_attr( $id ),
					$inner
				);
			},
			$content
		);

		$cache[ $post_id ] = array(
			'content' => $content,
			'items'   => $items,
		);

		return $cache[ $post_id ];
	}
endif;

if ( ! function_exists( 'gbm_template_render_breadcrumbs' ) ) :
	/**
	 * Prints breadcrumb navigation.
	 *
	 * @return void
	 */
	function gbm_template_render_breadcrumbs() {
		$items = function_exists( 'gbm_template_get_breadcrumb_items' ) ? gbm_template_get_breadcrumb_items() : array();

		if ( count( $items ) < 2 ) {
			return;
		}
		?>
		<nav class="page-hero__breadcrumbs" aria-label="<?php esc_attr_e( "\u{0425}\u{043B}\u{0435}\u{0431}\u{043D}\u{044B}\u{0435} \u{043A}\u{0440}\u{043E}\u{0448}\u{043A}\u{0438}", 'gbm-template' ); ?>">
			<ol class="page-hero__breadcrumbs-list">
				<?php foreach ( $items as $index => $item ) : ?>
					<li class="page-hero__breadcrumbs-item">
						<?php if ( ! empty( $item['url'] ) && $index < count( $items ) - 1 ) : ?>
							<a href="<?php echo esc_url( $item['url'] ); ?>">
								<?php echo esc_html( wp_strip_all_tags( $item['name'], true ) ); ?>
							</a>
						<?php else : ?>
							<span aria-current="page"><?php echo esc_html( wp_strip_all_tags( $item['name'], true ) ); ?></span>
						<?php endif; ?>
					</li>
				<?php endforeach; ?>
			</ol>
		</nav>
		<?php
	}
endif;

if ( ! function_exists( 'gbm_template_render_page_hero' ) ) :
	/**
	 * Prints the shared hero for internal pages.
	 *
	 * @param array $args Hero arguments.
	 * @return void
	 */
	function gbm_template_render_page_hero( $args = array() ) {
		if ( is_page_template( 'page-landing.php' ) ) {
			return;
		}

		$defaults = array(
			'title'       => '',
			'description' => '',
			'eyebrow'     => '',
			'image_url'   => gbm_template_get_context_hero_image_url(),
		);
		$args = wp_parse_args( $args, $defaults );

		if ( ! $args['title'] ) {
			return;
		}

		?>
		<header class="page-hero page-hero--shared" style="--page-hero-image:url(<?php echo esc_url( $args['image_url'] ); ?>);">
			<div class="page-hero__inner">
				<?php if ( $args['eyebrow'] ) : ?>
					<p class="page-hero__eyebrow"><?php echo esc_html( $args['eyebrow'] ); ?></p>
				<?php endif; ?>

				<h1 class="page-hero__title"><?php echo esc_html( $args['title'] ); ?></h1>

				<?php gbm_template_render_breadcrumbs(); ?>

				<?php if ( $args['description'] ) : ?>
					<div class="page-hero__description">
						<p><?php echo esc_html( $args['description'] ); ?></p>
					</div>
				<?php endif; ?>
			</div>
		</header>
		<?php
	}
endif;

