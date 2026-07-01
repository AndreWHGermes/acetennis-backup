# BM Blocks: Card Block Migration (Theme → Plugin)

## Context

The `gbm-template/card` block was moved from `gbm-template/blocks/card/` (theme) to `bm-blocks/blocks/gbm-card/` (plugin). The block name was preserved so existing content doesn't break.

## Before (Theme)

- **Location:** `wp-content/themes/gbm-template/blocks/card/`
- **Registration:** Theme's `register-blocks.php` auto-discovers blocks in `/blocks/` + manually sets `editor_script`
- **Script handle:** `gbm-template-card-editor-script`
- **Enqueue:** `functions.php` registers the script; `register-blocks.php` sets `$block->editor_script = 'gbm-template-card-editor-script'` at `init:20`

## After (Plugin)

- **Location:** `wp-content/plugins/bm-blocks/blocks/gbm-card/`
- **Plugin file:** `wp-content/plugins/bm-blocks/bm-blocks.php`
- **Registration:**
  ```php
  function bm_blocks_register() {
      wp_register_script('bm-card-editor', plugins_url('blocks/gbm-card/index.js', __FILE__), [...], null, true);
      register_block_type(__DIR__ . '/blocks/gbm-card', array(
          'editor_script' => 'bm-card-editor',
      ));
  }
  add_action('init', 'bm_blocks_register');
  ```

## Block.json

No `editorScript` field — it's handled by the `register_block_type()` second parameter. The `style`, `editorStyle`, `render` fields keep `"file:./..."` paths.

## Theme Cleanup

Theme's `register-blocks.php` was stripped of all block registration code, leaving only:
- `gbm_template_card_get_classnames()` helper function (needed by render.php)

## Critical: editor_script Timing

❌ **Don't** set `$block->editor_script` inside `enqueue_block_editor_assets` — too late, WordPress may not pick it up.

✅ **Do** pass `editor_script` as a parameter of `register_block_type()` — WordPress stores it during registration and auto-enqueues at the right time.

## Verify

```bash
# Block registered with editor_script
docker exec wp-demo wp --allow-root eval "
    \$t = WP_Block_Type_Registry::get_instance()->get_registered('gbm-template/card');
    echo \$t->editor_script;  # Should output 'bm-card-editor'
"

# Script registered and URL works
docker exec wp-demo wp --allow-root eval "
    \$s = wp_scripts();
    echo \$s->registered['bm-card-editor']->src;
"
```
