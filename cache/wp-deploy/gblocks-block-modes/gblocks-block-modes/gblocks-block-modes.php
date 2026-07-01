<?php
/**
 * Plugin Name: GBlocks Block Modes
 * Description: Adds configurable Gutenberg block mode controls and stores mode definitions in a custom table.
 * Version: 1.1.0
 * Author: Codex
 * Text Domain: gblocks-block-modes
 *
 * @package GBlocksBlockModes
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'GBM_PLUGIN_VERSION', '1.1.0' );
define( 'GBM_PLUGIN_FILE', __FILE__ );
define( 'GBM_PLUGIN_DIR', plugin_dir_path( __FILE__ ) );
define( 'GBM_PLUGIN_URL', plugin_dir_url( __FILE__ ) );

/**
 * Return plugin table name.
 *
 * @return string
 */
function gbm_get_table_name() {
	global $wpdb;

	return $wpdb->prefix . 'gblocks_block_modes';
}

/**
 * Return schema for plugin table.
 *
 * @return string
 */
function gbm_get_table_schema() {
	global $wpdb;

	$table_name      = gbm_get_table_name();
	$charset_collate = $wpdb->get_charset_collate();

	return "CREATE TABLE {$table_name} (
		id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
		block_name varchar(191) NOT NULL,
		control_label varchar(191) NOT NULL,
		option_label varchar(191) NOT NULL,
		option_class varchar(191) NOT NULL,
		sort_order int(11) NOT NULL DEFAULT 0,
		is_active tinyint(1) NOT NULL DEFAULT 1,
		PRIMARY KEY  (id),
		UNIQUE KEY unique_block_option (block_name, option_class),
		KEY block_name (block_name),
		KEY is_active (is_active),
		KEY sort_order (sort_order)
	) {$charset_collate};";
}

/**
 * Check whether plugin table exists.
 *
 * @return bool
 */
function gbm_has_table() {
	global $wpdb;

	$table_name = gbm_get_table_name();
	$found      = $wpdb->get_var( $wpdb->prepare( 'SHOW TABLES LIKE %s', $table_name ) );

	return $found === $table_name;
}

/**
 * Return default block modes.
 *
 * @return array<int, array<string, int|string>>
 */
function gbm_get_default_modes() {
	return array(
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => '2 в ряд', 'option_class' => 'gbm-grid-2-mob', 'sort_order' => 10, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Слайдер только на мобильном', 'option_class' => 'slider-mobile', 'sort_order' => 20, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Слайдер всегда', 'option_class' => 'slider-all', 'sort_order' => 30, 'is_active' => 1 ),
		array( 'block_name' => 'global/all', 'control_label' => 'Общие настройки', 'option_label' => 'Скрыть на мобильных', 'option_class' => 'mobile-hide', 'sort_order' => 40, 'is_active' => 1 ),
		array( 'block_name' => 'core/gallery', 'control_label' => 'Режим галереи', 'option_label' => 'Горизонтальный скролл', 'option_class' => 'scroll-row', 'sort_order' => 8, 'is_active' => 1 ),
		array( 'block_name' => 'core/gallery', 'control_label' => 'Режим галереи', 'option_label' => 'Слайдер на всех устройствах', 'option_class' => 'slider-all', 'sort_order' => 20, 'is_active' => 1 ),
		array( 'block_name' => 'core/gallery', 'control_label' => 'Режим галереи', 'option_label' => 'Слайдер только на мобильном', 'option_class' => 'slider-mobile', 'sort_order' => 30, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Горизонтальный скролл', 'option_class' => 'scroll-row', 'sort_order' => 10, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Горизонтальный скролл мини', 'option_class' => 'scroll-row-mini', 'sort_order' => 10, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Слайдер десктоп 2 слайда', 'option_class' => 'slider-pc-2', 'sort_order' => 25, 'is_active' => 1 ),
		array( 'block_name' => 'core/group-grid', 'control_label' => 'Режим сетки', 'option_label' => 'Слайдер десктоп 3 слайда', 'option_class' => 'slider-pc-3', 'sort_order' => 26, 'is_active' => 1 ),
		array( 'block_name' => 'core/gallery', 'control_label' => 'Режим галереи', 'option_label' => 'Слайдер десктоп 3 слайда', 'option_class' => 'slider-pc-3', 'sort_order' => 10, 'is_active' => 1 ),
		array( 'block_name' => 'core/gallery', 'control_label' => 'Режим галереи', 'option_label' => 'Слайдер десктоп 2 слайда', 'option_class' => 'slider-pc-2', 'sort_order' => 10, 'is_active' => 1 ),
		array( 'block_name' => 'core/quote', 'control_label' => 'Режим цитаты', 'option_label' => 'Цитата с акцентом', 'option_class' => 'quote-accent', 'sort_order' => 10, 'is_active' => 1 ),
	);
}

