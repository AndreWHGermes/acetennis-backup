<?php
/**
 * Plugin Name: Acetennis Internal Links
 * Description: Lightweight internal linking map for pages, posts, and wiki entries with Gutenberg-safe rendering.
 * Version: 0.5.0
 * Author: Codex
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * Text Domain: acetennis-internal-links
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

final class Acetennis_Internal_Links {
	const TABLE_SLUG      = 'internal_links_map';
	const SETTINGS_OPTION = 'acetennis_internal_links_settings';
	const MENU_SLUG       = 'acetennis-internal-links';
	const ADD_NEW_SLUG    = 'acetennis-internal-links-add-new';
	const SETTINGS_SLUG   = 'acetennis-internal-links-settings';
	const REST_NAMESPACE  = 'acetennis-internal-links/v1';

	public static function init() {
		register_activation_hook( __FILE__, array( __CLASS__, 'activate' ) );
		add_action( 'rest_api_init', array( __CLASS__, 'register_rest_routes' ) );
		add_action( 'admin_menu', array( __CLASS__, 'register_admin_pages' ) );
		add_action( 'enqueue_block_editor_assets', array( __CLASS__, 'enqueue_editor_assets' ) );
		add_action( 'admin_post_acetennis_internal_links_save_rule', array( __CLASS__, 'handle_rule_form' ) );
		add_action( 'admin_post_acetennis_internal_links_save_settings', array( __CLASS__, 'handle_settings_form' ) );
		add_filter( 'the_content', array( __CLASS__, 'filter_content' ), 30 );
	}

	public static function activate() {
		global $wpdb;
		require_once ABSPATH . 'wp-admin/includes/upgrade.php';
		$table_name      = self::get_table_name();
		$charset_collate = $wpdb->get_charset_collate();

		$sql = "CREATE TABLE {$table_name} (
			id BIGINT(20) UNSIGNED NOT NULL AUTO_INCREMENT,
			target_post_id BIGINT(20) UNSIGNED NOT NULL,
			target_url VARCHAR(2048) NOT NULL DEFAULT '',
			keywords LONGTEXT NOT NULL,
			source_post_types LONGTEXT NOT NULL,
			case_sensitive TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,
			link_in_headings TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,
			max_links_per_source SMALLINT(5) UNSIGNED NOT NULL DEFAULT 1,
			status VARCHAR(20) NOT NULL DEFAULT 'active',
			created_at DATETIME NOT NULL,
			updated_at DATETIME NOT NULL,
			PRIMARY KEY  (id),
			UNIQUE KEY target_post_id (target_post_id),
			KEY status (status)
		) {$charset_collate};";

		dbDelta( $sql );
		if ( ! get_option( self::SETTINGS_OPTION ) ) {
			add_option( self::SETTINGS_OPTION, self::get_default_settings() );
		}
	}

	public static function register_rest_routes() {
		register_rest_route(
			self::REST_NAMESPACE,
			'/rule/(?P<post_id>\\d+)',
			array(
				array(
					'methods'             => WP_REST_Server::READABLE,
					'callback'            => array( __CLASS__, 'rest_get_rule' ),
					'permission_callback' => array( __CLASS__, 'can_edit_rest_rule' ),
				),
				array(
					'methods'             => WP_REST_Server::CREATABLE,
					'callback'            => array( __CLASS__, 'rest_save_rule' ),
					'permission_callback' => array( __CLASS__, 'can_edit_rest_rule' ),
				),
			)
		);
	}

	public static function can_edit_rest_rule( WP_REST_Request $request ) {
		$post_id = (int) $request['post_id'];
		return $post_id > 0 && current_user_can( 'edit_post', $post_id );
	}

	public static function rest_get_rule( WP_REST_Request $request ) {
		$post_id = (int) $request['post_id'];
		$post    = get_post( $post_id );
		if ( ! $post ) {
			return new WP_Error( 'ail_missing_post', __( 'Post not found.', 'acetennis-internal-links' ), array( 'status' => 404 ) );
		}
		return rest_ensure_response( self::get_rule_or_default( $post_id ) );
	}

	public static function rest_save_rule( WP_REST_Request $request ) {
		$post_id = (int) $request['post_id'];
		$post    = get_post( $post_id );
		if ( ! $post ) {
			return new WP_Error( 'ail_missing_post', __( 'Post not found.', 'acetennis-internal-links' ), array( 'status' => 404 ) );
		}
		$data = self::sanitize_rule_payload(
			array(
				'target_post_id'       => $post_id,
				'enabled'              => $request->get_param( 'enabled' ),
				'keywords'             => $request->get_param( 'keywords' ),
				'case_sensitive'       => $request->get_param( 'case_sensitive' ),
				'link_in_headings'     => $request->get_param( 'link_in_headings' ),
				'max_links_per_source' => $request->get_param( 'max_links_per_source' ),
				'source_post_types'    => $request->get_param( 'source_post_types' ),
			)
		);
		if ( empty( $data['enabled'] ) || empty( $data['keywords'] ) ) {
			self::delete_rule_by_post_id( $post_id );
			return rest_ensure_response( self::get_rule_or_default( $post_id ) );
		}
		self::upsert_rule( $data );
		return rest_ensure_response( self::get_rule_or_default( $post_id ) );
	}

	public static function enqueue_editor_assets() {
		$screen = get_current_screen();
		if ( ! $screen || ! method_exists( $screen, 'is_block_editor' ) || ! $screen->is_block_editor() ) {
			return;
		}
		if ( ! in_array( $screen->post_type, self::get_target_post_types(), true ) ) {
			return;
		}
		$handle = 'acetennis-internal-links-editor';
		wp_register_script( $handle, plugins_url( 'editor-sidebar.js', __FILE__ ), array( 'wp-plugins', 'wp-edit-post', 'wp-element', 'wp-components', 'wp-data', 'wp-api-fetch', 'wp-notices' ), '0.5.0', true );
		wp_localize_script( $handle, 'AcetennisInternalLinksConfig', array(
			'postTypes'       => self::get_source_post_types(),
			'targetPostTypes' => self::get_target_post_types(),
			'restBase'        => rest_url( self::REST_NAMESPACE . '/rule/' ),
			'nonce'           => wp_create_nonce( 'wp_rest' ),
			'defaults'        => self::get_default_settings(),
		) );
		wp_enqueue_script( $handle );
	}
	public static function register_admin_pages() {
		add_menu_page( __( 'Internal Links', 'acetennis-internal-links' ), __( 'Internal Links', 'acetennis-internal-links' ), 'edit_pages', self::MENU_SLUG, array( __CLASS__, 'render_links_page' ), 'dashicons-admin-links', 58 );
		add_submenu_page( self::MENU_SLUG, __( 'Links', 'acetennis-internal-links' ), __( 'Links', 'acetennis-internal-links' ), 'edit_pages', self::MENU_SLUG, array( __CLASS__, 'render_links_page' ) );
		add_submenu_page( self::MENU_SLUG, __( 'Add New Rule', 'acetennis-internal-links' ), __( 'Add New', 'acetennis-internal-links' ), 'edit_pages', self::ADD_NEW_SLUG, array( __CLASS__, 'render_add_new_page' ) );
		add_submenu_page( self::MENU_SLUG, __( 'Settings', 'acetennis-internal-links' ), __( 'Settings', 'acetennis-internal-links' ), 'manage_options', self::SETTINGS_SLUG, array( __CLASS__, 'render_settings_page' ) );
	}

	public static function render_links_page() {
		$rules = self::get_rules(); ?>
		<div class="wrap">
			<h1 class="wp-heading-inline"><?php esc_html_e( 'Internal Linking Map', 'acetennis-internal-links' ); ?></h1>
			<a class="page-title-action" href="<?php echo esc_url( admin_url( 'admin.php?page=' . self::ADD_NEW_SLUG ) ); ?>"><?php esc_html_e( 'Add New', 'acetennis-internal-links' ); ?></a>
			<hr class="wp-header-end">
			<p><?php esc_html_e( 'All target pages with configured keywords are listed here.', 'acetennis-internal-links' ); ?></p>
			<table class="widefat striped"><thead><tr>
				<th><?php esc_html_e( 'Target', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Post type', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Keywords', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Search on', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Case sensitive', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Headings', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Limit', 'acetennis-internal-links' ); ?></th>
				<th><?php esc_html_e( 'Actions', 'acetennis-internal-links' ); ?></th>
			</tr></thead><tbody>
			<?php if ( empty( $rules ) ) : ?>
				<tr><td colspan="8"><?php esc_html_e( 'No internal linking rules yet.', 'acetennis-internal-links' ); ?></td></tr>
			<?php else : foreach ( $rules as $rule ) : $post = get_post( (int) $rule['target_post_id'] ); $type = $post ? get_post_type_object( $post->post_type ) : null; $edit_link = $post ? get_edit_post_link( $post->ID ) : ''; $plugin_url = admin_url( 'admin.php?page=' . self::ADD_NEW_SLUG . '&target_post_id=' . (int) $rule['target_post_id'] ); ?>
				<tr>
					<td><?php if ( $edit_link ) : ?><a href="<?php echo esc_url( $edit_link ); ?>"><?php echo esc_html( get_the_title( $post ) ); ?></a><?php else : ?><?php esc_html_e( 'Target missing', 'acetennis-internal-links' ); ?><?php endif; ?></td>
					<td><?php echo esc_html( $type ? $type->labels->singular_name : '&mdash;' ); ?></td>
					<td><?php echo esc_html( implode( ', ', self::decode_json_list( $rule['keywords'] ) ) ); ?></td>
					<td><?php echo esc_html( implode( ', ', self::decode_json_list( $rule['source_post_types'] ) ) ); ?></td>
					<td><?php echo ! empty( $rule['case_sensitive'] ) ? esc_html__( 'Yes', 'acetennis-internal-links' ) : esc_html__( 'No', 'acetennis-internal-links' ); ?></td>
					<td><?php echo ! empty( $rule['link_in_headings'] ) ? esc_html__( 'Allowed', 'acetennis-internal-links' ) : esc_html__( 'Blocked', 'acetennis-internal-links' ); ?></td>
					<td><?php echo esc_html( (string) $rule['max_links_per_source'] ); ?></td>
					<td><a href="<?php echo esc_url( $plugin_url ); ?>"><?php esc_html_e( 'Edit in plugin', 'acetennis-internal-links' ); ?></a></td>
				</tr>
			<?php endforeach; endif; ?>
			</tbody></table>
		</div>
		<?php
	}

	public static function render_add_new_page() {
		$target_post_id = isset( $_GET['target_post_id'] ) ? (int) $_GET['target_post_id'] : 0;
		$rule = $target_post_id ? self::get_rule_or_default( $target_post_id ) : self::get_default_rule( 0 );
		$defaults = self::get_settings();
		$selected_types = ! empty( $rule['source_post_types'] ) ? $rule['source_post_types'] : $defaults['default_source_post_types'];
		$keywords = ! empty( $rule['keywords'] ) ? implode( "\n", $rule['keywords'] ) : '';
		$available_targets = self::get_available_target_posts();
		$available_sources = self::get_source_post_types();
		$selected_target_label = '';
		if ( $target_post_id > 0 ) { foreach ( $available_targets as $post ) { if ( (int) $post->ID === $target_post_id ) { $selected_target_label = sprintf( '%s (%s)', get_the_title( $post ), $post->post_type ); break; } } }
		?>
		<div class="wrap">
			<h1><?php echo $target_post_id ? esc_html__( 'Edit Internal Link Rule', 'acetennis-internal-links' ) : esc_html__( 'Add Internal Link Rule', 'acetennis-internal-links' ); ?></h1>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<?php wp_nonce_field( 'acetennis_internal_links_admin_action', 'acetennis_internal_links_admin_nonce' ); ?>
				<input type="hidden" name="action" value="acetennis_internal_links_save_rule">
				<table class="form-table" role="presentation"><tbody>
				<tr><th scope="row"><label for="ail_target_post_label"><?php esc_html_e( 'Target page', 'acetennis-internal-links' ); ?></label></th><td>
					<input type="hidden" id="ail_target_post_id" name="target_post_id" value="<?php echo esc_attr( (string) $target_post_id ); ?>">
					<input type="text" id="ail_target_post_label" list="ail-target-posts" class="regular-text" value="<?php echo esc_attr( $selected_target_label ); ?>" placeholder="Start typing page title..." autocomplete="off" required>
					<datalist id="ail-target-posts"><?php foreach ( $available_targets as $post ) : ?><option value="<?php echo esc_attr( sprintf( '%s (%s)', get_the_title( $post ), $post->post_type ) ); ?>" data-post-id="<?php echo esc_attr( (string) $post->ID ); ?>"></option><?php endforeach; ?></datalist>
					<p class="description"><?php esc_html_e( 'Start typing and choose the target page, post, or wiki entry from the filtered list.', 'acetennis-internal-links' ); ?></p>
				</td></tr>
				<tr><th scope="row"><label for="ail_keywords"><?php esc_html_e( 'Keywords', 'acetennis-internal-links' ); ?></label></th><td><textarea id="ail_keywords" name="acetennis_internal_links_keywords" rows="8" class="large-text" placeholder="one phrase per line"><?php echo esc_textarea( $keywords ); ?></textarea><p class="description"><?php esc_html_e( 'One keyword or phrase per line.', 'acetennis-internal-links' ); ?></p></td></tr>
				<tr><th scope="row"><?php esc_html_e( 'Search on post types', 'acetennis-internal-links' ); ?></th><td><?php foreach ( $available_sources as $post_type => $label ) : ?><label style="display:block;margin-bottom:4px;"><input type="checkbox" name="acetennis_internal_links_source_types[]" value="<?php echo esc_attr( $post_type ); ?>" <?php checked( in_array( $post_type, $selected_types, true ) ); ?>><?php echo esc_html( $label ); ?></label><?php endforeach; ?></td></tr>
				<tr><th scope="row"><?php esc_html_e( 'Options', 'acetennis-internal-links' ); ?></th><td>
					<label style="display:block;margin-bottom:6px;"><input type="checkbox" name="acetennis_internal_links_enabled" value="1" <?php checked( ! empty( $rule['enabled'] ) ); ?>><?php esc_html_e( 'Rule is active', 'acetennis-internal-links' ); ?></label>
					<label style="display:block;margin-bottom:6px;"><input type="checkbox" name="acetennis_internal_links_case_sensitive" value="1" <?php checked( ! empty( $rule['case_sensitive'] ) ); ?>><?php esc_html_e( 'Match case exactly', 'acetennis-internal-links' ); ?></label>
					<label style="display:block;margin-bottom:6px;"><input type="checkbox" name="acetennis_internal_links_headings" value="1" <?php checked( ! empty( $rule['link_in_headings'] ) ); ?>><?php esc_html_e( 'Allow links inside headings (h1-h6)', 'acetennis-internal-links' ); ?></label>
					<label for="ail_max_links"><?php esc_html_e( 'Max links per source page', 'acetennis-internal-links' ); ?></label><br>
					<input id="ail_max_links" name="acetennis_internal_links_max" type="number" min="1" max="20" value="<?php echo esc_attr( (int) $rule['max_links_per_source'] ); ?>">
				</td></tr>
				</tbody></table>
				<?php submit_button( $target_post_id ? __( 'Update Rule', 'acetennis-internal-links' ) : __( 'Create Rule', 'acetennis-internal-links' ) ); ?>
			</form>
		</div>
		<script>document.addEventListener('DOMContentLoaded',function(){var labelInput=document.getElementById('ail_target_post_label');var hiddenInput=document.getElementById('ail_target_post_id');var options=document.querySelectorAll('#ail-target-posts option');var map={};if(!labelInput||!hiddenInput)return;options.forEach(function(option){map[option.value]=option.getAttribute('data-post-id');});function syncTargetId(){hiddenInput.value=map[labelInput.value]||'';}labelInput.addEventListener('input',syncTargetId);if(labelInput.form){labelInput.form.addEventListener('submit',function(event){syncTargetId();if(!hiddenInput.value){event.preventDefault();labelInput.focus();alert('Choose a page from the list.');}});}});</script>
		<?php
	}

	public static function render_settings_page() {
		$settings = self::get_settings(); $available_sources = self::get_source_post_types(); ?>
		<div class="wrap"><h1><?php esc_html_e( 'Internal Links Settings', 'acetennis-internal-links' ); ?></h1>
		<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
		<?php wp_nonce_field( 'acetennis_internal_links_settings_action', 'acetennis_internal_links_settings_nonce' ); ?>
		<input type="hidden" name="action" value="acetennis_internal_links_save_settings">
		<table class="form-table" role="presentation"><tbody>
		<tr><th scope="row"><?php esc_html_e( 'Default source post types', 'acetennis-internal-links' ); ?></th><td><?php foreach ( $available_sources as $post_type => $label ) : ?><label style="display:block;margin-bottom:4px;"><input type="checkbox" name="default_source_post_types[]" value="<?php echo esc_attr( $post_type ); ?>" <?php checked( in_array( $post_type, $settings['default_source_post_types'], true ) ); ?>><?php echo esc_html( $label ); ?></label><?php endforeach; ?></td></tr>
		<tr><th scope="row"><?php esc_html_e( 'Defaults', 'acetennis-internal-links' ); ?></th><td>
		<label style="display:block;margin-bottom:6px;"><input type="checkbox" name="default_case_sensitive" value="1" <?php checked( ! empty( $settings['default_case_sensitive'] ) ); ?>><?php esc_html_e( 'Case sensitive by default', 'acetennis-internal-links' ); ?></label>
		<label style="display:block;margin-bottom:6px;"><input type="checkbox" name="default_link_in_headings" value="1" <?php checked( ! empty( $settings['default_link_in_headings'] ) ); ?>><?php esc_html_e( 'Allow links in headings by default', 'acetennis-internal-links' ); ?></label>
        <label for="default_max_links_per_source"><?php esc_html_e( 'Default max links per source page', 'acetennis-internal-links' ); ?></label><br>
        <input id="default_max_links_per_source" name="default_max_links_per_source" type="number" min="1" max="20" value="<?php echo esc_attr( (string) $settings['default_max_links_per_source'] ); ?>"><br><br>
        <label for="min_chars_between_same_link"><?php esc_html_e( 'Minimum characters between identical links', 'acetennis-internal-links' ); ?></label><br>
        <input id="min_chars_between_same_link" name="min_chars_between_same_link" type="number" min="0" max="5000" value="<?php echo esc_attr( (string) $settings['min_chars_between_same_link'] ); ?>"></td></tr>
		</tbody></table>
		<?php submit_button( __( 'Save Settings', 'acetennis-internal-links' ) ); ?></form></div><?php
	}

	public static function handle_rule_form() {
		if ( ! current_user_can( 'edit_pages' ) ) {
			wp_die( esc_html__( 'You do not have permission to edit internal links.', 'acetennis-internal-links' ) );
		}
		check_admin_referer( 'acetennis_internal_links_admin_action', 'acetennis_internal_links_admin_nonce' );
		$post_id = isset( $_POST['target_post_id'] ) ? (int) $_POST['target_post_id'] : 0;
		if ( $post_id <= 0 ) {
			wp_safe_redirect( admin_url( 'admin.php?page=' . self::ADD_NEW_SLUG ) );
			exit;
		}
		$data = self::sanitize_rule_payload(array(
			'target_post_id'       => $post_id,
			'enabled'              => ! empty( $_POST['acetennis_internal_links_enabled'] ),
			'keywords'             => isset( $_POST['acetennis_internal_links_keywords'] ) ? wp_unslash( $_POST['acetennis_internal_links_keywords'] ) : '',
			'case_sensitive'       => ! empty( $_POST['acetennis_internal_links_case_sensitive'] ),
			'link_in_headings'     => ! empty( $_POST['acetennis_internal_links_headings'] ),
			'max_links_per_source' => isset( $_POST['acetennis_internal_links_max'] ) ? (int) $_POST['acetennis_internal_links_max'] : 1,
			'source_post_types'    => isset( $_POST['acetennis_internal_links_source_types'] ) ? (array) wp_unslash( $_POST['acetennis_internal_links_source_types'] ) : array(),
		));
		if ( empty( $data['enabled'] ) || empty( $data['keywords'] ) ) {
			self::delete_rule_by_post_id( $post_id );
		} else {
			self::upsert_rule( $data );
		}
		wp_safe_redirect( admin_url( 'admin.php?page=' . self::MENU_SLUG ) );
		exit;
	}

	public static function handle_settings_form() {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( esc_html__( 'You do not have permission to edit settings.', 'acetennis-internal-links' ) );
		}
		check_admin_referer( 'acetennis_internal_links_settings_action', 'acetennis_internal_links_settings_nonce' );
		$source_types = isset( $_POST['default_source_post_types'] ) ? array_map( 'sanitize_key', (array) wp_unslash( $_POST['default_source_post_types'] ) ) : array();
		$source_types = array_values( array_intersect( $source_types, array_keys( self::get_source_post_types() ) ) );
		if ( empty( $source_types ) ) {
			$source_types = self::get_default_settings()['default_source_post_types'];
		}
		$settings = array(
			'default_source_post_types'    => $source_types,
			'default_case_sensitive'       => ! empty( $_POST['default_case_sensitive'] ) ? 1 : 0,
			'default_link_in_headings'     => ! empty( $_POST['default_link_in_headings'] ) ? 1 : 0,
			'default_max_links_per_source' => isset( $_POST['default_max_links_per_source'] ) ? max( 1, min( 20, (int) $_POST['default_max_links_per_source'] ) ) : 1,
			'min_chars_between_same_link'  => isset( $_POST['min_chars_between_same_link'] ) ? max( 0, min( 5000, (int) $_POST['min_chars_between_same_link'] ) ) : 300,
		);
		update_option( self::SETTINGS_OPTION, $settings );
		wp_safe_redirect( admin_url( 'admin.php?page=' . self::SETTINGS_SLUG ) );
		exit;
	}

	public static function filter_content( $content ) {
		if ( is_admin() || ! is_singular() || '' === trim( $content ) ) {
			return $content;
		}
		$post = get_queried_object();
		if ( ! ( $post instanceof WP_Post ) ) {
			return $content;
		}
		$rules = self::get_applicable_rules( $post );
		if ( empty( $rules ) ) {
			return $content;
		}
		$processed = self::replace_keywords_in_html( $content, $rules );
		return $processed ? $processed : $content;
	}

	private static function replace_keywords_in_html( $content, $rules ) {
		libxml_use_internal_errors( true );
		self::sort_rules_by_keyword_priority( $rules );
		$dom = new DOMDocument( '1.0', 'UTF-8' );
		$html = '<?xml encoding="utf-8" ?><div id="ail-root">' . $content . '</div>';
		if ( ! $dom->loadHTML( $html, LIBXML_HTML_NOIMPLIED | LIBXML_HTML_NODEFDTD ) ) {
			return $content;
		}
		$xpath = new DOMXPath( $dom );
		$global_text_offset = 0;
		$last_link_positions = array();
		foreach ( $rules as $rule ) {
			$remaining = max( 1, (int) $rule['max_links_per_source'] );
			$text_nodes = $xpath->query( self::build_xpath_query( ! empty( $rule['link_in_headings'] ) ) );
			if ( ! $text_nodes ) {
				continue;
			}
			foreach ( $text_nodes as $text_node ) {
				if ( $remaining <= 0 ) {
					break;
				}
				$replaced = self::replace_keywords_in_text_node( $dom, $text_node, $rule, $global_text_offset, $last_link_positions );
				if ( $replaced > 0 ) {
					$remaining -= $replaced;
				}
			}
		}
		$root = $dom->getElementById( 'ail-root' );
		if ( ! $root ) return $content;
		$output = '';
		foreach ( $root->childNodes as $child ) { $output .= $dom->saveHTML( $child ); }
		libxml_clear_errors();
		return $output;
	}

	private static function replace_keywords_in_text_node( DOMDocument $dom, DOMNode $text_node, $rule, &$global_text_offset, &$last_link_positions ) {
		$text = $text_node->nodeValue;
		$text_length = function_exists( 'mb_strlen' ) ? mb_strlen( $text, 'UTF-8' ) : strlen( $text );
		if ( '' === trim( $text ) ) {
			$global_text_offset += $text_length;
			return 0;
		}
		$keywords = self::decode_json_list( $rule['keywords'] );
		$flags = ! empty( $rule['case_sensitive'] ) ? 'u' : 'iu';
		$settings = self::get_settings();
		$min_distance = max( 0, (int) $settings['min_chars_between_same_link'] );
		foreach ( $keywords as $keyword ) {
			$pattern = '/(?<![\\p{L}\\p{N}_])(' . preg_quote( $keyword, '/' ) . ')(?![\\p{L}\\p{N}_])/' . $flags;
			if ( ! preg_match( $pattern, $text, $matches, PREG_OFFSET_CAPTURE ) ) {
				continue;
			}
			$match_text = $matches[1][0];
			$match_offset = (int) $matches[1][1];
			$match_length = strlen( $match_text );
			$match_char_offset = function_exists( 'mb_strlen' ) ? mb_strlen( substr( $text, 0, $match_offset ), 'UTF-8' ) : strlen( substr( $text, 0, $match_offset ) );
			$absolute_char_offset = $global_text_offset + $match_char_offset;
			$target_key = (string) (int) $rule['target_post_id'];
			if ( isset( $last_link_positions[ $target_key ] ) && ( $absolute_char_offset - $last_link_positions[ $target_key ] ) < $min_distance ) {
				continue;
			}
			$before = substr( $text, 0, $match_offset );
			$after = substr( $text, $match_offset + $match_length );
			$fragment = $dom->createDocumentFragment();
			if ( '' !== $before ) $fragment->appendChild( $dom->createTextNode( $before ) );
			$link = $dom->createElement( 'a', $match_text );
			$link->setAttribute( 'href', esc_url( $rule['target_url'] ) );
			$link->setAttribute( 'data-ail', '1' );
			$fragment->appendChild( $link );
			if ( '' !== $after ) $fragment->appendChild( $dom->createTextNode( $after ) );
			if ( $text_node->parentNode ) $text_node->parentNode->replaceChild( $fragment, $text_node );
			$last_link_positions[ $target_key ] = $absolute_char_offset;
			$global_text_offset += $text_length;
			return 1;
		}
		$global_text_offset += $text_length;
		return 0;
	}

	private static function build_xpath_query( $include_headings ) {
		$excluded = array( 'a', 'script', 'style', 'code', 'pre', 'textarea', 'button' );
		if ( ! $include_headings ) $excluded = array_merge( $excluded, array( 'h1', 'h2', 'h3', 'h4', 'h5', 'h6' ) );
		$conditions = array();
		foreach ( $excluded as $tag ) { $conditions[] = 'not(ancestor::' . $tag . ')'; }
		return '//div[@id="ail-root"]//text()[' . implode( ' and ', $conditions ) . ']';
	}

	private static function get_applicable_rules( WP_Post $post ) {
		$rules = self::get_rules();
		if ( empty( $rules ) ) return array();
		$applicable = array();
		foreach ( $rules as $rule ) {
			$source_types = self::decode_json_list( $rule['source_post_types'] );
			if ( empty( $source_types ) || ! in_array( $post->post_type, $source_types, true ) ) continue;
			if ( (int) $rule['target_post_id'] === (int) $post->ID ) continue;
			$applicable[] = $rule;
		}
		return $applicable;
	}

	private static function sanitize_rule_payload( $data ) {
		$post_id = (int) $data['target_post_id'];
		$defaults = self::get_settings();
		$keywords = self::normalize_keywords( is_array( $data['keywords'] ) ? implode( "\n", $data['keywords'] ) : (string) $data['keywords'] );
		$types = is_array( $data['source_post_types'] ) ? array_map( 'sanitize_key', $data['source_post_types'] ) : array();
		$types = array_values( array_intersect( $types, array_keys( self::get_source_post_types() ) ) );
		if ( empty( $types ) ) $types = $defaults['default_source_post_types'];
		return array(
			'enabled'              => ! empty( $data['enabled'] ),
			'target_post_id'       => $post_id,
			'target_url'           => (string) get_permalink( $post_id ),
			'keywords'             => $keywords,
			'source_post_types'    => $types,
			'case_sensitive'       => ! empty( $data['case_sensitive'] ) ? 1 : 0,
			'link_in_headings'     => ! empty( $data['link_in_headings'] ) ? 1 : 0,
			'max_links_per_source' => max( 1, min( 20, (int) $data['max_links_per_source'] ) ),
		);
	}

	private static function normalize_keywords( $raw ) {
		$lines = preg_split( '/\r\n|\r|\n/', (string) $raw );
		$lines = array_map( 'trim', (array) $lines );
		$lines = array_filter( $lines );
		$lines = array_values( array_unique( $lines ) );
		usort( $lines, array( __CLASS__, 'compare_keywords_by_priority' ) );
		return $lines;
	}

	private static function compare_keywords_by_priority( $left, $right ) {
		$left_length = function_exists( 'mb_strlen' ) ? mb_strlen( $left, 'UTF-8' ) : strlen( $left );
		$right_length = function_exists( 'mb_strlen' ) ? mb_strlen( $right, 'UTF-8' ) : strlen( $right );
		if ( $left_length === $right_length ) {
			return strcasecmp( $left, $right );
		}
		return $right_length <=> $left_length;
	}

	private static function sort_rules_by_keyword_priority( &$rules ) {
		usort( $rules, function ( $left, $right ) {
			$left_keywords = self::decode_json_list( $left['keywords'] );
			$right_keywords = self::decode_json_list( $right['keywords'] );
			$left_max = 0;
			$right_max = 0;
			foreach ( $left_keywords as $keyword ) {
				$length = function_exists( 'mb_strlen' ) ? mb_strlen( $keyword, 'UTF-8' ) : strlen( $keyword );
				if ( $length > $left_max ) { $left_max = $length; }
			}
			foreach ( $right_keywords as $keyword ) {
				$length = function_exists( 'mb_strlen' ) ? mb_strlen( $keyword, 'UTF-8' ) : strlen( $keyword );
				if ( $length > $right_max ) { $right_max = $length; }
			}
			if ( $left_max === $right_max ) {
				return (int) $left['target_post_id'] <=> (int) $right['target_post_id'];
			}
			return $right_max <=> $left_max;
		} );
	}

	private static function get_rule_or_default( $post_id ) {
		$rule = self::get_rule_by_post_id( $post_id );
		if ( $rule ) {
			return array(
				'enabled'              => ! empty( $rule['status'] ) && 'active' === $rule['status'],
				'target_post_id'       => (int) $post_id,
				'target_url'           => (string) get_permalink( $post_id ),
				'keywords'             => self::decode_json_list( $rule['keywords'] ),
				'source_post_types'    => self::decode_json_list( $rule['source_post_types'] ),
				'case_sensitive'       => ! empty( $rule['case_sensitive'] ) ? 1 : 0,
				'link_in_headings'     => ! empty( $rule['link_in_headings'] ) ? 1 : 0,
				'max_links_per_source' => ! empty( $rule['max_links_per_source'] ) ? (int) $rule['max_links_per_source'] : self::get_default_settings()['default_max_links_per_source'],
			);
		}
		return self::get_default_rule( $post_id );
	}

	private static function get_default_rule( $post_id ) {
		$defaults = self::get_settings();
		return array(
			'enabled'              => false,
			'target_post_id'       => (int) $post_id,
			'target_url'           => $post_id ? (string) get_permalink( $post_id ) : '',
			'keywords'             => array(),
			'source_post_types'    => $defaults['default_source_post_types'],
			'case_sensitive'       => ! empty( $defaults['default_case_sensitive'] ) ? 1 : 0,
			'link_in_headings'     => ! empty( $defaults['default_link_in_headings'] ) ? 1 : 0,
			'max_links_per_source' => (int) $defaults['default_max_links_per_source'],
		);
	}

	private static function get_rules() {
		global $wpdb;
		$table_name = self::get_table_name();
		$sql = "SELECT * FROM {$table_name} WHERE status = %s ORDER BY updated_at DESC";
		return $wpdb->get_results( $wpdb->prepare( $sql, 'active' ), ARRAY_A );
	}

	private static function get_rule_by_post_id( $post_id ) {
		global $wpdb;
		$table_name = self::get_table_name();
		$sql = "SELECT * FROM {$table_name} WHERE target_post_id = %d LIMIT 1";
		$result = $wpdb->get_row( $wpdb->prepare( $sql, $post_id ), ARRAY_A );
		return $result ? $result : null;
	}

	private static function upsert_rule( $data ) {
		global $wpdb;
		$table_name = self::get_table_name();
		$existing = self::get_rule_by_post_id( (int) $data['target_post_id'] );
		$now = current_time( 'mysql' );
		$row = array(
			'target_post_id'       => (int) $data['target_post_id'],
			'target_url'           => (string) $data['target_url'],
			'keywords'             => wp_json_encode( $data['keywords'] ),
			'source_post_types'    => wp_json_encode( $data['source_post_types'] ),
			'case_sensitive'       => (int) $data['case_sensitive'],
			'link_in_headings'     => (int) $data['link_in_headings'],
			'max_links_per_source' => (int) $data['max_links_per_source'],
			'status'               => 'active',
			'updated_at'           => $now,
		);
		if ( $existing ) { $wpdb->update( $table_name, $row, array( 'target_post_id' => (int) $data['target_post_id'] ) ); return; }
		$row['created_at'] = $now;
		$wpdb->insert( $table_name, $row );
	}

	private static function delete_rule_by_post_id( $post_id ) {
		global $wpdb;
		$wpdb->delete( self::get_table_name(), array( 'target_post_id' => $post_id ) );
	}

	private static function decode_json_list( $value ) {
		$decoded = json_decode( (string) $value, true );
		return is_array( $decoded ) ? array_values( array_filter( $decoded, 'is_string' ) ) : array();
	}

	private static function get_settings() {
		$settings = get_option( self::SETTINGS_OPTION, array() );
		return wp_parse_args( $settings, self::get_default_settings() );
	}

	private static function get_default_settings() {
		$defaults = array( 'default_source_post_types' => array( 'page', 'post' ), 'default_case_sensitive' => 0, 'default_link_in_headings' => 0, 'default_max_links_per_source' => 1, 'min_chars_between_same_link' => 300 );
		if ( post_type_exists( 'wiki' ) ) $defaults['default_source_post_types'][] = 'wiki';
		return $defaults;
	}

	private static function get_available_target_posts() {
		return get_posts( array( 'post_type' => self::get_target_post_types(), 'post_status' => array( 'publish', 'draft', 'private' ), 'posts_per_page' => -1, 'orderby' => 'title', 'order' => 'ASC' ) );
	}

	private static function get_target_post_types() {
		$post_types = array( 'page', 'post' );
		if ( post_type_exists( 'wiki' ) ) $post_types[] = 'wiki';
		return $post_types;
	}

	private static function get_source_post_types() {
		$types = array( 'page' => __( 'Pages', 'acetennis-internal-links' ), 'post' => __( 'Posts', 'acetennis-internal-links' ) );
		if ( post_type_exists( 'wiki' ) ) $types['wiki'] = __( 'Wiki', 'acetennis-internal-links' );
		return $types;
	}

	private static function get_table_name() {
		global $wpdb;
		return $wpdb->prefix . self::TABLE_SLUG;
	}
}

Acetennis_Internal_Links::init();
