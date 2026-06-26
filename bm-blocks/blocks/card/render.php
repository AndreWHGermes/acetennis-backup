<?php
$wrapper_attr = get_block_wrapper_attributes();

$image_mode = $attributes['imageMode'] ?? 'top';
$image_url  = $attributes['imageUrl'] ?? '';
$image_alt  = $attributes['imageAlt'] ?? '';
$shadow     = !empty($attributes['shadow']);
$border_radius = $attributes['borderRadius'] ?? 8;
$overlay_opacity = $attributes['overlayOpacity'] ?? 50;

$base_style = '';
if ($border_radius) {
    $base_style .= 'border-radius: ' . $border_radius . 'px; ';
}
if ($shadow) {
    $base_style .= 'box-shadow: 0 4px 20px rgba(0,0,0,0.12); ';
}
?>
<div <?php echo $wrapper_attr; ?> data-image-mode="<?php echo esc_attr($image_mode); ?>" style="<?php echo esc_attr($base_style); ?>">
    <?php if ($image_url && $image_mode === 'top'): ?>
        <div class="bm-card__image-top" style="border-radius: <?php echo (int) $border_radius; ?>px <?php echo (int) $border_radius; ?>px 0 0; overflow:hidden;">
            <img src="<?php echo esc_url($image_url); ?>" alt="<?php echo esc_attr($image_alt); ?>" style="width:100%;height:200px;object-fit:cover;display:block;" />
        </div>
        <div class="bm-card__content" style="padding:24px;">
            <?php echo $content; ?>
        </div>
    <?php elseif ($image_url && in_array($image_mode, ['bg-bottom', 'bg-left'])): ?>
        <div class="bm-card__bg-image" style="background-image: url('<?php echo esc_url($image_url); ?>'); background-size: cover; background-position: center; min-height: 300px; position: relative; display: flex; overflow: hidden; border-radius: <?php echo (int) $border_radius; ?>px;">
            <?php if ($image_mode === 'bg-bottom'): ?>
                <div class="bm-card__overlay bm-card__overlay--bottom" style="position:absolute;inset:0;z-index:1;background:linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%);opacity:<?php echo esc_attr($overlay_opacity / 100); ?>;"></div>
            <?php elseif ($image_mode === 'bg-left'): ?>
                <div class="bm-card__overlay bm-card__overlay--left" style="position:absolute;inset:0;z-index:1;background:linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%);opacity:<?php echo esc_attr($overlay_opacity / 100); ?>;"></div>
            <?php endif; ?>
            <div class="bm-card__content" style="position:relative;z-index:2;padding:24px;color:#fff;display:flex;flex-direction:column;width:100%;<?php echo $image_mode === 'bg-bottom' ? 'min-height:300px;justify-content:flex-end;padding-top:100px;' : ''; ?><?php echo $image_mode === 'bg-left' ? 'max-width:70%;' : ''; ?>">
                <?php echo $content; ?>
            </div>
        </div>
    <?php else: ?>
        <div class="bm-card__content" style="padding:24px;">
            <?php echo $content; ?>
        </div>
    <?php endif; ?>
</div>