/**
 * Seed default rows.
 *
 * @return void
 */
function gbm_seed_default_modes() {
	global $wpdb;

	$table_name = gbm_get_table_name();

	foreach ( gbm_get_default_modes() as $row ) {
		$wpdb->replace(
			$table_name,
			$row,
			array( '%s', '%s', '%s', '%s', '%d', '%d' )
		);
	}
}

/**
 * Upgrade old mode names to new canonical ones.
 *
 * @return void
 */
function gbm_migrate_legacy_mode_names() {
	global $wpdb;

	if ( ! gbm_has_table() ) {
		return;
	}

	$table_name = gbm_get_table_name();

	// slider-mini → scroll-row-mini
	$wpdb->update(
		$table_name,
		array(
			'option_class' => 'scroll-row-mini',
			'option_label' => 'Горизонтальный скролл мини',
		),
		array(
			'option_class' => 'slider-mini',
		),
		array( '%s', '%s' ),
		array( '%s' )
	);

	// mobile-stack-2 → gbm-grid-2-mob
	$wpdb->update(
		$table_name,
		array(
			'option_class' => 'gbm-grid-2-mob',
			'option_label' => '2 в ряд',
		),
		array(
			'option_class' => 'mobile-stack-2',
		),
		array( '%s', '%s' ),
		array( '%s' )
	);
}

/**
 * Activate plugin.
 *
 * @return void
 */
function gbm_activate_plugin() {
	require_once ABSPATH . 'wp-admin/includes/upgrade.php';

	dbDelta( gbm_get_table_schema() );
	gbm_migrate_legacy_mode_names();
	gbm_seed_default_modes();
}
register_activation_hook( __FILE__, 'gbm_activate_plugin' );

/**
 * Keep schema and defaults in sync on admin requests.
 *
 * @return void
 */
function gbm_maybe_upgrade_plugin() {
	if ( ! is_admin() ) {
		return;
	}

	if ( ! gbm_has_table() ) {
		return;
	}

	gbm_migrate_legacy_mode_names();
}
add_action( 'admin_init', 'gbm_maybe_upgrade_plugin' );

/**
 * Sanitize block name.
 *
 * @param string $block_name Raw block name.
 * @return string
 */
function gbm_sanitize_block_name( $block_name ) {
	return (string) preg_replace( '/[^a-z0-9_\/-]/i', '', (string) $block_name );
}

/**
 * Sanitize CSS class name.
 *
 * @param string $class_name Raw class name.
 * @return string
 */
function gbm_sanitize_option_class( $class_name ) {
	$class_name = sanitize_html_class( (string) $class_name );

	return (string) preg_replace( '/[^a-z0-9_-]/i', '', $class_name );
}

/**
 * Return registered Gutenberg blocks.
 *
 * @return array<string, string>
 */
function gbm_get_registered_blocks() {
	if ( ! class_exists( 'WP_Block_Type_Registry' ) ) {
		return array();
	}

	$registry = WP_Block_Type_Registry::get_instance()->get_all_registered();
	$blocks   = array();

	foreach ( $registry as $name => $block_type ) {
		$title = ! empty( $block_type->title ) ? $block_type->title : $name;
		$label = sprintf( '%1$s — %2$s', $title, $name );
		$blocks[ $name ] = $label;
	}

	if ( isset( $blocks['core/group'] ) ) {
		$blocks['core/group-grid'] = 'Группа (Grid) — core/group-grid';
	}

	$blocks['global/all'] = 'Все блоки — global/all';

	asort( $blocks );

	return $blocks;
}

/**
 * Return configured rows.
 *
 * @param bool $active_only Whether to return only active rows.
 * @return array<int, object>
 */
