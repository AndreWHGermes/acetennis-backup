<?php
// Build site - generates index.html from sections + config
header("Content-Type: application/json; charset=utf-8");

$dataFile = __DIR__ . "/../data/sections.json";
$catFile = __DIR__ . "/../data/categories.json";
$configFile = __DIR__ . "/../data/config.json";
$templateFile = __DIR__ . "/../templates/head.html";
$outputFile = __DIR__ . "/../index.html";

function loadJson($path, $default = []) {
    if (!file_exists($path)) return $default;
    return json_decode(file_get_contents($path), true) ?: $default;
}

$sections = loadJson($dataFile);
$categories = loadJson($catFile, [
    ["id" => "main", "name" => "Основное", "order" => 0],
    ["id" => "promo", "name" => "Акции и предложения", "order" => 1],
    ["id" => "info", "name" => "Полезная информация", "order" => 2],
]);
$config = loadJson($configFile);

$catNames = []; $catOrder = []; $catColors = [];
foreach ($categories as $c) {
    $catNames[$c["id"]] = $c["name"] ?? $c["id"];
    $catOrder[$c["id"]] = $c["order"] ?? 0;
    if (!empty($c["color"])) $catColors[$c["id"]] = $c["color"];
}
uksort($catOrder, function($a, $b) use ($catOrder) {
    return ($catOrder[$a] ?? 0) - ($catOrder[$b] ?? 0);
});

$headTemplate = file_exists($templateFile) ? file_get_contents($templateFile) : "";

$groups = [];
foreach ($sections as $s) {
    $groups[$s["category"] ?? "main"][] = $s;
}

// Build menu HTML
$menuHtml = "";
foreach ($catOrder as $cat => $order) {
    if (empty($groups[$cat])) continue;
    $displayName = $catNames[$cat] ?? $cat;
    $colorAttr = !empty($catColors[$cat]) ? ' data-cat-color="' . $catColors[$cat] . '"' : "";
    $menuHtml .= '<div class="menu-category"' . $colorAttr . '>' . htmlspecialchars($displayName) . '</div>';
    foreach ($groups[$cat] as $s) {
        $title = htmlspecialchars($s["title"] ?? $s["id"]);
        $icon = htmlspecialchars($s["icon"] ?? "file-text");
        $iconHtml = ($icon === "file-text" || !$icon) ? "❓" : '<i data-lucide="' . $icon . '"></i>';
        $desc = htmlspecialchars($s["menuDesc"] ?? "");
        $label = $desc ? "<small>$desc</small>" : "";
        $catColorAttr = !empty($catColors[$cat]) ? ' data-cat-color="' . $catColors[$cat] . '"' : "";

        $openMode = $s["openMode"] ?? "fullscreen";
        $openFn = ($openMode === "bottom-sheet") ? "openBottomSheet" : "openFullscreen";
        $menuHtml .= '<li onclick="' . $openFn . "('" . $s["id"] . "')\"" . $catColorAttr . ">";
        $menuHtml .= '<span class="menu-icon-wrap">' . $iconHtml . '</span>';
        $menuHtml .= '<span class="menu-label">' . $title . $label . '</span>';
        $menuHtml .= '<span class="menu-arrow"><i data-lucide="chevron-right"></i></span></li>';
    }
}

