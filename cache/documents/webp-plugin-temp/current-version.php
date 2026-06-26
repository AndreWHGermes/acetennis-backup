<?php
/**
 * Plugin Name: WebP Upload Converter Codex
 * Description: Custom local plugin created for this site. Converts uploaded JPEG/PNG/GIF images (and generated sizes) to WebP and serves WebP URLs when available. No external auto-updates.
 * Version: 1.9.1
 * Author: Codex Custom Build
 * Requires at least: 5.8
 * Requires PHP: 7.4
 * License: GPL-2.0-or-later
 * Text Domain: webp-upload-converter
 */

if (!defined('ABSPATH')) {
    exit;
}

final class WebP_Upload_Converter {
    const OPTION_KEY = 'wuc_settings';
    const MENU_SLUG = 'webp-upload-converter';
    private $current_upload_post_id = 0;

    public function __construct() {
        add_filter('wp_handle_upload_prefilter', array($this, 'rename_uploaded_file'));
        add_filter('rest_request_before_callbacks', array($this, 'capture_rest_upload_context'), 10, 3);
        add_action('add_attachment', array($this, 'handle_new_attachment'), 20);
        add_filter('wp_generate_attachment_metadata', array($this, 'convert_attachment_and_sizes'), 20, 2);
        add_filter('wp_get_attachment_url', array($this, 'filter_attachment_url'), 20, 2);
        add_filter('wp_get_attachment_image_src', array($this, 'filter_attachment_image_src'), 20, 4);
        add_filter('wp_calculate_image_srcset', array($this, 'filter_srcset'), 20, 5);
        add_filter('plugin_action_links_' . plugin_basename(__FILE__), array($this, 'add_plugin_action_links'));

        if (is_admin()) {
            add_action('admin_enqueue_scripts', array($this, 'enqueue_media_js'));
            add_action('post-upload-ui', array($this, 'render_upload_field'));
            add_action('admin_init', array($this, 'register_settings'));
            add_action('admin_menu', array($this, 'register_admin_page'));
            add_filter('attachment_fields_to_edit', array($this, 'add_attachment_actions'), 20, 2);
            add_action('admin_post_wuc_convert_attachment', array($this, 'handle_manual_attachment_conversion'));
            add_action('wp_ajax_wuc_convert_attachment', array($this, 'ajax_convert_attachment'));
            add_action('admin_notices', array($this, 'render_admin_notices'));
        }
    }

    public function register_settings() {
        register_setting(
            self::MENU_SLUG,
            self::OPTION_KEY,
            array(
                'type' => 'array',
                'sanitize_callback' => array($this, 'sanitize_settings'),
                'default' => $this->default_settings(),
            )
        );

        add_settings_section(
            'wuc_section',
            __('WebP Upload Converter', 'webp-upload-converter'),
            array($this, 'render_section_intro'),
            self::MENU_SLUG
        );

        add_settings_field(
            'wuc_enabled',
            __('Enable conversion', 'webp-upload-converter'),
            array($this, 'render_enabled_field'),
            self::MENU_SLUG,
            'wuc_section'
        );

        add_settings_field(
            'wuc_quality',
            __('WebP quality', 'webp-upload-converter'),
            array($this, 'render_quality_field'),
            self::MENU_SLUG,
            'wuc_section'
        );

        add_settings_field(
            'wuc_keep_original',
            __('Keep original image', 'webp-upload-converter'),
            array($this, 'render_keep_original_field'),
            self::MENU_SLUG,
            'wuc_section'
        );

        add_settings_field(
            'wuc_convert_sizes',
            __('Convert generated sizes', 'webp-upload-converter'),
            array($this, 'render_convert_sizes_field'),
            self::MENU_SLUG,
            'wuc_section'
        );

        add_settings_field(
            'wuc_replace_frontend_urls',
            __('Serve WebP on site', 'webp-upload-converter'),
            array($this, 'render_replace_urls_field'),
            self::MENU_SLUG,
            'wuc_section'
        );

        add_settings_field(
            'wuc_auto_rename_by_page',
            __('Auto rename by page title', 'webp-upload-converter'),
            array($this, 'render_auto_rename_field'),
            self::MENU_SLUG,
            'wuc_section'
        );
    }

    public function sanitize_settings($input) {
        $defaults = $this->default_settings();
        $output = is_array($input) ? $input : array();

        return array(
            'enabled' => !empty($output['enabled']) ? 1 : 0,
            'quality' => isset($output['quality']) ? max(10, min(100, (int) $output['quality'])) : $defaults['quality'],
            'keep_original' => !empty($output['keep_original']) ? 1 : 0,
            'convert_sizes' => !empty($output['convert_sizes']) ? 1 : 0,
            'replace_frontend_urls' => !empty($output['replace_frontend_urls']) ? 1 : 0,
            'auto_rename_by_page' => !empty($output['auto_rename_by_page']) ? 1 : 0,
        );
    }

    public function register_admin_page() {
        add_options_page(
            __('WebP Upload Converter Codex', 'webp-upload-converter'),
            __('WebP Converter Codex', 'webp-upload-converter'),
            'manage_options',
            self::MENU_SLUG,
            array($this, 'render_settings_page')
        );
    }

    public function render_settings_page() {
        if (!current_user_can('manage_options')) {
            return;
        }
        ?>
        <div class="wrap">
            <h1><?php echo esc_html__('WebP Upload Converter Codex', 'webp-upload-converter'); ?></h1>
            <p><?php echo esc_html__('Configure how uploaded images are converted to WebP and how WebP files are served on the site.', 'webp-upload-converter'); ?></p>
            <p><em><?php echo esc_html__('This is a custom plugin build for your site. It does not connect to a remote update service and will not receive automatic vendor updates.', 'webp-upload-converter'); ?></em></p>
            <p><strong><?php echo esc_html__('Conversion engine:', 'webp-upload-converter'); ?></strong> <?php echo esc_html($this->get_conversion_engine_label()); ?></p>
            <form action="options.php" method="post">
                <?php
                settings_fields(self::MENU_SLUG);
                do_settings_sections(self::MENU_SLUG);
                submit_button();
                ?>
            </form>
        </div>
        <?php
    }

