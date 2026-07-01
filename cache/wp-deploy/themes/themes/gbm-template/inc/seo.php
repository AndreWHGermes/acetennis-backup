<?php
/**
 * SEO helpers and technical cleanup for the theme.
 *
 * @package gbm-template
 */

/**
 * Remove low-value WordPress output from the document head.
 *
 * This keeps the head cleaner without affecting indexing-critical markup.
 *
 * @return void
 */
function gbm_template_cleanup_wp_head() {
	remove_action( 'wp_head', 'rsd_link' );
	remove_action( 'wp_head', 'wlwmanifest_link' );
	remove_action( 'wp_head', 'wp_generator' );
	remove_action( 'wp_head', 'wp_shortlink_wp_head', 10 );
	remove_action( 'wp_head', 'rest_output_link_wp_head', 10 );
	remove_action( 'wp_head', 'wp_oembed_add_discovery_links', 10 );
	remove_action( 'wp_head', 'feed_links_extra', 3 );
	remove_action( 'wp_head', 'adjacent_posts_rel_link_wp_head', 10 );

	remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
	remove_action( 'wp_print_styles', 'print_emoji_styles' );
	remove_filter( 'the_content_feed', 'wp_staticize_emoji' );
	remove_filter( 'comment_text_rss', 'wp_staticize_emoji' );
	remove_filter( 'wp_mail', 'wp_staticize_emoji_for_email' );
}
add_action( 'init', 'gbm_template_cleanup_wp_head' );

/**
 * Disable the front-end embeds script that is not needed by the theme.
 *
 * @return void
 */
function gbm_template_disable_wp_embed() {
	if ( ! is_admin() ) {
		wp_deregister_script( 'wp-embed' );
	}
}
add_action( 'wp_enqueue_scripts', 'gbm_template_disable_wp_embed', 100 );

/**
 * Build a clean current URL without tracking parameters.
 *
 * @return string
 */
function gbm_template_get_current_url() {
	global $wp;

	$current_url = home_url( add_query_arg( array(), $wp->request ) );
	$paged       = max( 1, get_query_var( 'paged' ), get_query_var( 'page' ) );

	$allowed_query_vars = array();

	if ( is_search() ) {
		$allowed_query_vars['s'] = get_search_query();
	}

	if ( $paged > 1 && ! is_singular() ) {
		$current_url = get_pagenum_link( $paged );
	}

	if ( ! empty( $allowed_query_vars ) ) {
		$current_url = add_query_arg( $allowed_query_vars, $current_url );
	}

	return $current_url;
}

/**
 * Get a canonical URL for the current request.
 *
 * @return string
 */
function gbm_template_get_canonical_url() {
	if ( is_front_page() ) {
		return home_url( '/' );
	}

	if ( is_home() && ! is_front_page() ) {
		return get_permalink( (int) get_option( 'page_for_posts' ) );
	}

	if ( is_singular() ) {
		$canonical = get_permalink();
		$page      = max( 1, get_query_var( 'page' ) );

		if ( $page > 1 ) {
			$canonical = trailingslashit( $canonical ) . user_trailingslashit( $page, 'single_paged' );
		}

		return $canonical;
	}

	if ( is_category() || is_tag() || is_tax() ) {
		return get_term_link( get_queried_object() );
	}

	if ( is_post_type_archive() ) {
		$post_type = get_query_var( 'post_type' );
		$post_type = is_array( $post_type ) ? reset( $post_type ) : $post_type;
		return $post_type ? get_post_type_archive_link( $post_type ) : gbm_template_get_current_url();
	}

	if ( is_author() ) {
		return get_author_posts_url( (int) get_queried_object_id() );
	}

	if ( is_day() || is_month() || is_year() ) {
		return gbm_template_get_current_url();
	}

	if ( is_search() ) {
		return gbm_template_get_current_url();
	}

	if ( is_archive() ) {
		return gbm_template_get_current_url();
	}

	return gbm_template_get_current_url();
}

/**
 * Build a concise meta description.
 *
 * @return string
 */