// Build section blocks
$blocksHtml = "";
foreach ($sections as $s) {
    $sid = $s["id"];
    $title = htmlspecialchars($s["title"] ?? $sid);
    $html = $s["html"] ?? "";
    $openMode = $s["openMode"] ?? "fullscreen";

    if ($openMode === "bottom-sheet") {
        $blocksHtml .= '<div class="bottom-sheet-overlay" id="' . $sid . '">';
        $blocksHtml .= '<div class="bottom-sheet-handle"></div>';
        $blocksHtml .= '<div class="bottom-sheet-bar">';
        $blocksHtml .= '<span class="bottom-sheet-bar-title">' . $title . '</span>';
        $blocksHtml .= '<span class="bottom-sheet-close" onclick="closeBottomSheet(\'' . $sid . '\')"><i data-lucide="x"></i></span>';
        $blocksHtml .= '</div>';
        $blocksHtml .= '<div class="bottom-sheet-content">' . $html . '</div>';
        $blocksHtml .= '</div>';
    } else {
        $blocksHtml .= '<div class="fullscreen-overlay" id="' . $sid . '">';
        $blocksHtml .= '<div class="fullscreen-bar">';
        $blocksHtml .= '<span class="fullscreen-bar-left" onclick="closeFullscreen(\'' . $sid . '\')"><i data-lucide="chevron-left"></i> Назад</span>';
        $blocksHtml .= '<span class="fullscreen-bar-title">' . $title . '</span>';
        $blocksHtml .= '<span class="fullscreen-bar-right" onclick="closeFullscreen(\'' . $sid . '\')"><i data-lucide="x"></i></span>';
        $blocksHtml .= '</div>';
        $blocksHtml .= '<div class="fullscreen-content">' . $html . '</div>';
        $blocksHtml .= '</div>';
    }
}

// Header
$h = $config["header"] ?? [];
$headerHtml = '<header class="header"><div class="header-top"><div class="header-top-left"><span class="header-logo">'
    . ($h["logo"] ?? "🎾") . '</span></div></div>'
    . '<div class="header-school-name">' . htmlspecialchars($h["schoolName"] ?? "Школа тенниса") . '</div>'
    . '<div class="header-subtitle">' . htmlspecialchars($h["subtitle"] ?? "") . '</div></header>';

// Footer
$f = $config["footer"] ?? [];
$footerHtml = (!empty($f["enabled"]) && !empty($f["html"])) ? $f["html"] : "";

// Build section lookup map for anchor handler JS
$sectionLookup = [];
foreach ($sections as $s) {
    $om = $s["openMode"] ?? "fullscreen";
    $sectionLookup[] = ["id" => $s["id"], "mode" => $om];
}
$sectionLookupJson = json_encode($sectionLookup, JSON_UNESCAPED_UNICODE);

// Scripts
$anchorHandler = "document.addEventListener('click',function(e){"
    . "var a=e.target.closest('a[href^=\"#\"]');"
    . "if(!a)return;"
    . "var id=a.getAttribute('href').substring(1);"
    . "if(window._sectionModes&&window._sectionModes.some(function(s){return s.id===id})){"
    . "e.preventDefault();window.openSection(id);}});";