    public function render_section_intro() {
        echo '<p>' . esc_html__('Automatic conversion to WebP for newly uploaded images. Originals can be preserved, and generated thumbnail sizes can be converted too.', 'webp-upload-converter') . '</p>';
        echo '<p>' . esc_html__('Already uploaded images can be converted manually from their media attachment edit screen.', 'webp-upload-converter') . '</p>';
    }

    public function add_plugin_action_links($links) {
        $settings_link = '<a href="' . esc_url(admin_url('options-general.php?page=' . self::MENU_SLUG)) . '">' . esc_html__('Settings', 'webp-upload-converter') . '</a>';
        array_unshift($links, $settings_link);
        return $links;
    }

    public function enqueue_media_js() {
        if (!is_admin()) {
            return;
        }

        $js_path = plugin_dir_path(__FILE__) . 'wuc-media-field.js';
        if (!file_exists($js_path)) {
            return;
        }

        wp_enqueue_script(
            'wuc-media-field',
            plugins_url('wuc-media-field.js', __FILE__),
            array('jquery'),
            filemtime($js_path),
            true
        );

        wp_localize_script('wuc-media-field', 'wucL10n', array(
            'label' => __('Image title (for file name, title, and alt)', 'webp-upload-converter'),
            'placeholder' => __('Leave empty — will use post/page title', 'webp-upload-converter'),
            'description' => __('The file will be renamed, and the attachment title + alt text will be filled from this value.', 'webp-upload-converter'),
            'gutenbergPrompt' => __('Enter image title (or leave empty for auto):', 'webp-upload-converter'),
        ));
    }

    /**
     * Render custom title field on the Media Library "Add New" page
     */
    public function render_upload_field() {
        ?>
        <div class="wuc-upload-field" style="background:#f0f6fc;padding:12px 16px;margin:12px 0;border:1px solid #c5d9ed;border-radius:4px;">
            <label for="wuc-custom-title" style="display:block;margin-bottom:4px;font-weight:600;">
                <?php esc_html_e('Image title', 'webp-upload-converter'); ?>
            </label>
            <input type="text" id="wuc-custom-title" style="width:100%;padding:8px;border:1px solid #8c8f94;border-radius:4px;"
                placeholder="<?php esc_attr_e('Leave empty — will use post/page title', 'webp-upload-converter'); ?>" />
            <p class="description" style="margin:4px 0 0;color:#646970;">
                <?php esc_html_e('Sets the file name, attachment title, and alt text. Value is transliterated to Latin for the filename.', 'webp-upload-converter'); ?>
            </p>
        </div>
        <?php
    }

    public function render_enabled_field() {
        $settings = $this->get_settings();
        printf(
            '<label><input type="checkbox" name="%1$s[enabled]" value="1" %2$s /> %3$s</label>',
            esc_attr(self::OPTION_KEY),
            checked(1, (int) $settings['enabled'], false),
            esc_html__('Convert supported uploads to WebP', 'webp-upload-converter')
        );
    }

    public function render_quality_field() {
        $settings = $this->get_settings();
        printf(
            '<input type="number" min="10" max="100" step="1" name="%1$s[quality]" value="%2$d" class="small-text" /> <p class="description">%3$s</p>',
            esc_attr(self::OPTION_KEY),
            (int) $settings['quality'],
            esc_html__('Recommended range: 75-85. Higher quality means larger files.', 'webp-upload-converter')
        );
    }

    public function render_keep_original_field() {
        $settings = $this->get_settings();
        printf(
            '<label><input type="checkbox" name="%1$s[keep_original]" value="1" %2$s /> %3$s</label>',
            esc_attr(self::OPTION_KEY),
            checked(1, (int) $settings['keep_original'], false),
            esc_html__('Do not delete original file after successful conversion', 'webp-upload-converter')
        );
    }

    public function render_convert_sizes_field() {
        $settings = $this->get_settings();
        printf(
            '<label><input type="checkbox" name="%1$s[convert_sizes]" value="1" %2$s /> %3$s</label><p class="description">%4$s</p>',
            esc_attr(self::OPTION_KEY),
            checked(1, (int) $settings['convert_sizes'], false),
            esc_html__('Convert thumbnails and other generated WordPress image sizes', 'webp-upload-converter'),
            esc_html__('Useful for reducing the weight of all responsive image variants.', 'webp-upload-converter')
        );
    }

    public function render_replace_urls_field() {
        $settings = $this->get_settings();
        printf(
            '<label><input type="checkbox" name="%1$s[replace_frontend_urls]" value="1" %2$s /> %3$s</label><p class="description">%4$s</p>',
            esc_attr(self::OPTION_KEY),
            checked(1, (int) $settings['replace_frontend_urls'], false),
            esc_html__('Replace image URLs with .webp on the frontend when a converted file exists', 'webp-upload-converter'),
            esc_html__('Disable this if your theme or CDN already handles WebP delivery.', 'webp-upload-converter')
        );
    }

    public function render_auto_rename_field() {
        $settings = $this->get_settings();
        printf(
            '<label><input type="checkbox" name="%1$s[auto_rename_by_page]" value="1" %2$s /> %3$s</label><p class="description">%4$s</p>',
            esc_attr(self::OPTION_KEY),
            checked(1, (int) $settings['auto_rename_by_page'], false),
            esc_html__('Automatically rename uploaded files using the current page/post title', 'webp-upload-converter'),
            esc_html__('Cyrillic input is transliterated to Latin for file names. Attachment title and ALT are filled from page title.', 'webp-upload-converter')
        );
    }