function gbm_template_get_meta_description() {
	if ( is_front_page() || ( is_home() && ! is_front_page() ) ) {
		$description = get_bloginfo( 'description', 'display' );

		if ( $description ) {
			return wp_strip_all_tags( $description, true );
		}
	}

	if ( is_singular() ) {
		$post_id          = get_queried_object_id();
		$excerpt          = get_post_field( 'post_excerpt', $post_id );
		$content_fallback = get_post_field( 'post_content', $post_id );
		$description      = $excerpt ? $excerpt : $content_fallback;

		if ( $description ) {
			$description = preg_replace( '/\[[^\]]+\]/', ' ', $description );
			$description = wp_strip_all_tags( $description, true );
			return wp_trim_words( trim( preg_replace( '/\s+/', ' ', $description ) ), 28, '…' );
		}
	}

	if ( is_category() || is_tag() || is_tax() ) {
		$description = term_description();
		if ( $description ) {
			return wp_trim_words( wp_strip_all_tags( $description, true ), 28, '…' );
		}
	}

	if ( is_post_type_archive() ) {
		$post_type = get_query_var( 'post_type' );
		$post_type = is_array( $post_type ) ? reset( $post_type ) : $post_type;
		$obj       = $post_type ? get_post_type_object( $post_type ) : null;

		if ( $obj && ! empty( $obj->description ) ) {
			return wp_trim_words( wp_strip_all_tags( $obj->description, true ), 28, '…' );
		}
	}

	if ( is_search() ) {
		return wp_trim_words(
			sprintf(
				/* translators: %s: search query. */
				__( 'Результаты поиска по запросу "%s" на сайте %s.', 'gbm-template' ),
				get_search_query(),
				get_bloginfo( 'name' )
			),
			28,
			'…'
		);
	}

	if ( is_404() ) {
		return wp_trim_words(
			sprintf(
				/* translators: %s: site name. */
				__( 'Страница не найдена на сайте %s. Перейдите в основные разделы или воспользуйтесь поиском.', 'gbm-template' ),
				get_bloginfo( 'name' )
			),
			28,
			'…'
		);
	}

	return '';
}

/**
 * Print canonical and description meta tags.
 *
 * @return void
 */
function gbm_template_print_seo_meta() {
	if ( is_admin() ) {
		return;
	}

	$canonical   = gbm_template_get_canonical_url();
	$description = gbm_template_get_meta_description();

	if ( $canonical ) {
		printf( "<link rel=\"canonical\" href=\"%s\">\n", esc_url( $canonical ) );
	}

	if ( $description ) {
		printf( "<meta name=\"description\" content=\"%s\">\n", esc_attr( $description ) );
	}
}
add_action( 'wp_head', 'gbm_template_print_seo_meta', 2 );

/**
 * Control robots meta for low-value pages.
 *
 * @param array $robots Existing robots directives.
 * @return array
 */
function gbm_template_wp_robots( $robots ) {
	if ( is_404() || is_search() ) {
		$robots['noindex']  = true;
		$robots['nofollow'] = false;
		unset( $robots['index'] );
	}

	if ( is_attachment() ) {
		$robots['noindex'] = true;
		unset( $robots['index'] );
	}

	return $robots;
}
add_filter( 'wp_robots', 'gbm_template_wp_robots' );

/**
 * Generate a breadcrumb trail for markup.
 *
 * @return array
 */
function gbm_template_get_breadcrumb_items() {
	$items   = array();
	$items[] = array(
		'name' => __( 'Главная', 'gbm-template' ),
		'url'  => home_url( '/' ),
	);

	if ( is_front_page() ) {
		return $items;
	}

	if ( is_home() && ! is_front_page() ) {
		$items[] = array(
			'name' => get_the_title( (int) get_option( 'page_for_posts' ) ),
			'url'  => get_permalink( (int) get_option( 'page_for_posts' ) ),
		);
		return $items;
	}

	if ( is_singular( 'post' ) ) {
		$posts_page_id = (int) get_option( 'page_for_posts' );

		if ( $posts_page_id ) {
			$items[] = array(
				'name' => get_the_title( $posts_page_id ),
				'url'  => get_permalink( $posts_page_id ),
			);
		} else {
			$items[] = array(
				'name' => __( 'Блог', 'gbm-template' ),
				'url'  => get_post_type_archive_link( 'post' ),
			);
		}

		$categories = get_the_category();
		if ( ! empty( $categories ) ) {
			$category = $categories[0];
			$items[]  = array(
				'name' => $category->name,
				'url'  => get_category_link( $category->term_id ),
			);
		}

		return $items;
	}

	if ( is_page() && ! is_front_page() ) {
		$ancestors = array_reverse( get_post_ancestors( get_queried_object_id() ) );
		foreach ( $ancestors as $ancestor_id ) {
			$items[] = array(
				'name' => get_the_title( $ancestor_id ),
				'url'  => get_permalink( $ancestor_id ),
			);
		}
	}

	if ( is_category() || is_tag() || is_tax() ) {
		$term = get_queried_object();

		if ( is_category() || is_tag() ) {
			$posts_page_id = (int) get_option( 'page_for_posts' );

			if ( $posts_page_id ) {
				$items[] = array(
					'name' => get_the_title( $posts_page_id ),
					'url'  => get_permalink( $posts_page_id ),
				);
			} else {
				$items[] = array(
					'name' => __( 'Блог', 'gbm-template' ),
					'url'  => get_post_type_archive_link( 'post' ),
				);
			}
		}

		if ( $term && ! is_wp_error( $term ) ) {
			$items[] = array(
				'name' => single_term_title( '', false ),
				'url'  => get_term_link( $term ),
			);
		}
		return $items;
	}

	if ( is_post_type_archive() ) {
		$post_type = get_query_var( 'post_type' );
		$post_type = is_array( $post_type ) ? reset( $post_type ) : $post_type;
		$obj       = $post_type ? get_post_type_object( $post_type ) : null;

		if ( $obj ) {
			$items[] = array(
				'name' => $obj->labels->name,
				'url'  => get_post_type_archive_link( $obj->name ),
			);
		}

		return $items;
	}

	if ( is_search() ) {
		$items[] = array(
			'name' => sprintf( __( 'Поиск: %s', 'gbm-template' ), get_search_query() ),
			'url'  => gbm_template_get_current_url(),
		);
		return $items;
	}

	if ( is_404() ) {
		$items[] = array(
			'name' => __( 'Страница не найдена', 'gbm-template' ),
			'url'  => '',
		);
		return $items;
	}

	if ( is_singular() ) {
		$items[] = array(
			'name' => single_post_title( '', false ),
			'url'  => get_permalink(),
		);
	}

	return $items;
}

