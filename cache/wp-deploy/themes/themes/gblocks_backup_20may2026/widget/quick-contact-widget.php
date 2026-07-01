<?php
/**
 * Quick contact widget markup.
 *
 * @package gblocks
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

$widget_branches = array(
	'hasanskaya' => array(
		'label'         => 'Хасанская, 19',
		'address'       => 'Санкт-Петербург, ул. Хасанская, 19',
		'coords'        => array( 59.934816, 30.500074 ),
		'phone_label'   => '+7 (921) 960-29-90',
		'phone_href'    => 'tel:+79219602990',
		'telegram_href' => 'https://t.me/+79219602990',
		'whatsapp_href' => 'https://wa.me/79219602990',
		'vk_href'       => 'https://vk.com/',
		'max_href'      => 'https://max.ru/u/f9LHodD0cOL-3Rc5_abhA7zEQ7C0WWQ8hBwkQEOdJae7Zp43viB_rtTBi94',
		'map_href'      => 'https://yandex.ru/maps/-/CPV-NTmy',
	),
	'elagin'     => array(
		'label'         => 'Елагин / Лахта',
		'address'       => 'Санкт-Петербург, район Елагина острова / Лахты',
		'coords'        => array( 59.981752, 30.262282 ),
		'phone_label'   => '+7 (950) 012‑04‑31',
		'phone_href'    => 'tel:+79500120431',
		'telegram_href' => 'https://t.me/+79500120431',
		'whatsapp_href' => 'https://wa.me/+79500120431',
		'vk_href'       => 'https://vk.com/????????????',
		'max_href'      => 'https://max.ru/????????????',
		'map_href'      => 'https://yandex.ru/maps/?pt=30.262282,59.981752&z=16&l=map',
	),
);

$default_branch      = 'hasanskaya';
$widget_payload      = array();
$yandex_maps_api_key = apply_filters( 'gblocks_yandex_maps_api_key', '' );

foreach ( $widget_branches as $branch_key => $branch ) {
	$widget_payload[ $branch_key ] = array(
		'label'         => $branch['label'],
		'address'       => $branch['address'],
		'coords'        => $branch['coords'],
		'phoneLabel'    => $branch['phone_label'],
		'phoneHref'     => $branch['phone_href'],
		'telegramHref'  => $branch['telegram_href'],
		'whatsappHref'  => $branch['whatsapp_href'],
		'vkHref'        => $branch['vk_href'],
		'maxHref'       => $branch['max_href'],
		'mapHref'       => $branch['map_href'],
	);
}

/*
 * Replace these placeholders with your own SVG strings.
 * Example:
 * $qc_widget_icon_whatsapp = '<svg ...>...</svg>';
 */
$qc_widget_icon_placeholder = '<span class="qc-widget__icon-dot" aria-hidden="true"></span>';
$qc_widget_icon_max         = '<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" viewBox="0 0 1000 1000">
  <defs>
    <linearGradient id="b">
      <stop offset="0" stop-color="#00f"/>
      <stop offset="1" stop-opacity="0"/>
      <stop offset="1" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="a">
      <stop offset="0" stop-color="#4cf"/>
      <stop offset=".662" stop-color="#53e"/>
      <stop offset="1" stop-color="#93d"/>
    </linearGradient>
    <linearGradient id="c" x1="117.847" x2="1000" y1="760.536" y2="500" gradientUnits="userSpaceOnUse" href="#a"/>
    <radialGradient id="d" cx="-87.392" cy="1166.116" r="500" fx="-87.392" fy="1166.116" gradientTransform="rotate(51.356 1551.478 559.3)scale(2.42703 1)" gradientUnits="userSpaceOnUse" href="#b"/>
  </defs>
  <rect width="1000" height="1000" fill="url(#c)" ry="249.681"/>
  <rect width="1000" height="1000" fill="url(#d)" ry="249.681"/>
  <path fill="#fff" fill-rule="evenodd" d="M508.211 878.328c-75.007 0-109.864-10.95-170.453-54.75-38.325 49.275-159.686 87.783-164.979 21.9 0-49.456-10.95-91.248-23.36-136.873-14.782-56.21-31.572-118.807-31.572-209.508 0-216.626 177.754-379.597 388.357-379.597 210.785 0 375.947 171.001 375.947 381.604.707 207.346-166.595 376.118-373.94 377.224m3.103-571.585c-102.564-5.292-182.499 65.7-200.201 177.024-14.6 92.162 11.315 204.398 33.397 210.238 10.585 2.555 37.23-18.98 53.837-35.587a189.8 189.8 0 0 0 92.71 33.032c106.273 5.112 197.08-75.794 204.215-181.95 4.154-106.382-77.67-196.486-183.958-202.574Z" clip-rule="evenodd"/>