    public function rename_uploaded_file($file) {
        if (!$this->auto_rename_by_page()) {
            return $file;
        }

        if (empty($file['name'])) {
            return $file;
        }

        $hash = '';
        if (!empty($file['tmp_name']) && is_file($file['tmp_name'])) {
            $hash = md5_file($file['tmp_name']);
        }

        if (!$this->is_renamable_extension(pathinfo($file['name'], PATHINFO_EXTENSION))) {
            return $file;
        }

        // Use custom title from media uploader field if provided
        $custom_title = $this->get_custom_title_from_request();
        if ($custom_title !== '') {
            $base_name = $custom_title;
        } else {
            $base_name = $this->resolve_upload_base_name();
        }

        if ($base_name === '') {
            $base_name = pathinfo($file['name'], PATHINFO_FILENAME);
        }

        $slug = $this->build_upload_slug($base_name);
        if ($slug === '') {
            return $file;
        }

        $extension = strtolower((string) pathinfo($file['name'], PATHINFO_EXTENSION));
        $token = $this->build_unique_name_token($hash);
        $file['name'] = $slug . '-' . $token . '.' . $extension;

        return $file;
    }

    public function capture_rest_upload_context($response, $handler, $request) {
        if (!($request instanceof WP_REST_Request)) {
            return $response;
        }

        $route = $request->get_route();
        if (!is_string($route) || strpos($route, '/wp/v2/media') === false) {
            return $response;
        }

        if (strtoupper($request->get_method()) !== 'POST') {
            return $response;
        }

        $post_id = (int) $request->get_param('post');
        if ($post_id > 0) {
            $this->current_upload_post_id = $post_id;
        }

        return $response;
    }

    public function handle_new_attachment($attachment_id) {
        $this->remember_upload_context_for_attachment($attachment_id);
        $this->remember_custom_title_for_attachment($attachment_id);
        $this->fill_attachment_meta_from_context($attachment_id);
        $this->store_attachment_file_hash($attachment_id);
    }

    public function fill_attachment_meta_from_context($attachment_id) {
        $mime = get_post_mime_type($attachment_id);
        if (!$this->is_supported_mime($mime) && $mime !== 'image/webp') {
            return;
        }

        // Use custom title from uploader field if previously saved
        $custom_title = get_post_meta($attachment_id, '_wuc_custom_title', true);
        if (is_string($custom_title) && trim($custom_title) !== '') {
            $title = trim($custom_title);
            $title = wp_strip_all_tags($title);
            if ($title !== '') {
                wp_update_post(array(
                    'ID' => $attachment_id,
                    'post_title' => $title,
                ));
                update_post_meta($attachment_id, '_wp_attachment_image_alt', $title);
            }
            // Remove meta so it doesn't interfere with future edits
            delete_post_meta($attachment_id, '_wuc_custom_title');
            return;
        }

        $attachment = get_post($attachment_id);
        if (!$attachment) {
            return;
        }

        $title = '';
        $parent_id = (int) $attachment->post_parent;

        if ($parent_id > 0) {
            $parent = get_post($parent_id);
            if ($parent && !empty($parent->post_title)) {
                $title = $parent->post_title;
            }
        }

        if ($title === '') {
            $source_post_id = (int) get_post_meta($attachment_id, '_wuc_source_post_id', true);
            if ($source_post_id > 0) {
                $source_post = get_post($source_post_id);
                if ($source_post && !empty($source_post->post_title)) {
                    $title = $source_post->post_title;
                }
            }
        }

        if ($title === '') {
            $title = $this->resolve_upload_base_name();
        }

        if ($title === '') {
            $file = get_attached_file($attachment_id);
            if ($file) {
                $title = pathinfo($file, PATHINFO_FILENAME);
            }
        }

        $title = trim(wp_strip_all_tags((string) $title));
        if ($title === '') {
            return;
        }

        wp_update_post(
            array(
                'ID' => $attachment_id,
                'post_title' => $title,
            )
        );

        update_post_meta($attachment_id, '_wp_attachment_image_alt', $title);
    }

    private function rename_attachment_file_by_parent($attachment_id) {
        if (!$this->auto_rename_by_page()) {
            return;
        }

        $attachment = get_post($attachment_id);
        if (!$attachment) {
            return;
        }

        $mime = get_post_mime_type($attachment_id);
        if (!$this->is_renamable_mime($mime)) {
            return;
        }

        $parent_id = (int) $attachment->post_parent;
        if ($parent_id <= 0) {
            $source_post_id = (int) get_post_meta($attachment_id, '_wuc_source_post_id', true);
            if ($source_post_id > 0) {
                $parent_id = $source_post_id;
            }
        }
        if ($parent_id <= 0) {
            return;
        }

        $parent = get_post($parent_id);
        if (!$parent || empty($parent->post_title)) {
            return;
        }

        $this->rename_attachment_to_title($attachment_id, (string) $parent->post_title, false);
    }