/**
 * Print JSON-LD for organization, website and breadcrumbs.
 *
 * @return void
 */
function gbm_template_print_schema() {
	if ( is_admin() ) {
		return;
	}

	$schema_graph = array();
	$site_name    = get_bloginfo( 'name' );
	$site_url     = home_url( '/' );
	$site_desc    = get_bloginfo( 'description', 'display' );
	$logo_url     = get_site_icon_url( 512 );

	if ( is_front_page() || ( is_home() && ! is_front_page() ) ) {
		$organization = array(
			'@type' => 'Organization',
			'@id'   => trailingslashit( $site_url ) . '#organization',
			'name'  => $site_name,
			'url'   => $site_url,
		);

		if ( $site_desc ) {
			$organization['description'] = wp_strip_all_tags( $site_desc, true );
		}

		if ( $logo_url ) {
			$organization['logo'] = array(
				'@type' => 'ImageObject',
				'url'   => $logo_url,
			);
		}

		$schema_graph[] = $organization;
		$schema_graph[] = array(
			'@type'           => 'WebSite',
			'@id'             => trailingslashit( $site_url ) . '#website',
			'url'             => $site_url,
			'name'            => $site_name,
			'description'     => $site_desc ? wp_strip_all_tags( $site_desc, true ) : '',
			'publisher'       => array( '@id' => trailingslashit( $site_url ) . '#organization' ),
			'potentialAction' => array(
				'@type'       => 'SearchAction',
				'target'      => esc_url_raw( home_url( '/?s={search_term_string}' ) ),
				'query-input' => 'required name=search_term_string',
			),
		);
	}

	$breadcrumbs = gbm_template_get_breadcrumb_items();
	if ( count( $breadcrumbs ) >= 2 ) {
		$breadcrumb_items = array();
		foreach ( $breadcrumbs as $index => $item ) {
			$list_item = array(
				'@type'    => 'ListItem',
				'position' => $index + 1,
				'name'     => wp_strip_all_tags( $item['name'], true ),
			);

			if ( ! empty( $item['url'] ) ) {
				$list_item['item'] = esc_url_raw( $item['url'] );
			}

			$breadcrumb_items[] = $list_item;
		}

		$schema_graph[] = array(
			'@type'           => 'BreadcrumbList',
			'@id'             => esc_url_raw( gbm_template_get_canonical_url() ) . '#breadcrumb',
			'itemListElement' => $breadcrumb_items,
		);
	}

	if ( is_singular( 'post' ) ) {
		$post_id     = get_queried_object_id();
		$article_url = get_permalink( $post_id );
		$image_url   = get_the_post_thumbnail_url( $post_id, 'full' );
		$article     = array(
			'@type'            => 'Article',
			'@id'              => $article_url . '#article',
			'mainEntityOfPage' => $article_url,
			'headline'         => wp_strip_all_tags( get_the_title( $post_id ), true ),
			'datePublished'    => get_the_date( DATE_W3C, $post_id ),
			'dateModified'     => get_the_modified_date( DATE_W3C, $post_id ),
			'author'           => array(
				'@type' => 'Person',
				'name'  => get_the_author_meta( 'display_name', (int) get_post_field( 'post_author', $post_id ) ),
			),
			'publisher'        => array(
				'@id' => trailingslashit( $site_url ) . '#organization',
			),
		);

		if ( $image_url ) {
			$article['image'] = array( $image_url );
		}

		$description = gbm_template_get_meta_description();
		if ( $description ) {
			$article['description'] = $description;
		}

		$schema_graph[] = $article;
	}

	if ( empty( $schema_graph ) ) {
		return;
	}

	$payload = array(
		'@context' => 'https://schema.org',
		'@graph'   => $schema_graph,
	);

	printf(
		"<script type=\"application/ld+json\">%s</script>\n",
		wp_json_encode( $payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES )
	);
}
add_action( 'wp_head', 'gbm_template_print_schema', 20 );
