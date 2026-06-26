<?php
$wrapper_attr = get_block_wrapper_attributes([
    'class' => 'splide'
]);

$slides_desktop = (int)($attributes['slidesDesktop'] ?? 3);
$slides_tablet  = (int)($attributes['slidesTablet'] ?? 2);
$slides_mobile  = (int)($attributes['slidesMobile'] ?? 1);
$gap            = (int)($attributes['gap'] ?? 16);
$autoplay       = !empty($attributes['autoplay']);
$autoplay_speed = (int)($attributes['autoplaySpeed'] ?? 3000);
$arrows         = !empty($attributes['arrows']);
$dots           = !empty($attributes['dots']);
$loop           = !empty($attributes['loop']);
$height         = $attributes['height'] ?? '';

// Build JSON attributes using htmlspecialchars to avoid quote conflicts
$splide_json = htmlspecialchars(json_encode([
    'perPage' => $slides_desktop,
    'perMove' => 1,
    'gap' => $gap . 'px',
    'autoplay' => $autoplay,
    'interval' => $autoplay_speed,
    'arrows' => $arrows,
    'pagination' => $dots,
    'type' => $loop ? 'loop' : 'slide',
    'breakpoints' => [
        1024 => ['perPage' => $slides_tablet],
        640  => ['perPage' => $slides_mobile],
    ],
]), ENT_QUOTES, 'UTF-8');
?>
<div <?php echo $wrapper_attr; ?>
    data-bm-slider='<?php echo $splide_json; ?>'
    <?php echo $height ? 'style="min-height:' . esc_attr($height) . '"' : ''; ?>
>
    <div class="splide__track">
        <div class="splide__list">
            <?php echo $content; ?>
        </div>
    </div>
</div>