$js = "function D(e){return document.getElementById(e)}var _sp=0;"
    . "window._sectionModes=" . $sectionLookupJson . ";"
    . "window.openSection=function(id){var m=window._sectionModes||[];"
    . "var f=m.find(function(x){return x.id===id});"
    . "if(f&&f.mode==='bottom-sheet'){openBottomSheet(id)}else{openFullscreen(id)}};"
    . "window.closeAllFullscreen=function(){document.querySelectorAll('.fullscreen-overlay.open').forEach(function(el){"
    . "el.classList.remove('open');});"
    . "if(!document.querySelector('.bottom-sheet-overlay.open')){document.body.style.overflow='';"
    . "document.body.style.position='';document.body.style.top='';document.body.style.width=''}};"
    . "window.openFullscreen=function(e){closeBottomSheet();var t=D(e);if(t){_sp=window.scrollY;"
    . "document.body.style.overflow='hidden';document.body.style.position='fixed';"
    . "document.body.style.top='-'+_sp+'px';document.body.style.width='100%';t.classList.add('open')}};"
    . "window.closeFullscreen=function(e){var t=D(e);if(t){"
    . "t.classList.remove('open');"
    . "if(!document.querySelector('.bottom-sheet-overlay.open')){document.body.style.overflow='';"
    . "document.body.style.position='';document.body.style.top='';"
    . "document.body.style.width='';window.scrollTo(0,_sp)}}};"
    . "window.openBookingPanel=function(){openSection('fs-booking-panel');return false};"
    . "window.openContactsPanel=function(){openSection('fs-contacts');return false};"
    . "window.openImageViewer=function(s,t){"
    . "var o=document.createElement('div');"
    . "o.style.cssText='position:fixed;inset:0;z-index:9999;"
    . "background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;cursor:pointer';"
    . "var l=document.createElement('div');"
    . "l.style.cssText='max-width:90vw;max-height:90vh;position:relative';"
    . "var i=document.createElement('img');i.src=s;"
    . "i.style.cssText='max-width:100%;max-height:90vh;border-radius:8px;box-shadow:0 8px 32px rgba(0,0,0,.3)';"
    . "var c=document.createElement('div');"
    . "c.textContent='\\u2715 \\u0417\\u0430\\u043a\\u0440\\u044b\\u0442\\u044c';"
    . "c.style.cssText='position:absolute;top:-32px;right:0;color:#fff;font-size:14px;cursor:pointer;padding:4px 8px;border-radius:4px;background:rgba(0,0,0,.3)';"
    . "l.appendChild(i);l.appendChild(c);o.appendChild(l);document.body.appendChild(o);"
    . "o.onclick=function(){document.body.removeChild(o)};return false};"
    . "window.toggleAccordion=function(e){var t=e.nextElementSibling;if(!t)return;"
    . "var a=e.querySelector('.accordion-arrow');"
    . "if(t.classList.contains('open')){t.classList.remove('open');t.style.height='0';if(a)a.style.transform='rotate(0deg)'}"
    . "else{var p=e.closest('.accordion');if(p){"
    . "p.querySelectorAll('.accordion-body.open').forEach(function(o){"
    . "o.classList.remove('open');o.style.height='0';var ar=o.previousElementSibling;"
    . "if(ar){var aa=ar.querySelector('.accordion-arrow');if(aa)aa.style.transform='rotate(0deg)'}})}"
    . "t.classList.add('open');t.style.height=t.scrollHeight+'px';if(a)a.style.transform='rotate(180deg)'}};"
    . "setTimeout(function(){try{if(typeof tippy!=='undefined'){"
    . "tippy('[data-tippy-content]',{theme:'light',animation:'shift-away',duration:[200,150],maxWidth:280,arrow:true})"
    . "}}catch(e){}},100);"
    . "setTimeout(function(){var v=D('bookingVideo');if(v){var s=v.querySelector('source');if(s){"
    . "s.onerror=function(){v.style.display='none';var p=v.parentElement;if(p){"
    . "p.innerHTML='';lucide.createIcons({icons:lucide.icons,nameAttr:'data-lucide'})}}}}},200);"
    . "document.querySelectorAll('.fullscreen-overlay').forEach(function(el){"
    . "var sx=0,curX=0,dr=false;"
    . "el.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;curX=0;dr=false},{passive:true});"
    . "el.addEventListener('touchmove',function(e){var dx=e.touches[0].clientX-sx;"
    . "if(dx>10&&Math.abs(dx)>Math.abs(e.touches[0].clientY-sx)+5){dr=true;curX=dx;"
    . "el.style.transform='translateX('+dx+'px)';el.style.opacity=0.6+(1-Math.min(1,dx/300))*0.4}},{passive:true});"
    . "el.addEventListener('touchend',function(){if(dr&&curX>100){el.classList.remove('open');"
    . "document.body.style.overflow=''}el.style.transform='';el.style.opacity='';dr=false},{passive:true})});"
    . "lucide.createIcons({icons:lucide.icons,nameAttr:'data-lucide'});"
    . "window.openBottomSheet=function(e){var t=D(e);var b=D('bottomSheetBackdrop');"
    . "if(t&&b){b.classList.add('open');t.classList.add('open');document.body.style.overflow='hidden'}};"
    . "window.closeBottomSheet=function(e){if(e){var t=D(e);if(t)t.classList.remove('open')}"
    . "else{document.querySelectorAll('.bottom-sheet-overlay.open').forEach(function(el){el.classList.remove('open')})}"
    . "var b=D('bottomSheetBackdrop');if(b)b.classList.remove('open');"
    . "if(!document.querySelector('.fullscreen-overlay.open')){document.body.style.overflow=''}};"
    . "document.querySelectorAll('.bottom-sheet-overlay').forEach(function(el){"
    . "var sy=0,dy=0,sw=false;"
    . "el.addEventListener('touchstart',function(e){sy=e.touches[0].clientY;dy=0;sw=false;},{passive:true});"
    . "el.addEventListener('touchmove',function(e){"
    . "dy=e.touches[0].clientY-sy;"
    . "if(dy>0&&el.scrollTop<=0){sw=true;el.style.transform='translateY('+dy+'px)';"
    . "el.style.transition='none';var b=D('bottomSheetBackdrop');"
    . "if(b)b.style.opacity=0.6+(1-Math.min(1,dy/300))*0.4}},{passive:true});"
    . "el.addEventListener('touchend',function(){"
    . "if(sw&&dy>80){var id=el.id;closeBottomSheet(id);}"
    . "el.style.transition='';el.style.transform='';"
    . "var b=D('bottomSheetBackdrop');if(b)b.style.opacity='';sw=false},{passive:true})});"
    . $anchorHandler;

