<?php
// Build site - generates output/index.html from sections + config
header('Content-Type: application/json; charset=utf-8');
// Проверка авторизации (кроме CLI)
if (php_sapi_name() !== 'cli') {
    session_start();
    if (empty($_SESSION['admin_logged_in'])) {
        http_response_code(403);
        echo json_encode(['error' => 'Unauthorized']);
        exit;
    }
}

$dataFile = __DIR__ . '/../data/sections.json';
$catFile = __DIR__ . '/../data/categories.json';
$configFile = __DIR__ . '/../data/config.json';
$templateFile = __DIR__ . '/../templates/head.html';
$outputFile = __DIR__ . '/../output/index.html';

function loadJson($path, $default = []) {
    if (!file_exists($path)) return $default;
    return json_decode(file_get_contents($path), true) ?: $default;
}

$sections = loadJson($dataFile);
$categories = loadJson($catFile, [
    ['id' => 'main', 'name' => 'Основное', 'order' => 0],
    ['id' => 'promo', 'name' => 'Акции и предложения', 'order' => 1],
    ['id' => 'info', 'name' => 'Полезная информация', 'order' => 2],
]);
$config = loadJson($configFile);

$catNames = []; $catOrder = []; $catColors = [];
foreach ($categories as $c) {
    $catNames[$c['id']] = $c['name'] ?? $c['id'];
    $catOrder[$c['id']] = $c['order'] ?? 0;
    $catColors[$c['id']] = $c['color'] ?? 'green';
}
uksort($catOrder, function($a, $b) use ($catOrder) {
    return ($catOrder[$a] ?? 0) - ($catOrder[$b] ?? 0);
});

$headTemplate = file_exists($templateFile) ? file_get_contents($templateFile) : '';

$groups = [];
foreach ($sections as $s) {
    $groups[$s['category'] ?? 'main'][] = $s;
}

// Build menu HTML
// Build section CSS
$sectionCss = "";
foreach ($sections as $s) {
    $css = $s["css"] ?? "";
    if (!empty($css)) {
        $sectionCss .= "/* " . ($s["title"] ?? $s["id"]) . " */\n" . $css . "\n";
    }
}

$catColorCss = "";
foreach ($catColors as $cat => $raw) {
    if (empty($groups[$cat])) continue;
    $displayName = $catNames[$cat] ?? $cat;
    $menuHtml .= '<div class="menu-category">' . htmlspecialchars($displayName) . '</div>';
    foreach ($groups[$cat] as $s) {
        $title = htmlspecialchars($s['title'] ?? $s['id']);
        $icon = htmlspecialchars($s['icon'] ?? 'file-text');
        $desc = htmlspecialchars($s['menuDesc'] ?? '');
        $label = $desc ? "<small>$desc</small>" : '';
        $catColor = $catColors[$s['category'] ?? 'main'] ?? 'green';
        $menuHtml .= '<li data-cat-color="' . $catColor . '" onclick="openFullscreen(\'' . $s['id'] . '\')">';
        $menuHtml .= '<span class="menu-icon-wrap ' . $catColor . '"><i data-lucide="' . $icon . '"></i></span>';
        $menuHtml .= '<span class="menu-label">' . $title . $label . '</span>';
        $menuHtml .= '<span class="menu-arrow"><i data-lucide="chevron-right"></i></span></li>';
    }
}

// Build section blocks
$blocksHtml = '';
foreach ($sections as $s) {
    $sid = $s['id'];
    $title = htmlspecialchars($s['title'] ?? $sid);
    $html = $s['html'] ?? '';
    $blocksHtml .= '<div class="fullscreen-overlay" id="' . $sid . '">';
    $blocksHtml .= '<div class="fullscreen-bar">';
    $blocksHtml .= '<span class="fullscreen-bar-left" onclick="closeFullscreen(\'' . $sid . '\')"><i data-lucide="chevron-left"></i> Назад</span>';
    $blocksHtml .= '<span class="fullscreen-bar-title">' . $title . '</span>';
    $blocksHtml .= '<span class="fullscreen-bar-right" onclick="closeFullscreen(\'' . $sid . '\')"><i data-lucide="x"></i></span>';
    $blocksHtml .= '</div>';
    $blocksHtml .= '<div class="fullscreen-content">' . $html . '</div>';
    $blocksHtml .= '</div>';
}

// Header
$h = $config['header'] ?? [];
$headerHtml = '<header class="header"><div class="header-top"><div class="header-top-left"><span class="header-logo">'
    . ($h['logo'] ?? '🎾') . '</span></div></div>'
    . '<div class="header-school-name">' . htmlspecialchars($h['schoolName'] ?? 'Школа тенниса') . '</div>'
    . '<div class="header-subtitle">' . htmlspecialchars($h['subtitle'] ?? '') . '</div></header>';

