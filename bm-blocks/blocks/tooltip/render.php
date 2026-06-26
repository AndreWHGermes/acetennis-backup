<?php
$wrapper_attr = get_block_wrapper_attributes();

$summary      = $attributes['summary'] ?? 'Подробнее';
$open         = !empty($attributes['open']);
$tooltip_mode = !empty($attributes['tooltipMode']);
?>
<div <?php echo $wrapper_attr; ?>>
    <?php if ($tooltip_mode): ?>
        <div class="bm-tooltip__wrapper" style="display:inline-block;position:relative;cursor:pointer;">
            <span class="bm-tooltip__trigger" style="border-bottom:1px dashed #999;padding-bottom:1px;">
                <?php echo esc_html($summary); ?>
            </span>
            <div class="bm-tooltip__content" style="display:none;position:absolute;bottom:calc(100% + 8px);left:50%;transform:translateX(-50%);background:#333;color:#fff;padding:12px;border-radius:8px;font-size:14px;max-width:280px;min-width:200px;z-index:1000;box-shadow:0 4px 12px rgba(0,0,0,0.15);">
                <?php echo $content; ?>
                <span style="position:absolute;top:100%;left:50%;transform:translateX(-50%);border:8px solid transparent;border-top-color:#333;display:block;"></span>
            </div>
        </div>
        <style>
            .bm-tooltip__wrapper:hover .bm-tooltip__content { display: block !important; }
        </style>
    <?php else: ?>
        <details class="bm-details" <?php echo $open ? 'open' : ''; ?> style="border:1px solid #e0e0e0;border-radius:8px;overflow:hidden;background:#fff;">
            <summary class="bm-details__summary" style="padding:12px 16px;background:#f7f7f7;font-weight:600;font-size:16px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;user-select:none;list-style:none;">
                <span><?php echo esc_html($summary); ?></span>
                <span class="bm-details__icon" style="font-size:18px;color:#999;">+</span>
            </summary>
            <div class="bm-details__content" style="padding:16px;">
                <?php echo $content; ?>
            </div>
        </details>
        <style>
            .bm-details__summary::-webkit-details-marker { display:none; }
            .bm-details__summary:hover { background:#f0f0f0; }
            details[open] .bm-details__icon { content: '-'; }
            details[open] .bm-details__icon::after { content: '-'; }
        </style>
    <?php endif; ?>
</div>