function gbm_get_mode_rows( $active_only = false ) {
	global $wpdb;

	if ( ! gbm_has_table() ) {
		return array();
	}

	$table_name = gbm_get_table_name();
	$sql        = "SELECT * FROM {$table_name}";

	if ( $active_only ) {
		$sql .= ' WHERE is_active = 1';
	}

	$sql .= ' ORDER BY block_name ASC, sort_order ASC, id ASC';

	return $wpdb->get_results( $sql ); // phpcs:ignore WordPress.DB.PreparedSQL.NotPrepared
}

/**
 * Build config for editor script.
 *
 * @return array<string, array<string, mixed>>
 */
function gbm_get_editor_config() {
	$rows   = gbm_get_mode_rows( true );
	$config = array();

	foreach ( $rows as $row ) {
		if ( empty( $config[ $row->block_name ] ) ) {
			$config[ $row->block_name ] = array(
				'label'          => $row->control_label,
				'managedClasses' => array(),
				'options'        => array(),
			);
		}

		$config[ $row->block_name ]['managedClasses'][] = $row->option_class;
		$config[ $row->block_name ]['options'][]        = array(
			'label'     => $row->option_label,
			'className' => $row->option_class,
		);
	}

	foreach ( $config as $block_name => $block_config ) {
		$config[ $block_name ]['managedClasses'] = array_values( array_unique( $block_config['managedClasses'] ) );
	}

	return $config;
}

/**
 * Register plugin admin page.
 *
 * @return void
 */
function gbm_register_admin_menu() {
	add_menu_page(
		'Режимы блоков',
		'Режимы блоков',
		'manage_options',
		'gblocks-block-modes',
		'gbm_render_admin_page',
		'dashicons-screenoptions',
		58
	);
}
add_action( 'admin_menu', 'gbm_register_admin_menu' );

/**
 * Enqueue admin assets.
 *
 * @param string $hook_suffix Current admin hook.
 * @return void
 */