// Footer
$f = $config['footer'] ?? [];
$footerHtml = (!empty($f['enabled']) && !empty($f['html'])) ? $f['html'] : '';

// Scripts (use single quotes in JS to avoid escaping hell)
$js = "function D(e){return document.getElementById(e)}var _sp=0;"
    . "window.openFullscreen=function(e){var t=D(e);if(t){_sp=window.scrollY;document.body.style.overflow='hidden';document.body.style.position='fixed';document.body.style.top='-'+_sp+'px';document.body.style.width='100%';t.classList.add('open')}};"
    . "window.closeFullscreen=function(e){var t=D(e);if(t){t.classList.remove('open');document.body.style.overflow='';document.body.style.position='';document.body.style.top='';document.body.style.width='';window.scrollTo(0,_sp)}};"
    . "window.openBookingPanel=function(){openFullscreen('fs-booking-panel');return false};"
    . "window.openContactsPanel=function(){openFullscreen('fs-contacts');return false};"
    . 'window.openImageViewer=function(s,t){var o=document.createElement("div");o.style.cssText="position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;cursor:pointer";var l=document.createElement("div");l.style.cssText="max-width:90vw;max-height:90vh;position:relative";var i=document.createElement("img");i.src=s;i.style.cssText="max-width:100%;max-height:90vh;border-radius:8px;box-shadow:0 8px 32px rgba(0,0,0,.3)";var c=document.createElement("div");c.textContent="\\u2715 \\u0417\\u0430\\u043a\\u0440\\u044b\\u0442\\u044c";c.style.cssText="position:absolute;top:-32px;right:0;color:#fff;font-size:14px;cursor:pointer;padding:4px 8px;border-radius:4px;background:rgba(0,0,0,.3)";l.appendChild(i);l.appendChild(c);o.appendChild(l);document.body.appendChild(o);o.onclick=function(){document.body.removeChild(o)};return false};'
    . "window.toggleAccordion=function(e){var t=e.nextElementSibling;if(t){var n=e.querySelector('.accordion-arrow');if(t.classList.contains('open')){t.classList.remove('open');t.style.height='0';if(n)n.style.transform='rotate(0deg)'}else{t.classList.add('open');t.style.height=t.scrollHeight+'px';if(n)n.style.transform='rotate(180deg)'}}};"
    . "setTimeout(function(){try{if(typeof tippy!=='undefined'){tippy('[data-tippy-content]',{theme:'light',animation:'shift-away',duration:[200,150],maxWidth:280,arrow:true})}}catch(e){}},100);"
    . "setTimeout(function(){var v=D('bookingVideo');if(v){var s=v.querySelector('source');if(s){s.onerror=function(){v.style.display='none';var p=v.parentElement;if(p){p.innerHTML='';lucide.createIcons()}}}}},200);"
    . "document.querySelectorAll('.fullscreen-overlay').forEach(function(el){var sx=0,curX=0,dr=false;el.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;curX=0;dr=false},{passive:true});el.addEventListener('touchmove',function(e){var dx=e.touches[0].clientX-sx;if(dx>10&&Math.abs(dx)>Math.abs(e.touches[0].clientY-sx)+5){dr=true;curX=dx;el.style.transform='translateX('+dx+'px)';el.style.opacity=0.6+(1-Math.min(1,dx/300))*0.4}},{passive:true});el.addEventListener('touchend',function(){if(dr&&curX>100){el.classList.remove('open');document.body.style.overflow='';document.body.style.position='';document.body.style.top='';document.body.style.width='';window.scrollTo(0,_sp)}el.style.transform='';el.style.opacity='';dr=false},{passive:true})});"
    . "lucide.createIcons();";

$scripts = '<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>&#127934;</text></svg>">'
    . '<script src="js/popper.min.js"></script>'
    . '<script src="js/tippy.min.js"></script>'
    . '<script src="js/lucide.min.js"></script>'
    . '<script>' . $js . '</script>';

// Assemble
$output = str_replace('MCLASS:SECTION_MENU', '<ul class="section-menu">' . "\n" . $menuHtml . "\n" . '</ul>', $headTemplate);
$output = str_replace('MSECTIONS:SECTION_BLOCKS', $blocksHtml, $output);
$output = str_replace('MSCRIPTS:SCRIPTS_PLACEHOLDER', $scripts, $output);
$output = str_replace('MHEADER:HEADER_PLACEHOLDER', $headerHtml, $output);
$output = str_replace('MFOOTER:FOOTER_PLACEHOLDER', $footerHtml, $output);

file_put_contents($outputFile, $output);
$size = strlen($output);
echo json_encode(['ok' => true, 'message' => 'Saved', 'size' => $size], JSON_UNESCAPED_UNICODE);