</svg>';
$qc_widget_icon_telegram    = '<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="130.4" height="108" viewBox="0 0 130.4 108">
  <linearGradient id="a" x1="0" x2="130.412" y1="54.024" y2="54.024" gradientUnits="userSpaceOnUse">
    <stop offset="0" style="stop-color:#2aabee"/>
    <stop offset="1" style="stop-color:#229ed9"/>
  </linearGradient>
  <path d="M8.9 46.6c35-15.2 58.3-25.3 70-30.2C112.2 2.5 119.2.1 123.7 0c1 0 3.2.2 4.7 1.4 1.2 1 1.5 2.3 1.7 3.3s.4 3.1.2 4.7c-1.8 19-9.6 65.1-13.6 86.3-1.7 9-5 12-8.2 12.3-7 .6-12.3-4.6-19-9C78.9 92.1 73 87.8 62.7 81c-11.9-7.8-4.2-12.1 2.6-19.1 1.8-1.8 32.5-29.8 33.1-32.3.1-.3.1-1.5-.6-2.1s-1.7-.4-2.5-.2c-1.1.2-17.9 11.4-50.6 33.5-4.8 3.3-9.1 4.9-13 4.8-4.3-.1-12.5-2.4-18.7-4.4-7.5-2.4-13.5-3.7-13-7.9.3-2.2 3.3-4.4 8.9-6.7" style="fill-rule:evenodd;clip-rule:evenodd;fill:url(#a)"/>
</svg>';
$qc_widget_icon_vk = '<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="66.7" height="41.6" viewBox="0 0 66.7 41.6"><path d="M36.3 41.6C13.5 41.6.5 26 0 0h11.4c.4 19.1 8.8 27.2 15.5 28.8V0h10.8v16.5c6.5-.8 13.4-8.2 15.8-16.5h10.8C62.5 10.2 55 17.7 49.7 20.7c5.3 2.5 13.9 9 17.1 20.9H54.9c-2.5-7.9-8.9-14-17.2-14.9v14.9z" style="fill:#07f"/></svg>';
$qc_widget_icon_whatsapp    = '<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="35.5" height="35.5" viewBox="0 0 35.5 35.5">
  <linearGradient id="a" x1="-569.185" x2="-568.185" y1="426.601" y2="426.601" gradientTransform="matrix(0 -41.6418 -41.6418 0 17782.18 -23663.098)" gradientUnits="userSpaceOnUse">
    <stop offset="0" style="stop-color:#20b038"/>
    <stop offset="1" style="stop-color:#60d66a"/>
  </linearGradient>
  <path d="M8.7 33.1c2.7 1.6 5.9 2.5 9 2.5 9.8 0 17.8-8 17.8-17.8 0-4.7-1.8-9.2-5.2-12.6C27 1.9 22.5 0 17.8 0 8 0 0 8 0 17.8c0 3.4.9 6.6 2.7 9.5l.4.7-1.8 6.6L8 32.8z" style="fill:url(#a)"/>
  <path d="M12.4 8.8c-.4-.9-.8-.9-1.2-.9h-1c-.4 0-.9.1-1.4.7-.5.5-1.9 1.8-1.9 4.4s1.9 5.2 2.2 5.5c.3.4 3.7 5.9 9.1 8.1 4.5 1.8 5.4 1.4 6.4 1.3s3.2-1.3 3.6-2.5.4-2.3.3-2.5-.5-.4-1-.6c-.5-.3-3.2-1.6-3.7-1.7-.5-.2-.8-.3-1.2.3-.4.5-1.4 1.7-1.7 2.1s-.6.4-1.2.1c-.5-.3-2.3-.8-4.3-2.7-1.6-1.4-2.7-3.2-3-3.7s0-.8.2-1.1c.2-.2.5-.6.8-.9s.4-.5.5-.9c.2-.4.1-.7 0-.9 0-.4-1-3-1.5-4.1" style="fill-rule:evenodd;clip-rule:evenodd;fill:#fff"/>