function gbm_enqueue_admin_assets( $hook_suffix ) {
	if ( 'toplevel_page_gblocks-block-modes' !== $hook_suffix ) {
		return;
	}

	$admin_asset_file = GBM_PLUGIN_DIR . 'assets/admin.js';
	$admin_asset_url  = GBM_PLUGIN_URL . 'assets/admin.js';
	$admin_version    = file_exists( $admin_asset_file ) ? filemtime( $admin_asset_file ) : GBM_PLUGIN_VERSION;

	wp_enqueue_script( 'gbm-admin-page', $admin_asset_url, array(), $admin_version, true );
	wp_localize_script(
		'gbm-admin-page',
		'gbmAdminData',
		array(
			'ajaxUrl'     => admin_url( 'admin-ajax.php' ),
			'blockLabels' => gbm_get_registered_blocks(),
			'messages'    => array(
				'created' => 'Режим добавлен.',
				'updated' => 'Режим обновлён.',
				'deleted' => 'Режим удалён.',
				'invalid' => 'Проверьте обязательные поля: блок, название настройки, название режима и CSS-класс.',
				'error'   => 'Не удалось выполнить действие. Повторите попытку.',
			),
			'confirm'     => 'Удалить этот режим?',
		)
	);

	$css = '
		.gbm-admin-page .gbm-intro { max-width: 920px; margin-bottom: 20px; }
		.gbm-admin-page .gbm-card { background: #fff; border: 1px solid #dcdcde; padding: 20px; margin: 0 0 24px; }
		.gbm-admin-page #gbm-ajax-notices { margin: 12px 0; }
		.gbm-admin-page .gbm-card h2 { margin-top: 0; }
		.gbm-admin-page .gbm-table { table-layout: fixed; }
		.gbm-admin-page .gbm-table td,
		.gbm-admin-page .gbm-table th { vertical-align: top; }
		.gbm-admin-page .gbm-table .column-id { width: 56px; }
		.gbm-admin-page .gbm-table .column-actions { width: 190px; }
		.gbm-admin-page .gbm-table .column-active { width: 90px; text-align: center; }
		.gbm-admin-page .gbm-table td > input,
		.gbm-admin-page .gbm-table td > select { width: 100%; box-sizing: border-box; }
		.gbm-admin-page .gbm-table td.column-active > input[type="checkbox"] { width: auto; margin: 0; }
		.gbm-admin-page .gbm-row-actions { display: flex; gap: 8px; align-items: center; justify-content: flex-end; margin: 0; }
		.gbm-admin-page .gbm-save-form,
		.gbm-admin-page .gbm-delete-form { margin: 0; }
		.gbm-admin-page .gbm-table .gbm-row-actions .button { margin: 0; }
		.gbm-admin-page .gbm-modes-group { margin-top: 16px; }
		.gbm-admin-page .gbm-modes-group:first-child { margin-top: 0; }
		.gbm-admin-page .gbm-group-title { margin: 0 0 8px; font-size: 16px; }
		.gbm-admin-page .gbm-is-busy { opacity: 0.6; pointer-events: none; }
		@media (max-width: 1200px) {
			.gbm-admin-page .gbm-row-actions { justify-content: flex-start; }
		}
	';

	wp_register_style( 'gbm-admin-inline', false, array(), GBM_PLUGIN_VERSION );
	wp_enqueue_style( 'gbm-admin-inline' );
	wp_add_inline_style( 'gbm-admin-inline', $css );
}
add_action( 'admin_enqueue_scripts', 'gbm_enqueue_admin_assets' );

/**
 * Build sanitized mode payload from request values.
 *
 * @param array<string, mixed> $request Request values.
 * @return array<string, int|string>
 */
function gbm_get_mode_payload_from_request( $request ) {
	return array(
		'block_name'    => gbm_sanitize_block_name( wp_unslash( $request['block_name'] ?? '' ) ),
		'control_label' => sanitize_text_field( wp_unslash( $request['control_label'] ?? '' ) ),
		'option_label'  => sanitize_text_field( wp_unslash( $request['option_label'] ?? '' ) ),
		'option_class'  => gbm_sanitize_option_class( wp_unslash( $request['option_class'] ?? '' ) ),
		'sort_order'    => isset( $request['sort_order'] ) ? (int) $request['sort_order'] : 0,
		'is_active'     => empty( $request['is_active'] ) ? 0 : 1,
	);
}

/**
 * Validate mode payload.
 *
 * @param array<string, int|string> $payload Mode payload.
 * @return bool
 */
function gbm_is_valid_mode_payload( $payload ) {
	return '' !== $payload['block_name'] && '' !== $payload['control_label'] && '' !== $payload['option_label'] && '' !== $payload['option_class'];
}

/**
 * Return mode row by id.
 *
 * @param int $id Row id.
 * @return object|null
 */
function gbm_get_mode_row_by_id( $id ) {
	global $wpdb;

	if ( ! gbm_has_table() || $id <= 0 ) {
		return null;
	}

	$table_name = gbm_get_table_name();

	return $wpdb->get_row( $wpdb->prepare( "SELECT * FROM {$table_name} WHERE id = %d", $id ) ); // phpcs:ignore WordPress.DB.PreparedSQL.InterpolatedNotPrepared
}

/**
 * Handle mode save.
 *
 * @return void
 */
function gbm_handle_save_mode() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'You are not allowed to do this.', 'gblocks-block-modes' ) );
	}

	check_admin_referer( 'gbm_save_mode' );

	global $wpdb;

	if ( ! gbm_has_table() ) {
		wp_die( esc_html__( 'Block modes table is missing.', 'gblocks-block-modes' ) );
	}

	$table_name = gbm_get_table_name();
	$id         = isset( $_POST['id'] ) ? absint( $_POST['id'] ) : 0;
	$payload    = gbm_get_mode_payload_from_request( $_POST );

	if ( ! gbm_is_valid_mode_payload( $payload ) ) {
		wp_safe_redirect( add_query_arg( array( 'page' => 'gblocks-block-modes', 'message' => 'invalid' ), admin_url( 'admin.php' ) ) );
		exit;
	}

	if ( $id > 0 ) {
		$wpdb->update( $table_name, $payload, array( 'id' => $id ), array( '%s', '%s', '%s', '%s', '%d', '%d' ), array( '%d' ) );
		$message = 'updated';
	} else {
		$wpdb->insert( $table_name, $payload, array( '%s', '%s', '%s', '%s', '%d', '%d' ) );
		$message = 'created';
	}

	wp_safe_redirect( add_query_arg( array( 'page' => 'gblocks-block-modes', 'message' => $message ), admin_url( 'admin.php' ) ) );
	exit;
}
add_action( 'admin_post_gbm_save_mode', 'gbm_handle_save_mode' );