$scripts = '<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>&#127934;</text></svg>">'
    . '<script src="js/popper.min.js"></script>'
    . '<script src="js/tippy.min.js"></script>'
    . '<script src="js/lucide.min.js?v=' . time() . '"></script>'
    . '<script>' . $js . '</script>';

// Normalize color to hex
function normalizeColor($c) {
    $map = ["gray"=>"#94A3B8","blue"=>"#3B82F6","sky"=>"#0EA5E9","green"=>"#82B343","lime"=>"#A3E635","red"=>"#EF4444","orange"=>"#F97316","purple"=>"#A855F7"];
    return $map[$c] ?? $c;
}

// Generate per-category color CSS
$catColorCss = "";
foreach ($catColors as $cat => $raw) {
    $c = normalizeColor($raw);
    $light = $c . "20";
    $med = $c . "40";
    $catColorCss .= ".menu-category[data-cat-color=\"{$raw}\"]::before{background:{$c}}"
        . ".section-menu li[data-cat-color=\"{$raw}\"]:hover{border-color:{$c};box-shadow:0 4px 20px {$med},var(--shadow-md)}"
        . ".section-menu li[data-cat-color=\"{$raw}\"]:hover .menu-arrow{color:{$c};transform:translateX(6px)}"
        . ".section-menu li[data-cat-color=\"{$raw}\"]::after{background:{$c}}"
        . ".section-menu li[data-cat-color=\"{$raw}\"]:hover{background:linear-gradient(135deg,{$light},transparent)}"
        . ".section-menu li[data-cat-color=\"{$raw}\"] .menu-icon-wrap:not(:empty){background:{$light};color:{$c}}"
        . ".section-menu li[data-cat-color=\"{$raw}\"]:hover .menu-icon-wrap:not(:empty){background:{$c}60;color:#fff;transform:scale(1.12);box-shadow:0 0 16px {$med}}";
}

// Assemble
$backdrop = '<div class="bottom-sheet-backdrop" id="bottomSheetBackdrop" onclick="closeBottomSheet()"></div>';
$output = str_replace("MCLASS:SECTION_MENU", '<ul class="section-menu">' . "\n" . $menuHtml . "\n" . '</ul>', $headTemplate);
$output = str_replace("MSECTIONS:SECTION_BLOCKS", $backdrop . $blocksHtml, $output);
$output = str_replace("MSCRIPTS:SCRIPTS_PLACEHOLDER", $scripts, $output);
$output = str_replace("MHEADER:HEADER_PLACEHOLDER", $headerHtml, $output);
$output = str_replace("MFOOTER:FOOTER_PLACEHOLDER", $footerHtml, $output);
$output = str_replace("MCATCOLORS:CAT_COLORS_CSS", $catColorCss, $output);

file_put_contents($outputFile, $output);
$size = strlen($output);
echo json_encode(["ok" => true, "message" => "Saved", "size" => $size], JSON_UNESCAPED_UNICODE);