</svg>';
$qc_widget_icon_allowed_svg = array(
	'span' => array(
		'class'       => true,
		'aria-hidden' => true,
	),
	'svg'  => array(
		'xmlns'             => true,
		'xmlns:xlink'       => true,
		'xml:space'         => true,
		'width'             => true,
		'height'            => true,
		'viewBox'           => true,
		'viewbox'           => true,
		'fill'              => true,
		'stroke'            => true,
		'stroke-width'      => true,
		'stroke-linecap'    => true,
		'stroke-linejoin'   => true,
		'aria-hidden'       => true,
		'focusable'         => true,
		'role'              => true,
		'class'             => true,
		'style'             => true,
		'preserveAspectRatio' => true,
		'preserveaspectratio' => true,
	),
	'g'    => array(
		'fill'        => true,
		'stroke'      => true,
		'stroke-width'=> true,
		'class'       => true,
		'style'       => true,
	),
	'path' => array(
		'd'                => true,
		'fill'             => true,
		'stroke'           => true,
		'stroke-width'     => true,
		'stroke-linecap'   => true,
		'stroke-linejoin'  => true,
		'fill-rule'        => true,
		'clip-rule'        => true,
		'style'            => true,
	),
	'circle' => array(
		'cx'    => true,
		'cy'    => true,
		'r'     => true,
		'fill'  => true,
		'stroke'=> true,
		'style' => true,
	),
	'rect' => array(
		'x'      => true,
		'y'      => true,
		'width'  => true,
		'height' => true,
		'rx'     => true,
		'ry'     => true,
		'fill'   => true,
		'stroke' => true,
		'style'  => true,
	),
	'defs' => array(),
	'linearGradient' => array(
		'id' => true,
		'x1' => true,
		'x2' => true,
		'y1' => true,
		'y2' => true,
		'gradientUnits' => true,
		'gradientunits' => true,
		'href' => true,
		'xlink:href' => true,
	),
	'radialGradient' => array(
		'id' => true,
		'cx' => true,
		'cy' => true,
		'r'  => true,
		'fx' => true,
		'fy' => true,
		'gradientUnits' => true,
		'gradientunits' => true,
		'gradientTransform' => true,
		'gradienttransform' => true,
		'href' => true,
		'xlink:href' => true,
	),
	'lineargradient' => array(
		'id' => true,
		'x1' => true,
		'x2' => true,
		'y1' => true,
		'y2' => true,
		'gradientunits' => true,
		'href' => true,
		'xlink:href' => true,
	),
	'radialgradient' => array(
		'id' => true,
		'cx' => true,
		'cy' => true,
		'r'  => true,
		'fx' => true,
		'fy' => true,
		'gradientunits' => true,
		'gradienttransform' => true,
		'href' => true,
		'xlink:href' => true,
	),
	'stop' => array(
		'offset'     => true,
		'stop-color' => true,
		'stop-opacity' => true,
	),
	'polygon' => array(
		'points' => true,
		'fill'   => true,
		'style'  => true,
	),
);

/**
 * Makes inline SVG ids unique per icon to avoid cross-icon gradient/style collisions.
 *
 * @param string $svg    Raw SVG markup.
 * @param string $prefix Unique icon prefix.
 * @return string
 */
function gblocks_namespace_widget_svg_ids( $svg, $prefix ) {
	if ( false === strpos( $svg, 'id="' ) ) {
		return $svg;
	}

	if ( ! preg_match_all( '/\sid="([^"]+)"/', $svg, $matches ) ) {
		return $svg;
	}

	$ids = array_unique( $matches[1] );

	foreach ( $ids as $id ) {
		$new_id = $prefix . '-' . $id;
		$svg    = preg_replace( '/(\sid=")' . preg_quote( $id, '/' ) . '(")/', '$1' . $new_id . '$2', $svg );
		$svg    = str_replace( 'url(#' . $id . ')', 'url(#' . $new_id . ')', $svg );
		$svg    = str_replace( 'href="#' . $id . '"', 'href="#' . $new_id . '"', $svg );
		$svg    = str_replace( "href='#" . $id . "'", "href='#" . $new_id . "'", $svg );
		$svg    = str_replace( 'xlink:href="#' . $id . '"', 'xlink:href="#' . $new_id . '"', $svg );
		$svg    = str_replace( "xlink:href='#" . $id . "'", "xlink:href='#" . $new_id . "'", $svg );
	}

	return $svg;
}