/**
 * Handle mode save over AJAX.
 *
 * @return void
 */
function gbm_ajax_save_mode() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_send_json_error( array( 'message' => esc_html__( 'You are not allowed to do this.', 'gblocks-block-modes' ) ), 403 );
	}

	check_ajax_referer( 'gbm_save_mode' );

	global $wpdb;

	if ( ! gbm_has_table() ) {
		wp_send_json_error( array( 'message' => esc_html__( 'Block modes table is missing.', 'gblocks-block-modes' ) ), 500 );
	}

	$id         = isset( $_POST['id'] ) ? absint( $_POST['id'] ) : 0;
	$table_name = gbm_get_table_name();
	$payload    = gbm_get_mode_payload_from_request( $_POST );

	if ( ! gbm_is_valid_mode_payload( $payload ) ) {
		wp_send_json_error( array( 'message' => 'invalid' ), 400 );
	}

	if ( $id > 0 ) {
		$wpdb->update( $table_name, $payload, array( 'id' => $id ), array( '%s', '%s', '%s', '%s', '%d', '%d' ), array( '%d' ) );
		$status = 'updated';
	} else {
		$wpdb->insert( $table_name, $payload, array( '%s', '%s', '%s', '%s', '%d', '%d' ) );
		$id     = (int) $wpdb->insert_id;
		$status = 'created';
	}

	$row = gbm_get_mode_row_by_id( $id );
	if ( empty( $row ) ) {
		wp_send_json_error( array( 'message' => esc_html__( 'Unable to load saved mode.', 'gblocks-block-modes' ) ), 500 );
	}

	wp_send_json_success(
		array(
			'id'       => $id,
			'status'   => $status,
			'row_html' => gbm_render_mode_row_html( $row, gbm_get_registered_blocks() ),
		)
	);
}
add_action( 'wp_ajax_gbm_save_mode', 'gbm_ajax_save_mode' );

/**
 * Handle mode deletion.
 *
 * @return void
 */
function gbm_handle_delete_mode() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'You are not allowed to do this.', 'gblocks-block-modes' ) );
	}

	check_admin_referer( 'gbm_delete_mode' );

	global $wpdb;

	if ( ! gbm_has_table() ) {
		wp_die( esc_html__( 'Block modes table is missing.', 'gblocks-block-modes' ) );
	}

	$table_name = gbm_get_table_name();
	$id         = isset( $_POST['id'] ) ? absint( $_POST['id'] ) : 0;

	if ( $id > 0 ) {
		$wpdb->delete( $table_name, array( 'id' => $id ), array( '%d' ) );
	}

	wp_safe_redirect( add_query_arg( array( 'page' => 'gblocks-block-modes', 'message' => 'deleted' ), admin_url( 'admin.php' ) ) );
	exit;
}
add_action( 'admin_post_gbm_delete_mode', 'gbm_handle_delete_mode' );

/**
 * Handle mode deletion over AJAX.
 *
 * @return void
 */
function gbm_ajax_delete_mode() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_send_json_error( array( 'message' => esc_html__( 'You are not allowed to do this.', 'gblocks-block-modes' ) ), 403 );
	}

	check_ajax_referer( 'gbm_delete_mode' );

	global $wpdb;

	if ( ! gbm_has_table() ) {
		wp_send_json_error( array( 'message' => esc_html__( 'Block modes table is missing.', 'gblocks-block-modes' ) ), 500 );
	}

	$table_name = gbm_get_table_name();
	$id         = isset( $_POST['id'] ) ? absint( $_POST['id'] ) : 0;

	if ( $id > 0 ) {
		$wpdb->delete( $table_name, array( 'id' => $id ), array( '%d' ) );
	}

	wp_send_json_success( array( 'id' => $id, 'status' => 'deleted' ) );
}
add_action( 'wp_ajax_gbm_delete_mode', 'gbm_ajax_delete_mode' );

/**
 * Render single table row.
 *
 * @param object                $row Mode row.
 * @param array<string, string> $registered_blocks Registered blocks.
 * @return string
 */
