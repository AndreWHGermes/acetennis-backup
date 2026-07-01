<?php
/**
 * Plugin Name: WebP Upload Converter Codex
 * Description: Custom local plugin created for this site. Converts uploaded JPEG/PNG/GIF images (and generated sizes) to WebP and serves WebP URLs when available. No external auto-updates.
 * Version: 1.2.0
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

    public function __construct() {
        add_filter('wp_generate_attachment_metadata', array($this, 'convert_attachment_and_sizes'), 20, 2);
        add_filter('wp_get_attachment_url', array($this, 'filter_attachment_url'), 20, 2);
        add_filter('wp_get_attachment_image_src', array($this, 'filter_attachment_image_src'), 20, 4);
        add_filter('wp_calculate_image_srcset', array($this, 'filter_srcset'), 20, 5);
        add_filter('plugin_action_links_' . plugin_basename(__FILE__), array($this, 'add_plugin_action_links'));

        if (is_admin()) {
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

    public function convert_attachment_and_sizes($metadata, $attachment_id) {
        if (!$this->is_enabled() || !$this->can_convert_images()) {
            return $metadata;
        }

        $mime = get_post_mime_type($attachment_id);
        if (!$this->is_supported_mime($mime)) {
            return $metadata;
        }

        return $this->convert_attachment_files($metadata, $attachment_id);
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

    private function safe_delete_original($path) {
        if (is_file($path) && is_writable($path)) {
            @unlink($path);
        }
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
}

new WebP_Upload_Converter();