$qc_widget_icon_max      = gblocks_namespace_widget_svg_ids( $qc_widget_icon_max, 'qc-max' );
$qc_widget_icon_telegram = gblocks_namespace_widget_svg_ids( $qc_widget_icon_telegram, 'qc-telegram' );
$qc_widget_icon_vk       = gblocks_namespace_widget_svg_ids( $qc_widget_icon_vk, 'qc-vk' );
$qc_widget_icon_whatsapp = gblocks_namespace_widget_svg_ids( $qc_widget_icon_whatsapp, 'qc-whatsapp' );
?>
<div
	class="qc-widget"
	data-default-branch="<?php echo esc_attr( $default_branch ); ?>"
	data-branches="<?php echo esc_attr( wp_json_encode( $widget_payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) ); ?>"
	data-yandex-maps-key="<?php echo esc_attr( $yandex_maps_api_key ); ?>"
>
	<div class="qc-widget__overlay"></div>
	<button class="qc-widget__fab" type="button" aria-expanded="false" aria-label="<?php esc_attr_e( 'Открыть быстрый контакт', 'gblocks' ); ?>">
		<span class="qc-widget__fab-icon" aria-hidden="true">
<svg version="1.1" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" x="0px" y="0px" viewBox="0 0 43.7 46.3" style="enable-background:new 0 0 43.7 46.3;" xml:space="preserve">
<defs>
</defs>
<g>
	<path d="M17.9,28.7c0.1,0.2,0.2,0.4,0.4,0.7c0.6-0.3,1.2-0.6,1.8-0.9c0,0.3,0,0.6-0.1,0.9c0,0.1-0.1,0.2-0.2,0.2
		c-0.3,0.2-0.7,0.4-1.1,0.6c0.3,0.6,0.6,1.2,0.9,1.7c0.1,0.2,0.1,0.4,0.1,0.5c-0.1,0.7-0.1,1.5-0.2,2.3c-0.1-0.1-0.1-0.1-0.1-0.2
		c-0.9-1.7-1.7-3.4-2.6-5.1c-0.2-0.3-0.2-0.6,0-0.9c0-0.1,0-0.2-0.1-0.3c-1.1-1.7-2.5-3.1-4.3-4.1c-1.2-0.7-2.5-1.3-3.7-2
		C6.2,20.8,4,19,2.4,16.6C0.9,14.4,0,12,0,9.4c0-3,1-5.6,3.4-7.5C4.7,0.8,6.3,0.2,8,0c4-0.3,7.1,1.3,9.7,4.2
		c1.7,1.9,2.7,4.1,3.2,6.6c0.3,1.9,0.1,3.7-0.3,5.6c-0.3,1.4-0.6,2.9-0.8,4.3c-0.2,1.6-0.1,3.2,0.4,4.8c0.2,0.6,0,1.3,0,1.9
		c0,0.1-0.1,0.1-0.2,0.2C19.3,27.9,18.6,28.3,17.9,28.7z M13.2,22.2c1.6,1.5,3.4,2.8,4.8,4.6c0.2-0.1,0.4-0.2,0.6-0.3
		C18,24.3,18,22,17.9,19.9c-0.7,0.5-1.4,1-2.2,1.4C14.9,21.7,14,21.9,13.2,22.2z M5.1,2.4c0.5,1.1,1,2.1,1.5,3.1
		c0.9-0.5,1.7-0.9,2.6-1.3C8.7,3.3,8.2,2.4,7.8,1.5C6.8,1.6,5.9,1.9,5.1,2.4z M1.9,12.5C2.2,13.4,2.6,14.2,3,15c1-0.5,1.9-1,2.8-1.5
		c-0.4-0.8-0.8-1.6-1.2-2.4C3.7,11.6,2.8,12,1.9,12.5z M4.5,2.8C4.2,3,4,3.2,3.8,3.4C3.5,3.6,3.3,3.9,3.1,4.2
		C2.5,4.9,2.5,4.9,2.9,5.8c0.2,0.5,0.4,0.9,0.7,1.4C4.4,6.7,5.2,6.3,6,5.9C5.5,4.8,5,3.9,4.5,2.8z M15.1,16.4
		c-0.4-0.8-0.8-1.6-1.2-2.5c-0.9,0.5-1.7,0.9-2.6,1.4c0.4,0.8,0.8,1.6,1.2,2.5C13.4,17.3,14.2,16.9,15.1,16.4z M13.6,13.3
		c-0.4-0.8-0.8-1.6-1.2-2.5c-0.9,0.5-1.7,0.9-2.6,1.3c0.4,0.8,0.8,1.7,1.2,2.5C11.9,14.2,12.7,13.8,13.6,13.3z M10.4,15
		c-0.4-0.8-0.8-1.7-1.2-2.5c-0.9,0.4-1.7,0.9-2.5,1.3c0.4,0.8,0.8,1.7,1.2,2.5C8.7,15.9,9.6,15.4,10.4,15z M10.9,7.8
		C10,8.3,9.2,8.7,8.3,9.2c0.4,0.8,0.8,1.6,1.2,2.4c0.9-0.5,1.7-0.9,2.6-1.3C11.7,9.4,11.3,8.7,10.9,7.8z M8.2,16.9
		c0.4,0.8,0.8,1.6,1.3,2.5c0.8-0.4,1.6-0.9,2.5-1.3c-0.4-0.8-0.8-1.6-1.2-2.5C9.8,16,9,16.5,8.2,16.9z M9.4,4.8
		C8.6,5.3,7.7,5.7,6.9,6.2C7.3,7,7.6,7.8,8,8.6c0.9-0.5,1.7-0.9,2.6-1.3C10.2,6.4,9.8,5.6,9.4,4.8z M7.3,16.6
		c-0.4-0.8-0.8-1.6-1.2-2.5c-0.9,0.5-1.8,0.9-2.8,1.4c0.6,0.8,1.2,1.5,1.8,2.2C5.9,17.3,6.6,17,7.3,16.6z M6.4,13.2
		c0.8-0.4,1.7-0.9,2.5-1.3c-0.4-0.8-0.8-1.6-1.2-2.4c-0.9,0.4-1.7,0.9-2.5,1.3C5.6,11.6,6,12.4,6.4,13.2z M15.4,9.3
		c-0.8,0.4-1.6,0.9-2.5,1.3c0.4,0.9,0.8,1.7,1.2,2.5c0.8-0.4,1.6-0.9,2.4-1.3C16.2,10.9,15.8,10.1,15.4,9.3z M15.8,16.1
		c0.8-0.4,1.6-0.8,2.4-1.3c-0.4-0.8-0.8-1.7-1.2-2.5c-0.8,0.4-1.6,0.9-2.4,1.3C14.9,14.5,15.3,15.3,15.8,16.1z M12.8,18.4
		c0.3,0.7,0.6,1.3,0.9,1.9c0,0.1,0.2,0.2,0.3,0.2c0.9-0.3,1.8-0.7,2.5-1.4c-0.4-0.7-0.7-1.4-1.1-2.1C14.6,17.4,13.7,17.9,12.8,18.4z
		 M6.3,6.5C5.4,6.9,4.6,7.3,3.8,7.8c0.4,0.8,0.7,1.6,1.1,2.4c0.8-0.4,1.7-0.9,2.5-1.3C7,8.1,6.7,7.3,6.3,6.5z M15.1,8.7
		c-0.4-0.8-0.8-1.6-1.2-2.4c-0.8,0.4-1.6,0.9-2.4,1.3c0.4,0.8,0.8,1.6,1.2,2.4C13.5,9.5,14.3,9.1,15.1,8.7z M11.2,6.9
		c0.8-0.4,1.6-0.8,2.4-1.3c-0.4-0.8-0.8-1.6-1.2-2.4c-0.8,0.4-1.6,0.8-2.4,1.2C10.4,5.3,10.8,6.1,11.2,6.9z M19.3,10.3
		c-0.3-0.9-0.6-1.7-0.9-2.6C17.6,8.2,16.8,8.6,16,9c0.4,0.8,0.8,1.6,1.2,2.5C17.9,11.1,18.6,10.7,19.3,10.3z M18.2,7.1
		c-0.5-0.7-1-1.4-1.5-2c0-0.1-0.2-0.1-0.2-0.1c-0.6,0.3-1.3,0.7-1.9,1c0.4,0.8,0.8,1.6,1.2,2.4C16.5,8,17.3,7.6,18.2,7.1z M3.2,8.1
		C2.6,8.4,2.1,8.7,1.5,9C1.5,9,1.4,9.1,1.4,9.2c0,0.9,0.1,1.8,0.3,2.7c0.9-0.5,1.7-0.9,2.6-1.4C4,9.7,3.6,8.9,3.2,8.1z M9.7,3.9
		c0.8-0.4,1.6-0.8,2.3-1.2c-0.4-0.9-0.4-0.9-1.1-1.1c-0.8-0.2-1.6-0.3-2.4-0.2C8.9,2.3,9.3,3.1,9.7,3.9z M13.2,20.7
		c-0.3-0.7-0.6-1.4-1-2c-0.8,0.4-1.6,0.8-2.4,1.3c0.3,0.6,0.3,0.6,0.8,0.6c0.1,0,0.1,0,0.2,0C11.5,20.8,12.3,20.7,13.2,20.7z
		 M17,18.6c0.7-0.7,1.1-1.5,1.5-2.3c0.2-0.4,0.1-0.6-0.1-0.9c-0.8,0.4-1.6,0.8-2.4,1.2C16.4,17.3,16.7,18,17,18.6z M18.7,14.5
		c0.4-0.1,0.6-0.3,0.6-0.7c0-0.3,0.1-0.5,0.1-0.8c0-0.6,0-1.2,0-1.9c-0.7,0.4-1.3,0.7-1.9,1C17.9,12.9,18.3,13.7,18.7,14.5z
		 M14.2,5.4c0.6-0.3,1.2-0.6,1.9-1c-0.8-0.6-1.6-1.1-2.3-1.6c0,0-0.1,0-0.2,0C13.4,2.8,13.2,2.9,13,3C13.4,3.8,13.8,4.6,14.2,5.4z
		 M5.8,18.2c0,0,0,0.1,0,0.1c0.8,0.5,1.6,0.9,2.3,1.4c0.3,0.2,0.5,0.2,0.7-0.1C8.4,18.8,8,18,7.6,17.2C7,17.5,6.4,17.9,5.8,18.2z
		 M2.1,5.7C1.8,6.6,1.5,7.4,1.4,8.3C2,8,2.4,7.7,2.9,7.5C2.7,6.9,2.4,6.3,2.1,5.7z"></path>
	<path d="M37.1,44.5c-1.5-0.1-3.2-0.2-4.9-0.3c-1.1-0.1-2.2-0.2-3.3-0.2c-1.8-0.1-3.6-0.3-5.4-0.4c-0.7,0-1.3-0.1-2-0.1
		c-1.4-0.1-2.1-0.9-1.9-2.3c0.1-1.4,0.2-2.8,0.4-4.2c0.2-1.9,0.3-3.7,0.5-5.6c0.1-1.4,0.2-2.8,0.4-4.2c0.2-2,0.3-3.9,0.5-5.9
		c0.1-1.6,0.3-3.2,0.4-4.8c0.2-2,0.3-3.9,0.5-5.9C22.4,9.6,23.2,9,24.1,9c2.9,0,5.8,0.1,8.7,0.1c2.5,0,4.9,0.1,7.4,0.1
		c0.9,0,1.7,0.5,1.9,1.3c0.1,0.5,0.1,1,0,1.4c-0.1,1.5-0.2,3-0.4,4.5c-0.1,1.7-0.3,3.3-0.4,5c-0.1,1.5-0.2,2.9-0.4,4.4
		c-0.2,2.2-0.4,4.4-0.6,6.6c-0.1,1.4-0.2,2.8-0.4,4.2c-0.2,2-0.4,4.1-0.5,6.1C39.3,43.7,38.3,44.5,37.1,44.5z M21,38.5
		c5.8,0.3,11.6,0.7,17.3,1c0.8-9.3,1.6-18.5,2.4-27.8c-5.8-0.1-11.6-0.2-17.3-0.4C22.6,20.5,21.8,29.5,21,38.5z M30.1,42.1
		c0.1,0,0.2,0,0.4,0c0.3,0,0.5-0.3,0.5-0.6c0-0.3-0.1-0.5-0.4-0.6c-0.8-0.1-1.5-0.1-2.3-0.1c-0.3,0-0.5,0.2-0.5,0.7
		c0,0.4,0.1,0.5,0.5,0.6C28.8,42,29.4,42,30.1,42.1z M32.1,10.6C32.1,10.6,32.1,10.6,32.1,10.6c0.6,0.1,1.3,0.1,1.9,0.1
		c0.2,0,0.4-0.1,0.4-0.3c0-0.1-0.2-0.3-0.4-0.3c-1.2,0-2.5,0-3.7-0.1c-0.2,0-0.4,0-0.4,0.3c0,0.3,0.2,0.3,0.4,0.3
		C30.8,10.6,31.4,10.6,32.1,10.6z"></path>
	<path d="M20.6,43.7c0.8,0.5,1.5,0.4,2.3,0.4c2.7,0.2,5.5,0.4,8.2,0.6c2.1,0.1,4.2,0.3,6.3,0.4c1.4,0.1,2.6-0.9,2.7-2.3
		c0.2-3,0.5-5.9,0.8-8.9c0.2-2.2,0.4-4.4,0.6-6.7c0.2-2.2,0.4-4.3,0.6-6.5c0.2-2.2,0.4-4.4,0.6-6.6c0.1-0.8,0.1-1.7,0.2-2.5
		c0.1-0.5,0-1-0.3-1.5c0.5,0.1,1.1,0.8,1.2,1.4c0,0.5,0,1,0,1.5c-0.2,2.7-0.5,5.3-0.7,8c-0.2,2-0.3,3.9-0.5,5.9
		c-0.2,2.2-0.4,4.4-0.6,6.6c-0.1,1.7-0.3,3.3-0.4,5c-0.1,1.4-0.3,2.9-0.4,4.3c0,0.4-0.1,0.9-0.2,1.3c-0.3,1.3-1.3,2.1-2.6,2
		c-1.1,0-2.2-0.1-3.3-0.2c-1.4-0.1-2.8-0.2-4.2-0.3c-2-0.2-4-0.3-6-0.5c-0.7-0.1-1.5-0.1-2.2-0.2C21.8,45,21.1,44.6,20.6,43.7z"></path>
	<path d="M31.1,24.5c0.5-0.6,1-1.2,0.9-2c-0.4,0-0.9-0.1-1.3-0.1c-0.9,0-1.8,0-2.8-0.1c-0.8,0-1.3-0.7-1.3-1.5
		c0.1-1.2,0.2-2.3,0.3-3.5c0-0.4,0-0.8,0.1-1.2c0.1-0.8,0.7-1.2,1.5-1.2c0.4,0,0.8,0,1.3,0.1c1.3,0,2.5,0,3.8,0.1
		c1.2,0,2.5,0.1,3.7,0.1c0.8,0,1.3,0.6,1.3,1.4c-0.1,1.4-0.2,2.9-0.4,4.3c0,0.3,0,0.5-0.1,0.8c-0.2,0.7-0.6,1-1.3,1
		c-0.8,0-1.5,0-2.3-0.1c-0.2,0-0.4,0-0.5,0.2C33.4,23.8,32.4,24.2,31.1,24.5z M35.2,18.1c-0.4,0-0.7,0.4-0.7,0.8
		c0,0.4,0.3,0.7,0.7,0.7c0.4,0,0.7-0.4,0.7-0.8C36,18.4,35.6,18.1,35.2,18.1z M30.2,17.9c-0.4,0-0.7,0.3-0.7,0.7
		c0,0.4,0.3,0.7,0.7,0.7c0.4,0,0.7-0.4,0.7-0.8C30.9,18.2,30.6,17.9,30.2,17.9z M32.8,18c-0.4,0-0.7,0.3-0.7,0.7
		c0,0.4,0.3,0.8,0.7,0.8c0.4,0,0.7-0.4,0.7-0.7C33.4,18.3,33.1,18,32.8,18z"></path>
	<path d="M25.6,27.7c-0.1-1.4,0.7-2.3,1.8-2.8c0.6-0.3,1-0.1,1.2,0.5c0.2,0.6,0.4,1.2,0.6,1.7c0.1,0.4,0,0.7-0.3,0.9
		c-0.1,0.1-0.3,0.2-0.4,0.3c-0.3,0.2-0.5,0.5-0.3,0.9c0.5,1.1,1.2,2.1,2.2,2.9c0.4,0.3,0.6,0.3,1-0.1c0.6-0.5,0.9-0.6,1.6-0.1
		c0.4,0.3,0.9,0.6,1.3,1c0.5,0.4,0.5,1.1,0,1.5c-0.6,0.5-1.3,1-2.2,0.9c-0.8-0.1-1.4-0.4-2.1-0.8c-2.5-1.5-3.9-3.8-4.2-6.7
		C25.6,27.9,25.6,27.8,25.6,27.7z"></path>