function gbm_render_mode_row_html( $row, $registered_blocks ) {
	ob_start();
	$save_form_id   = 'gbm-save-mode-' . (int) $row->id;
	$delete_form_id = 'gbm-delete-mode-' . (int) $row->id;
	?>
	<tr data-row-id="<?php echo (int) $row->id; ?>" data-block-name="<?php echo esc_attr( $row->block_name ); ?>">
		<td class="column-id"><?php echo (int) $row->id; ?></td>
		<td>
			<select name="block_name" form="<?php echo esc_attr( $save_form_id ); ?>" required>
				<?php foreach ( $registered_blocks as $block_name => $block_label ) : ?>
					<option value="<?php echo esc_attr( $block_name ); ?>" <?php selected( $row->block_name, $block_name ); ?>><?php echo esc_html( $block_label ); ?></option>
				<?php endforeach; ?>
			</select>
		</td>
		<td><input type="text" name="control_label" form="<?php echo esc_attr( $save_form_id ); ?>" value="<?php echo esc_attr( $row->control_label ); ?>" required></td>
		<td><input type="text" name="option_label" form="<?php echo esc_attr( $save_form_id ); ?>" value="<?php echo esc_attr( $row->option_label ); ?>" required></td>
		<td><input type="text" name="option_class" form="<?php echo esc_attr( $save_form_id ); ?>" value="<?php echo esc_attr( $row->option_class ); ?>" required></td>
		<td><input type="number" name="sort_order" form="<?php echo esc_attr( $save_form_id ); ?>" value="<?php echo (int) $row->sort_order; ?>"></td>
		<td class="column-active"><input type="checkbox" name="is_active" form="<?php echo esc_attr( $save_form_id ); ?>" value="1" <?php checked( (int) $row->is_active, 1 ); ?>></td>
		<td class="column-actions">
			<div class="gbm-row-actions">
				<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" id="<?php echo esc_attr( $save_form_id ); ?>" class="gbm-save-form">
					<?php wp_nonce_field( 'gbm_save_mode' ); ?>
					<input type="hidden" name="action" value="gbm_save_mode">
					<input type="hidden" name="id" value="<?php echo (int) $row->id; ?>">
					<?php submit_button( 'Сохранить', 'secondary', '', false ); ?>
				</form>
				<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" id="<?php echo esc_attr( $delete_form_id ); ?>" class="gbm-delete-form" onsubmit="return confirm('Удалить этот режим?');">
					<?php wp_nonce_field( 'gbm_delete_mode' ); ?>
					<input type="hidden" name="action" value="gbm_delete_mode">
					<input type="hidden" name="id" value="<?php echo (int) $row->id; ?>">
					<?php submit_button( 'Удалить', 'delete', '', false ); ?>
				</form>
			</div>
		</td>
	</tr>
	<?php

	return (string) ob_get_clean();
}

/**
 * Render admin page.
 *
 * @return void
 */