    private function rename_attachment_to_title($attachment_id, $title, $only_if_hash_name) {
        $attachment = get_post($attachment_id);
        if (!$attachment) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'attachment_not_found');
            return;
        }

        $mime = get_post_mime_type($attachment_id);
        if (!$this->is_renamable_mime($mime)) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'unsupported_mime');
            return;
        }

        $file = get_attached_file($attachment_id);
        if (!$file || !file_exists($file)) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'file_not_found');
            return;
        }

        $extension = strtolower((string) pathinfo($file, PATHINFO_EXTENSION));
        if (!$this->is_renamable_extension($extension)) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'unsupported_extension');
            return;
        }

        $slug = $this->build_upload_slug($title);
        if ($slug === '') {
            $this->set_last_rename_debug($attachment_id, 'skip', 'empty_slug');
            return;
        }

        $current_basename = pathinfo($file, PATHINFO_FILENAME);
        if ($only_if_hash_name && !$this->is_hash_like_name($current_basename)) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'current_name_not_hash');
            return;
        }

        if (preg_match('/^' . preg_quote($slug, '/') . '(?:-\d+)?$/', $current_basename)) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'already_named');
            return;
        }

        $directory = dirname($file);
        $target_basename = wp_unique_filename($directory, $slug . '.' . $extension);
        $target_file = path_join($directory, $target_basename);

        if ($target_file === $file) {
            $this->set_last_rename_debug($attachment_id, 'skip', 'target_equals_source');
            return;
        }

        if (!@rename($file, $target_file)) {
            $this->set_last_rename_debug($attachment_id, 'error', 'rename_failed');
            return;
        }

        update_attached_file($attachment_id, $target_file);
        $this->update_attachment_metadata_after_rename($attachment_id, $file, $target_file);
        $this->set_last_rename_debug($attachment_id, 'ok', basename($target_file));
    }

    private function update_attachment_metadata_after_rename($attachment_id, $old_file, $new_file) {
        $metadata = wp_get_attachment_metadata($attachment_id);
        if (!is_array($metadata)) {
            return;
        }

        $uploads = wp_get_upload_dir();
        if (empty($uploads['basedir'])) {
            return;
        }

        $old_relative = ltrim(str_replace($uploads['basedir'], '', $old_file), '/\\');
        $new_relative = ltrim(str_replace($uploads['basedir'], '', $new_file), '/\\');

        $old_relative = str_replace('\\', '/', $old_relative);
        $new_relative = str_replace('\\', '/', $new_relative);

        if (isset($metadata['file']) && $metadata['file'] === $old_relative) {
            $metadata['file'] = $new_relative;
            wp_update_attachment_metadata($attachment_id, $metadata);
        }
    }

    private function is_hash_like_name($name) {
        return (bool) preg_match('/^[a-f0-9]{20,}(?:-\d+)?$/i', (string) $name);
    }

    public function add_attachment_actions($form_fields, $post) {
        if (!$this->is_supported_mime(get_post_mime_type($post->ID))) {
            return $form_fields;
        }

        if (!current_user_can('edit_post', $post->ID)) {
            return $form_fields;
        }

        $file = get_attached_file($post->ID);
        $status = $this->get_attachment_conversion_state($file);
        $indicator_class = $status['exists'] ? 'is-success' : 'is-missing';
        $badge_style = $status['exists']
            ? 'display:inline-flex;align-items:center;gap:8px;padding:6px 10px;border-radius:999px;font-weight:600;background:#edf9f0;color:#166534;'
            : 'display:inline-flex;align-items:center;gap:8px;padding:6px 10px;border-radius:999px;font-weight:600;background:#fef2f2;color:#b91c1c;';
        $dot_style = 'width:10px;height:10px;border-radius:50%;display:inline-block;background:currentColor;';
        $action_url = wp_nonce_url(
            admin_url('admin-post.php?action=wuc_convert_attachment&attachment_id=' . $post->ID),
            'wuc_convert_attachment_' . $post->ID
        );

        $description = '<div class="wuc-attachment-panel" data-attachment-id="' . esc_attr($post->ID) . '" data-nonce="' . esc_attr(wp_create_nonce('wuc_convert_attachment_' . $post->ID)) . '">';
        $description .= '<div class="wuc-status-badge ' . esc_attr($indicator_class) . '" style="' . esc_attr($badge_style) . '">';
        $description .= '<span class="wuc-status-dot" aria-hidden="true" style="' . esc_attr($dot_style) . '"></span>';
        $description .= '<span class="wuc-status-text">' . esc_html($status['label']) . '</span>';
        $description .= '</div>';
        $description .= '<p class="wuc-status-description" style="margin:10px 0 0 0;">' . esc_html($status['message']) . '</p>';
        $description .= '<p style="margin:10px 0 0 0;"><a class="button button-primary" href="' . esc_url($action_url) . '">' . esc_html__('Convert to WebP now', 'webp-upload-converter') . '</a></p>';
        $description .= '<p style="margin:10px 0 0 0;color:#555;">' . esc_html($this->get_last_rename_debug_message($post->ID)) . '</p>';
        $description .= '</div>';

        $form_fields['wuc_manual_convert'] = array(
            'label' => __('WebP Converter Codex', 'webp-upload-converter'),
            'input' => 'html',
            'html' => $description,
        );

        return $form_fields;
    }

    public function handle_manual_attachment_conversion() {
        $attachment_id = isset($_GET['attachment_id']) ? (int) $_GET['attachment_id'] : 0;

        if (!$attachment_id || !current_user_can('edit_post', $attachment_id)) {
            wp_die(esc_html__('You are not allowed to convert this image.', 'webp-upload-converter'));
        }

        check_admin_referer('wuc_convert_attachment_' . $attachment_id);

        if (!$this->is_supported_mime(get_post_mime_type($attachment_id))) {
            $this->redirect_after_manual_conversion($attachment_id, 'unsupported');
        }

        $result = $this->convert_existing_attachment($attachment_id);
        $this->redirect_after_manual_conversion($attachment_id, $result ? 'success' : 'failed');
    }

    public function render_admin_notices() {
        if (!isset($_GET['wuc_status']) || !$this->is_attachment_edit_request()) {
            return;
        }

        $status = sanitize_key(wp_unslash($_GET['wuc_status']));
        $messages = array(
            'success' => array('updated', __('Image successfully converted to WebP.', 'webp-upload-converter')),
            'failed' => array('error', __('Could not convert the image to WebP on this server.', 'webp-upload-converter')),
            'unsupported' => array('warning', __('This attachment format is not supported for WebP conversion.', 'webp-upload-converter')),
        );

        if (empty($messages[$status])) {
            return;
        }

        list($class, $message) = $messages[$status];
        echo '<div class="notice notice-' . esc_attr($class) . ' is-dismissible"><p>' . esc_html($message) . '</p></div>';
    }

    public function ajax_convert_attachment() {
        $attachment_id = isset($_POST['attachment_id']) ? (int) $_POST['attachment_id'] : 0;
        $nonce = isset($_POST['nonce']) ? sanitize_text_field(wp_unslash($_POST['nonce'])) : '';

        if (!$attachment_id || !current_user_can('edit_post', $attachment_id)) {
            wp_send_json_error(array('notice' => __('You are not allowed to convert this image.', 'webp-upload-converter')), 403);
        }

        if (!wp_verify_nonce($nonce, 'wuc_convert_attachment_' . $attachment_id)) {
            wp_send_json_error(array('notice' => __('Security check failed.', 'webp-upload-converter')), 403);
        }

        if (!$this->is_supported_mime(get_post_mime_type($attachment_id))) {
            wp_send_json_error(array('notice' => __('This attachment format is not supported for WebP conversion.', 'webp-upload-converter')), 400);
        }

        $result = $this->convert_existing_attachment($attachment_id);
        $file = get_attached_file($attachment_id);
        $status = $this->get_attachment_conversion_state($file);

        if (!$result && !$status['exists']) {
            wp_send_json_error(
                array(
                    'notice' => __('Could not convert the image to WebP on this server.', 'webp-upload-converter'),
                    'label' => $status['label'],
                    'message' => $status['message'],
                    'exists' => $status['exists'],
                ),
                500
            );
        }

        wp_send_json_success(
            array(
                'notice' => __('Image successfully converted to WebP.', 'webp-upload-converter'),
                'label' => $status['label'],
                'message' => $status['message'],
                'exists' => $status['exists'],
            )
        );
    }

    public function rename_post_attachments_on_save($post_id, $post, $update) {
        if (!$this->auto_rename_by_page()) {
            return;
        }

        if (wp_is_post_revision($post_id) || wp_is_post_autosave($post_id)) {
            return;
        }

        if (!$post || $post->post_type === 'attachment' || empty($post->post_title)) {
            return;
        }

        $attachments = get_children(
            array(
                'post_parent' => $post_id,
                'post_type' => 'attachment',
                'post_status' => 'inherit',
                'numberposts' => -1,
            )
        );

        if (empty($attachments) || !is_array($attachments)) {
            return;
        }

        foreach ($attachments as $attachment) {
            $this->rename_attachment_to_title((int) $attachment->ID, (string) $post->post_title, true);
        }
    }

    public function convert_attachment_and_sizes($metadata, $attachment_id) {
        if (!$this->is_enabled() || !$this->can_convert_images()) {
            return $metadata;
        }

        $mime = get_post_mime_type($attachment_id);
        if (!$this->is_supported_mime($mime)) {
            return $metadata;
        }

        $metadata = $this->convert_attachment_files($metadata, $attachment_id);
        $this->store_attachment_file_hash($attachment_id);

        return $metadata;
    }

    public function filter_attachment_url($url, $attachment_id) {
        if (!$this->is_enabled() || !$this->replace_frontend_urls()) {
            return $url;
        }

        $mime = get_post_mime_type($attachment_id);
        if ($mime === 'image/webp') {
            return $url;
        }

        if (!$this->is_supported_mime($mime)) {
            return $url;
        }

        $file = get_attached_file($attachment_id);
        if (!$file || !file_exists($file)) {
            return $url;
        }

        $webp_file = $this->webp_path_from_original($file);
        if (file_exists($webp_file)) {
            $upload = wp_get_upload_dir();
            if (!empty($upload['basedir']) && !empty($upload['baseurl']) && $this->starts_with($webp_file, $upload['basedir'])) {
                $relative = ltrim(str_replace($upload['basedir'], '', $webp_file), '/\\');
                return trailingslashit($upload['baseurl']) . str_replace('\\', '/', $relative);
            }
        }

        return $url;
    }

    public function filter_attachment_image_src($image, $attachment_id, $size, $icon) {
        if (empty($image[0]) || !$this->is_enabled() || !$this->replace_frontend_urls()) {
            return $image;
        }

        $candidate = $this->url_to_webp_if_exists($image[0]);
        if ($candidate) {
            $image[0] = $candidate;
        }

        return $image;
    }

    public function filter_srcset($sources, $size_array, $image_src, $image_meta, $attachment_id) {
        if (!$this->is_enabled() || !$this->replace_frontend_urls() || !is_array($sources)) {
            return $sources;
        }

        foreach ($sources as $width => $source) {
            if (empty($source['url'])) {
                continue;
            }
            $candidate = $this->url_to_webp_if_exists($source['url']);
            if ($candidate) {
                $sources[$width]['url'] = $candidate;
            }
        }

        return $sources;
    }

    private function convert_file_to_webp($source_path) {
        if (!$this->is_supported_extension(pathinfo($source_path, PATHINFO_EXTENSION))) {
            return false;
        }

        $target_path = $this->webp_path_from_original($source_path);
        if (file_exists($target_path)) {
            return $target_path;
        }

        $quality = (int) $this->get_settings()['quality'];

        if (extension_loaded('imagick')) {
            $ok = $this->convert_with_imagick($source_path, $target_path, $quality);
            if ($ok) {
                return $target_path;
            }
        }

        if (function_exists('imagewebp')) {
            $ok = $this->convert_with_gd($source_path, $target_path, $quality);
            if ($ok) {
                return $target_path;
            }
        }

        return false;
    }

    private function convert_attachment_files($metadata, $attachment_id) {
        $original = get_attached_file($attachment_id);
        if (!empty($original) && file_exists($original)) {
            $converted = $this->convert_file_to_webp($original);
            if ($converted && !$this->keep_original()) {
                $this->safe_delete_original($original);
                $uploads = wp_get_upload_dir();
                if (!empty($uploads['basedir']) && $this->starts_with($converted, $uploads['basedir'])) {
                    $relative = ltrim(str_replace($uploads['basedir'], '', $converted), '/\\');
                    update_attached_file($attachment_id, $uploads['basedir'] . '/' . $relative);
                    if (isset($metadata['file'])) {
                        $metadata['file'] = str_replace('\\', '/', $relative);
                    }
                }
            }
        }

        if ($this->convert_sizes() && !empty($metadata['sizes']) && is_array($metadata['sizes']) && isset($metadata['file'])) {
            $upload = wp_upload_dir();
            $base_dir = path_join($upload['basedir'], dirname($metadata['file']));

            foreach ($metadata['sizes'] as $size_name => $size_info) {
                if (empty($size_info['file'])) {
                    continue;
                }

                $size_path = path_join($base_dir, $size_info['file']);
                if (!file_exists($size_path)) {
                    continue;
                }

                $size_converted = $this->convert_file_to_webp($size_path);
                if ($size_converted) {
                    $metadata['sizes'][$size_name]['mime-type'] = 'image/webp';
                    if (!$this->keep_original()) {
                        $this->safe_delete_original($size_path);
                        $metadata['sizes'][$size_name]['file'] = basename($size_converted);
                    }
                }
            }
        }

        return $metadata;
    }

    private function convert_existing_attachment($attachment_id) {
        if (!$this->can_convert_images()) {
            return false;
        }

        $metadata = wp_get_attachment_metadata($attachment_id);
        if (!is_array($metadata)) {
            $metadata = array();
        }

        $updated_metadata = $this->convert_attachment_files($metadata, $attachment_id);

        if (!empty($updated_metadata)) {
            wp_update_attachment_metadata($attachment_id, $updated_metadata);
        }

        $file = get_attached_file($attachment_id);
        if (!$file) {
            return false;
        }

        if (file_exists($file) && preg_match('/\.webp$/i', $file)) {
            return true;
        }

        return file_exists($this->webp_path_from_original($file));
    }

    private function convert_with_imagick($source_path, $target_path, $quality) {
        try {
            $imagick = new Imagick($source_path);
            $imagick->setImageFormat('webp');
            $imagick->setImageCompressionQuality($quality);
            $ok = $imagick->writeImage($target_path);
            $imagick->clear();
            $imagick->destroy();
            return $ok && file_exists($target_path);
        } catch (Exception $e) {
            return false;
        }
    }

    private function convert_with_gd($source_path, $target_path, $quality) {
        $ext = strtolower(pathinfo($source_path, PATHINFO_EXTENSION));

        if ($ext === 'jpg' || $ext === 'jpeg') {
            $image = @imagecreatefromjpeg($source_path);
        } elseif ($ext === 'png') {
            $image = @imagecreatefrompng($source_path);
            if ($image) {
                imagepalettetotruecolor($image);
                imagealphablending($image, true);
                imagesavealpha($image, true);
            }
        } elseif ($ext === 'gif') {
            $image = @imagecreatefromgif($source_path);
            if ($image) {
                imagepalettetotruecolor($image);
                imagealphablending($image, true);
                imagesavealpha($image, true);
            }
        } else {
            return false;
        }

        if (!$image) {
            return false;
        }

        $ok = imagewebp($image, $target_path, $quality);
        imagedestroy($image);

        return $ok && file_exists($target_path);
    }

    private function webp_path_from_original($path) {
        return preg_replace('/\.[^.]+$/', '.webp', $path);
    }

    private function url_to_webp_if_exists($url) {
        if (!preg_match('/\.(?:jpe?g|png|gif)$/i', $url)) {
            return false;
        }

        $upload = wp_get_upload_dir();
        if (empty($upload['basedir']) || empty($upload['baseurl'])) {
            return false;
        }

        $baseurl = trailingslashit($upload['baseurl']);
        if (strpos($url, $baseurl) !== 0) {
            return false;
        }

        $relative = ltrim(substr($url, strlen($baseurl)), '/');
        $relative_webp = preg_replace('/\.(?:jpe?g|png|gif)$/i', '.webp', $relative);
        if (!$relative_webp) {
            return false;
        }

        $candidate_file = path_join($upload['basedir'], $relative_webp);
        if (!file_exists($candidate_file)) {
            return false;
        }

        return $baseurl . str_replace('\\', '/', $relative_webp);
    }

    private function is_supported_mime($mime) {
        return in_array($mime, array('image/jpeg', 'image/png', 'image/gif'), true);
    }

    private function is_supported_extension($ext) {
        return in_array(strtolower((string) $ext), array('jpg', 'jpeg', 'png', 'gif'), true);
    }

    private function is_renamable_mime($mime) {
        return in_array($mime, array('image/jpeg', 'image/png', 'image/gif', 'image/webp'), true);
    }

    private function is_renamable_extension($ext) {
        return in_array(strtolower((string) $ext), array('jpg', 'jpeg', 'png', 'gif', 'webp'), true);
    }

    private function resolve_upload_base_name() {
        $source_post_id = $this->resolve_upload_post_id();
        if ($source_post_id > 0) {
            $post = get_post($source_post_id);
            if ($post && !empty($post->post_title)) {
                return (string) $post->post_title;
            }
        }

        return '';
    }

    private function resolve_upload_post_id() {
        if ($this->current_upload_post_id > 0) {
            return (int) $this->current_upload_post_id;
        }

        if (isset($_REQUEST['wuc_upload_base_name'])) {
            $custom = sanitize_text_field(wp_unslash($_REQUEST['wuc_upload_base_name']));
            if ($custom !== '') {
                return 0;
            }
        }

        if (isset($_REQUEST['post_id'])) {
            $post_id = (int) $_REQUEST['post_id'];
            if ($post_id > 0) {
                return $post_id;
            }
        }

        if (isset($_REQUEST['post'])) {
            $post_id = (int) $_REQUEST['post'];
            if ($post_id > 0) {
                return $post_id;
            }
        }

        if (isset($_REQUEST['_wp_http_referer'])) {
            $post_id = $this->extract_post_id_from_url(wp_unslash($_REQUEST['_wp_http_referer']));
            if ($post_id > 0) {
                return $post_id;
            }
        }

        if (!empty($_SERVER['HTTP_REFERER'])) {
            $post_id = $this->extract_post_id_from_url(wp_unslash($_SERVER['HTTP_REFERER']));
            if ($post_id > 0) {
                return $post_id;
            }
        }

        return 0;
    }

    private function extract_post_id_from_url($url) {
        $query = wp_parse_url((string) $url, PHP_URL_QUERY);
        if (!is_string($query) || $query === '') {
            return 0;
        }

        parse_str($query, $params);
        if (!empty($params['post'])) {
            return (int) $params['post'];
        }
        if (!empty($params['post_id'])) {
            return (int) $params['post_id'];
        }

        return 0;
    }

    private function build_upload_slug($value) {
        $value = trim((string) $value);
        if ($value === '') {
            return '';
        }

        $value = $this->transliterate_cyrillic($value);
        $value = strtolower($value);
        $value = preg_replace('/[^a-z0-9]+/', ' ', $value);
        $value = trim((string) $value);
        if ($value === '') {
            return '';
        }

        $words = preg_split('/\s+/', $value);
        if (!is_array($words) || empty($words)) {
            return '';
        }

        // Keep at most 16 words from the original title, including prepositions.
        $words = array_slice($words, 0, 16);
        $words = array_filter($words, function ($word) {
            return $word !== '';
        });

        if (empty($words)) {
            return '';
        }

        return implode('-', $words);
    }

    private function transliterate_cyrillic($value) {
        $value = (string) $value;

        $map = array(
            "\u{0430}" => 'a',  "\u{0431}" => 'b',  "\u{0432}" => 'v',  "\u{0433}" => 'g',  "\u{0434}" => 'd',
            "\u{0435}" => 'e',  "\u{0451}" => 'e',  "\u{0436}" => 'zh', "\u{0437}" => 'z',  "\u{0438}" => 'i',
            "\u{0439}" => 'y',  "\u{043A}" => 'k',  "\u{043B}" => 'l',  "\u{043C}" => 'm',  "\u{043D}" => 'n',
            "\u{043E}" => 'o',  "\u{043F}" => 'p',  "\u{0440}" => 'r',  "\u{0441}" => 's',  "\u{0442}" => 't',
            "\u{0443}" => 'u',  "\u{0444}" => 'f',  "\u{0445}" => 'h',  "\u{0446}" => 'ts', "\u{0447}" => 'ch',
            "\u{0448}" => 'sh', "\u{0449}" => 'sch',"\u{044A}" => '',   "\u{044B}" => 'y',  "\u{044C}" => '',
            "\u{044D}" => 'e',  "\u{044E}" => 'yu', "\u{044F}" => 'ya',
            "\u{0410}" => 'A',  "\u{0411}" => 'B',  "\u{0412}" => 'V',  "\u{0413}" => 'G',  "\u{0414}" => 'D',
            "\u{0415}" => 'E',  "\u{0401}" => 'E',  "\u{0416}" => 'Zh', "\u{0417}" => 'Z',  "\u{0418}" => 'I',
            "\u{0419}" => 'Y',  "\u{041A}" => 'K',  "\u{041B}" => 'L',  "\u{041C}" => 'M',  "\u{041D}" => 'N',
            "\u{041E}" => 'O',  "\u{041F}" => 'P',  "\u{0420}" => 'R',  "\u{0421}" => 'S',  "\u{0422}" => 'T',
            "\u{0423}" => 'U',  "\u{0424}" => 'F',  "\u{0425}" => 'H',  "\u{0426}" => 'Ts', "\u{0427}" => 'Ch',
            "\u{0428}" => 'Sh', "\u{0429}" => 'Sch',"\u{042A}" => '',   "\u{042B}" => 'Y',  "\u{042C}" => '',
            "\u{042D}" => 'E',  "\u{042E}" => 'Yu', "\u{042F}" => 'Ya',
        );
        $value = strtr($value, $map);

        if (function_exists('iconv')) {
            $converted = @iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $value);
            if (is_string($converted) && $converted !== '') {
                $value = $converted;
            }
        }

        $value = remove_accents($value);
        return preg_replace('/[^\x20-\x7E]/', '', $value);
    }

    private function safe_delete_original($path) {
        if (is_file($path) && is_writable($path)) {
            @unlink($path);
        }
    }

    private function remember_upload_context_for_attachment($attachment_id) {
        $source_post_id = $this->resolve_upload_post_id();
        if ($source_post_id > 0) {
            update_post_meta($attachment_id, '_wuc_source_post_id', $source_post_id);
        }
    }

    private function store_attachment_file_hash($attachment_id) {
        $file = get_attached_file($attachment_id);
        if (!$file || !is_file($file)) {
            return;
        }

        $hash = md5_file($file);
        if (!is_string($hash) || $hash === '') {
            return;
        }

        update_post_meta($attachment_id, '_wuc_file_hash', $hash);
    }

    private function find_attachment_id_by_hash($hash) {
        global $wpdb;

        $hash = (string) $hash;
        if ($hash === '') {
            return 0;
        }

        $post_id = $wpdb->get_var(
            $wpdb->prepare(
                "SELECT pm.post_id
                 FROM {$wpdb->postmeta} pm
                 INNER JOIN {$wpdb->posts} p ON p.ID = pm.post_id
                 WHERE pm.meta_key = %s
                   AND pm.meta_value = %s
                   AND p.post_type = 'attachment'
                 LIMIT 1",
                '_wuc_file_hash',
                $hash
            )
        );

        return $post_id ? (int) $post_id : 0;
    }

    private function build_unique_name_token($hash) {
        $hash = is_string($hash) ? trim($hash) : '';
        if ($hash !== '') {
            return substr($hash, 0, 8);
        }

        $uuid = str_replace('-', '', wp_generate_uuid4());
        return substr($uuid, 0, 8);
    }

    private function set_last_rename_debug($attachment_id, $status, $detail) {
        if (!$attachment_id) {
            return;
        }

        update_post_meta($attachment_id, '_wuc_last_rename_status', sanitize_text_field((string) $status));
        update_post_meta($attachment_id, '_wuc_last_rename_detail', sanitize_text_field((string) $detail));
    }

    private function get_last_rename_debug_message($attachment_id) {
        $status = (string) get_post_meta($attachment_id, '_wuc_last_rename_status', true);
        $detail = (string) get_post_meta($attachment_id, '_wuc_last_rename_detail', true);

        if ($status === '') {
            return __('Rename debug: pre-upload mode (file is renamed before saving to disk)', 'webp-upload-converter');
        }

        return sprintf(
            __('Rename debug: %1$s (%2$s)', 'webp-upload-converter'),
            $status,
            $detail !== '' ? $detail : 'n/a'
        );
    }

    private function get_attachment_conversion_state($file) {
        if (!$this->can_convert_images()) {
            return array(
                'exists' => false,
                'label' => __('No WebP support', 'webp-upload-converter'),
                'message' => __('WebP conversion is not available on this server. Enable Imagick or GD with WebP support.', 'webp-upload-converter'),
            );
        }

        if (!$file || !file_exists($file)) {
            return array(
                'exists' => false,
                'label' => __('File missing', 'webp-upload-converter'),
                'message' => __('Original file was not found on disk.', 'webp-upload-converter'),
            );
        }

        if (preg_match('/\.webp$/i', $file)) {
            return array(
                'exists' => true,
                'label' => __('WebP exists', 'webp-upload-converter'),
                'message' => __('This attachment already points to a WebP file.', 'webp-upload-converter'),
            );
        }

        $webp_file = $this->webp_path_from_original($file);
        if ($webp_file && file_exists($webp_file)) {
            return array(
                'exists' => true,
                'label' => __('WebP exists', 'webp-upload-converter'),
                'message' => __('WebP file already exists for this image.', 'webp-upload-converter'),
            );
        }

        return array(
            'exists' => false,
            'label' => __('WebP missing', 'webp-upload-converter'),
            'message' => __('WebP file does not exist yet. You can convert this image manually.', 'webp-upload-converter'),
        );
    }

    private function can_convert_images() {
        return extension_loaded('imagick') || function_exists('imagewebp');
    }

    private function is_attachment_edit_request() {
        if (!is_admin()) {
            return false;
        }

        if (!isset($_GET['post'])) {
            return false;
        }

        $post_id = (int) $_GET['post'];
        if (!$post_id) {
            return false;
        }

        return get_post_type($post_id) === 'attachment';
    }

    private function redirect_after_manual_conversion($attachment_id, $status) {
        $redirect = add_query_arg(
            array(
                'post' => $attachment_id,
                'action' => 'edit',
                'wuc_status' => $status,
            ),
            admin_url('post.php')
        );

        wp_safe_redirect($redirect);
        exit;
    }

    private function get_conversion_engine_label() {
        if (extension_loaded('imagick')) {
            return __('Imagick', 'webp-upload-converter');
        }

        if (function_exists('imagewebp')) {
            return __('GD', 'webp-upload-converter');
        }

        return __('Not available', 'webp-upload-converter');
    }

    private function starts_with($haystack, $needle) {
        return strpos((string) $haystack, (string) $needle) === 0;
    }

    private function default_settings() {
        return array(
            'enabled' => 1,
            'quality' => 82,
            'keep_original' => 1,
            'convert_sizes' => 1,
            'replace_frontend_urls' => 1,
            'auto_rename_by_page' => 1,
        );
    }

    private function get_settings() {
        $saved = get_option(self::OPTION_KEY, array());
        return wp_parse_args(is_array($saved) ? $saved : array(), $this->default_settings());
    }

    private function is_enabled() {
        return !empty($this->get_settings()['enabled']);
    }

    private function keep_original() {
        return !empty($this->get_settings()['keep_original']);
    }

    private function convert_sizes() {
        return !empty($this->get_settings()['convert_sizes']);
    }

    private function replace_frontend_urls() {
        return !empty($this->get_settings()['replace_frontend_urls']);
    }

    private function auto_rename_by_page() {
        return !empty($this->get_settings()['auto_rename_by_page']);
    }

    /**
     * Get custom title from upload request (media uploader field)
     */
    private function get_custom_title_from_request() {
        if (isset($_REQUEST['wuc_custom_title'])) {
            $title = sanitize_text_field(wp_unslash($_REQUEST['wuc_custom_title']));
            if (is_string($title) && trim($title) !== '') {
                return trim($title);
            }
        }
        return '';
    }

    /**
     * Save custom title from uploader field as attachment meta
     */
    private function remember_custom_title_for_attachment($attachment_id) {
        $title = $this->get_custom_title_from_request();
        if ($title !== '') {
            update_post_meta($attachment_id, '_wuc_custom_title', $title);
        }
    }

}

new WebP_Upload_Converter();