</g>
</svg>

		</span>
	</button>

	<aside class="qc-widget__panel" aria-hidden="true" role="dialog" aria-label="<?php esc_attr_e( 'Быстрая связь', 'gblocks' ); ?>">
		<div class="qc-widget__handle" aria-hidden="true"></div>
		<button class="qc-widget__close" type="button" aria-label="<?php esc_attr_e( 'Закрыть', 'gblocks' ); ?>">&times;</button>
		<h2 class="qc-widget__title"><?php esc_html_e( 'Связаться с нами', 'gblocks' ); ?></h2>
		<div class="qc-widget__scroll">
			<div class="qc-widget__content">	
				<div class="qc-widget__map" id="qc-widget-map" aria-label="<?php esc_attr_e( 'Карта филиалов', 'gblocks' ); ?>">
					<div class="qc-widget__map-trigger" id="qc-widget-map-trigger" role="button" tabindex="0" aria-label="<?php esc_attr_e( 'Показать карту', 'gblocks' ); ?>">
						<span class="qc-widget__map-trigger-title"><?php esc_html_e( 'Показать карту', 'gblocks' ); ?></span>
						<span class="qc-widget__map-trigger-note"><?php esc_html_e( 'Нажмите, чтобы открыть карту', 'gblocks' ); ?></span>
					</div>
				</div>

				<div class="qc-widget__card">
					<p class="qc-widget__label"><?php esc_html_e( 'Активный филиал:', 'gblocks' ); ?></p>
					<label class="screen-reader-text" for="qc-widget-branch"><?php esc_html_e( 'Выберите филиал', 'gblocks' ); ?></label>
					<div class="qc-widget__select-wrap">
						<select class="qc-widget__select" id="qc-widget-branch">
							<?php foreach ( $widget_branches as $branch_key => $branch ) : ?>
								<option value="<?php echo esc_attr( $branch_key ); ?>" <?php selected( $default_branch, $branch_key ); ?>>
									<?php echo esc_html( $branch['label'] ); ?>
								</option>
							<?php endforeach; ?>
						</select>
					</div>
					<a class="qc-widget__branch-map-link" id="qc-widget-address" href="<?php echo esc_url( $widget_branches[ $default_branch ]['map_href'] ); ?>" target="_blank" rel="noopener" aria-label="<?php esc_attr_e( 'Как добраться', 'gblocks' ); ?>">
						<span class="qc-widget__branch-map-link-icon" aria-hidden="true">
							<svg viewBox="0 0 24 24" focusable="false"><path d="M12 2c-3.86 0-7 3.14-7 7 0 5.25 7 13 7 13s7-7.75 7-13c0-3.86-3.14-7-7-7Zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5Z"/></svg>
						</span>
					</a>

					<div class="qc-widget__meta">
						<div class="qc-widget__callout">
							<span class="qc-widget__callout-label"><?php esc_html_e( 'Звоните с 10:00 до 21:00', 'gblocks' ); ?>
							<a class="qc-widget__callout-phone" id="qc-widget-phone-text" href="<?php echo esc_url( $widget_branches[ $default_branch ]['phone_href'] ); ?>">
								<?php echo esc_html( $widget_branches[ $default_branch ]['phone_label'] ); ?>
							</a>
							</span>
						</div>
						<p class="qc-widget__meta-title"><?php esc_html_e( 'Пишите в мессенджеры круглосуточно:', 'gblocks' ); ?></p>
					</div>

					<div class="qc-widget__icons">
						<a class="qc-widget__icon-link" id="qc-widget-max" href="<?php echo esc_url( $widget_branches[ $default_branch ]['max_href'] ); ?>" target="_blank" rel="noopener" aria-label="<?php esc_attr_e( 'Макс', 'gblocks' ); ?>">
							<?php echo $qc_widget_icon_max; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
						</a>
						<a class="qc-widget__icon-link" id="qc-widget-telegram" href="<?php echo esc_url( $widget_branches[ $default_branch ]['telegram_href'] ); ?>" target="_blank" rel="noopener" aria-label="<?php esc_attr_e( 'Telegram', 'gblocks' ); ?>">
							<?php echo $qc_widget_icon_telegram; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
						</a>
						<a class="qc-widget__icon-link" id="qc-widget-vk" href="<?php echo esc_url( $widget_branches[ $default_branch ]['vk_href'] ); ?>" target="_blank" rel="noopener" aria-label="<?php esc_attr_e( 'ВКонтакте', 'gblocks' ); ?>">
							<?php echo $qc_widget_icon_vk; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
						</a>
						<a class="qc-widget__icon-link" id="qc-widget-whatsapp" href="<?php echo esc_url( $widget_branches[ $default_branch ]['whatsapp_href'] ); ?>" target="_blank" rel="noopener" aria-label="<?php esc_attr_e( 'WhatsApp', 'gblocks' ); ?>">
							<?php echo $qc_widget_icon_whatsapp; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
						</a>
					</div>

					<div class="qc-widget__lead">
						<h3 class="qc-widget__lead-title"><?php esc_html_e( 'Оставить заявку', 'gblocks' ); ?></h3>
						<div class="qc-widget__cf7">
							<?php echo do_shortcode( '[contact-form-7 id="0e2b87d" title="formQuick"]' ); ?>
						</div>
					</div>
				</div>
			</div>
		</div>
	</aside>
</div>
