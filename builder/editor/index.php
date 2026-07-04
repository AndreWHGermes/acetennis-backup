<?php
require_once __DIR__ . '/../config.php';
require_once __DIR__ . '/../lib/helpers.php';
require_once __DIR__ . '/../lib/render.php';

if (!is_logged_in()) {
    header('Location: /admin');
    exit;
}

$slug = isset($_GET['page']) ? $_GET['page'] : 'index';
$page = load_page($slug);
if (!$page) {
    $page = [
        'id' => $slug,
        'title' => ucfirst($slug),
        'slug' => $slug,
        'seo' => ['title' => '', 'description' => ''],
        'blocks' => []
    ];
    save_page($slug, $page);
}

$blocks_defs = json_decode(BLOCKS, true);
$page_json = json_encode($page, JSON_UNESCAPED_UNICODE);
$blocks_json = json_encode($blocks_defs, JSON_UNESCAPED_UNICODE);

?><!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Editor — <?= htmlspecialchars($page['title']) ?></title>
    <link rel="stylesheet" href="/css/editor.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body class="editor-page">
    <div id="app">
        <!-- Top Bar -->
        <header class="editor-topbar">
            <div class="topbar-left">
                <a href="/admin" class="topbar-back">← Admin</a>
                <span class="topbar-title" id="pageTitle" contenteditable="true"><?= htmlspecialchars($page['title']) ?></span>
            </div>
            <div class="topbar-center">
                <button class="tb-btn" onclick="toggleResponsive('desktop')" data-device="desktop" title="Desktop">🖥</button>
                <button class="tb-btn" onclick="toggleResponsive('tablet')" data-device="tablet" title="Tablet">📱</button>
                <button class="tb-btn" onclick="toggleResponsive('mobile')" data-device="mobile" title="Mobile">📲</button>
            </div>
            <div class="topbar-right">
                <button class="tb-btn" onclick="undo()" title="Undo (Ctrl+Z)">↩</button>
                <button class="tb-btn" onclick="redo()" title="Redo (Ctrl+Shift+Z)">↪</button>
                <button class="btn-save" onclick="savePage()">💾 Save</button>
                <a href="/?page=<?= $slug ?>" target="_blank" class="tb-btn" title="Preview">👁</a>
            </div>
        </header>

        <div class="editor-body" id="editorBody">
            <!-- Left Panel: Widgets -->
            <aside class="panel-widgets" id="panelWidgets">
                <div class="panel-header">
                    <h2>Blocks</h2>
                    <input type="text" id="widgetSearch" placeholder="Search blocks..." oninput="filterWidgets(this.value)">
                </div>
                <div class="widget-list" id="widgetList">
                    <?php foreach ($blocks_defs as $type => $def): ?>
                        <div class="widget-item" data-type="<?= $type ?>" draggable="true" title="<?= htmlspecialchars($def['label']) ?>">
                            <span class="widget-icon"><?= $def['icon'] ?></span>
                            <span class="widget-label"><?= $def['label'] ?></span>
                        </div>
                    <?php endforeach; ?>
                </div>
            </aside>

            <!-- Center: Canvas -->
            <main class="editor-canvas" id="editorCanvas">
                <div class="canvas-frame" id="canvasFrame">
                    <div class="canvas-page" id="canvasPage"></div>
                </div>
                <div class="drop-indicator" id="dropIndicator"></div>
            </main>

            <!-- Right Panel: Properties + Navigator -->
            <aside class="panel-props" id="panelProps">
                <div class="panel-tabs">
                    <button class="tab active" data-tab="navigator">Navigator</button>
                    <button class="tab" data-tab="properties">Properties</button>
                    <button class="tab" data-tab="seo">SEO</button>
                </div>
                
                <!-- Navigator -->
                <div class="tab-content active" id="tabNavigator">
                    <div class="navigator-tree" id="navigatorTree"></div>
                </div>
                
                <!-- Properties -->
                <div class="tab-content" id="tabProperties">
                    <div class="props-empty">Select a block to edit</div>
                    <div class="props-form" id="propsForm"></div>
                </div>

                <!-- SEO -->
                <div class="tab-content" id="tabSEO">
                    <label>SEO Title</label>
                    <input type="text" id="seoTitle" value="<?= htmlspecialchars($page['seo']['title'] ?? '') ?>">
                    <label>Meta Description</label>
                    <textarea id="seoDesc" rows="3"><?= htmlspecialchars($page['seo']['description'] ?? '') ?></textarea>
                </div>
            </aside>
        </div>
    </div>

    <!-- Context Menu -->
    <div class="context-menu" id="contextMenu">
        <div class="ctx-item" onclick="duplicateBlock()">📋 Duplicate</div>
        <div class="ctx-item" onclick="moveBlockUp()">↑ Move Up</div>
        <div class="ctx-item" onclick="moveBlockDown()">↓ Move Down</div>
        <div class="ctx-item ctx-danger" onclick="deleteBlock()">🗑 Delete</div>
    </div>

    <script src="/js/sortable.min.js"></script>
    <script>
        const PAGE_DATA = <?= $page_json ?>;
        const BLOCKS_DEFS = <?= $blocks_json ?>;
        const API_SAVE = '/api/pages?action=save&slug=<?= $slug ?>';
        const CURRENT_SLUG = '<?= $slug ?>';
    </script>
    <!-- Editor modules -->
    <script src="/js/editor/utils.js"></script>
    <!-- Block renderers -->
    <script src="/js/editor/blocks/heading.js"></script>
    <script src="/js/editor/blocks/text.js"></script>
    <script src="/js/editor/blocks/image.js"></script>
    <script src="/js/editor/blocks/button.js"></script>
    <script src="/js/editor/blocks/divider.js"></script>
    <script src="/js/editor/blocks/spacer.js"></script>
    <script src="/js/editor/blocks/section.js"></script>
    <script src="/js/editor/blocks/cards.js"></script>
    <script src="/js/editor/blocks/grid.js"></script>
    <script src="/js/editor/blocks/accordion.js"></script>
    <script src="/js/editor/blocks/card.js"></script>
    <script src="/js/editor/blocks/columns.js"></script>
    <!-- Editor core -->
    <script src="/js/editor/render.js"></script>
    <script src="/js/editor/init.js"></script>
    <script src="/js/editor/sortable.js"></script>
    <script src="/js/editor/selection.js"></script>
    <script src="/js/editor/properties.js"></script>
    <script src="/js/editor/history.js"></script>
    <script src="/js/editor/navigator.js"></script>
</body>
</html>