function gbm_render_admin_page() {
	$rows              = gbm_get_mode_rows( false );
	$message           = isset( $_GET['message'] ) ? sanitize_key( wp_unslash( $_GET['message'] ) ) : '';
	$registered_blocks = gbm_get_registered_blocks();
	$rows_by_block     = array();

	foreach ( $rows as $row ) {
		if ( empty( $rows_by_block[ $row->block_name ] ) ) {
			$rows_by_block[ $row->block_name ] = array();
		}
		$rows_by_block[ $row->block_name ][] = $row;
	}
	?>
	<div class="wrap gbm-admin-page">
		<h1>Режимы блоков</h1>
		<p class="gbm-intro">Плагин хранит конфигурацию режимов в своей таблице. Выбранный режим конкретного блока сохраняется в <code>className</code> самого блока и не перетирает другие пользовательские классы.</p>
		<div id="gbm-ajax-notices"></div>
		<?php if ( 'created' === $message ) : ?><div class="notice notice-success is-dismissible"><p>Режим добавлен.</p></div>
		<?php elseif ( 'updated' === $message ) : ?><div class="notice notice-success is-dismissible"><p>Режим обновлён.</p></div>
		<?php elseif ( 'deleted' === $message ) : ?><div class="notice notice-success is-dismissible"><p>Режим удалён.</p></div>
		<?php elseif ( 'invalid' === $message ) : ?><div class="notice notice-error is-dismissible"><p>Проверьте обязательные поля: блок, название настройки, название режима и CSS-класс.</p></div><?php endif; ?>

		<div class="gbm-card">
			<h2>Добавить режим</h2>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>" id="gbm-add-form" class="gbm-save-form">
				<?php wp_nonce_field( 'gbm_save_mode' ); ?>
				<input type="hidden" name="action" value="gbm_save_mode">
				<table class="form-table" role="presentation">
					<tbody>
						<tr>
							<th scope="row"><label for="gbm-block-name">Блок</label></th>
							<td>
								<select id="gbm-block-name" name="block_name" class="regular-text" required>
									<option value="">Выберите блок</option>
									<?php foreach ( $registered_blocks as $block_name => $block_label ) : ?>
										<option value="<?php echo esc_attr( $block_name ); ?>"><?php echo esc_html( $block_label ); ?></option>
									<?php endforeach; ?>
								</select>
							</td>
						</tr>
						<tr>
							<th scope="row"><label for="gbm-control-label">Название настройки</label></th>
							<td><input id="gbm-control-label" class="regular-text" type="text" name="control_label" placeholder="Режим галереи" required></td>
						</tr>
						<tr>
							<th scope="row"><label for="gbm-option-label">Название режима</label></th>
							<td><input id="gbm-option-label" class="regular-text" type="text" name="option_label" placeholder="Горизонтальный скролл" required></td>
						</tr>
						<tr>
							<th scope="row"><label for="gbm-option-class">CSS-класс</label></th>
							<td><input id="gbm-option-class" class="regular-text" type="text" name="option_class" placeholder="scroll-row" required></td>
						</tr>
						<tr>
							<th scope="row"><label for="gbm-sort-order">Порядок</label></th>
							<td><input id="gbm-sort-order" class="small-text" type="number" name="sort_order" value="10"></td>
						</tr>
						<tr>
							<th scope="row">Активен</th>
							<td><label><input type="checkbox" name="is_active" value="1" checked> Показывать в редакторе</label></td>
						</tr>
					</tbody>
				</table>
				<?php submit_button( 'Добавить режим' ); ?>
			</form>
		</div>

		<div class="gbm-card">
			<h2>Текущие режимы</h2>
			<?php if ( empty( $rows_by_block ) ) : ?>
				<p>Пока ничего не настроено.</p>
			<?php else : ?>
				<div id="gbm-groups">
					<?php foreach ( $rows_by_block as $block_name => $group_rows ) : ?>
						<div class="gbm-modes-group" data-block-name="<?php echo esc_attr( $block_name ); ?>">
							<h3 class="gbm-group-title"><?php echo esc_html( $registered_blocks[ $block_name ] ?? $block_name ); ?></h3>
							<table class="widefat striped gbm-table">
								<thead>
									<tr>
										<th class="column-id">ID</th>
										<th>Блок</th>
										<th>Название настройки</th>
										<th>Название режима</th>
										<th>CSS-класс</th>
										<th>Порядок</th>
										<th class="column-active">Активен</th>
										<th class="column-actions">Действия</th>
									</tr>
								</thead>
								<tbody class="gbm-modes-table-body">
									<?php foreach ( $group_rows as $row ) : ?>
										<?php echo gbm_render_mode_row_html( $row, $registered_blocks ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
									<?php endforeach; ?>
								</tbody>
							</table>
						</div>
					<?php endforeach; ?>
				</div>
			<?php endif; ?>
		</div>
	</div>
	<?php
}

/**
 * Enqueue block editor assets.
 *
 * @return void
 */
function gbm_enqueue_editor_assets() {
	if ( ! gbm_has_table() ) {
		return;
	}

	$asset_file = GBM_PLUGIN_DIR . 'assets/editor.js';
	$asset_url  = GBM_PLUGIN_URL . 'assets/editor.js';
	$version    = file_exists( $asset_file ) ? filemtime( $asset_file ) : GBM_PLUGIN_VERSION;
	$config     = gbm_get_editor_config();

	wp_enqueue_script(
		'gbm-editor-block-modes',
		$asset_url,
		array( 'wp-block-editor', 'wp-blocks', 'wp-components', 'wp-compose', 'wp-element', 'wp-hooks', 'wp-i18n' ),
		$version,
		true
	);

	wp_add_inline_script(
		'gbm-editor-block-modes',
		'window.GBlocksBlockModesConfig = ' . wp_json_encode( $config ) . ';',
		'before'
	);
}
add_action( 'enqueue_block_editor_assets', 'gbm_enqueue_editor_assets' );

