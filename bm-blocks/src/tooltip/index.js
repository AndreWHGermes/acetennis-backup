wp.domReady(function () {
(function () {
    var el = wp.element.createElement;
    var Fragment = wp.element.Fragment;
    var _a = wp.blockEditor,
        useBlockProps = _a.useBlockProps,
        InspectorControls = _a.InspectorControls,
        InnerBlocks = _a.InnerBlocks;
    var _b = wp.components,
        PanelBody = _b.PanelBody,
        ToggleControl = _b.ToggleControl,
        TextControl = _b.TextControl;

    function BMBlocksTooltipEdit(props) {
        var attributes = props.attributes,
            setAttributes = props.setAttributes;
        var summary = attributes.summary,
            open = attributes.open,
            tooltipMode = attributes.tooltipMode;
        var blockProps = useBlockProps();

        var innerBlocks = el(InnerBlocks, {
            template: [['core/paragraph', { placeholder: 'Содержимое...' }]],
            templateLock: false,
        });

        var content;
        if (tooltipMode) {
            content = el('div', {
                style: {
                    display: 'inline-block', position: 'relative', cursor: 'pointer',
                    padding: '4px 0',
                },
            },
                el('span', {
                    style: { borderBottom: '1px dashed #999', paddingBottom: 1 },
                }, summary),
                el('div', {
                    style: {
                        position: 'absolute',
                        bottom: 'calc(100% + 8px)',
                        left: '50%',
                        transform: 'translateX(-50%)',
                        background: '#333',
                        color: '#fff',
                        padding: 12,
                        borderRadius: 8,
                        fontSize: 14,
                        maxWidth: 280,
                        minWidth: 200,
                        zIndex: 100,
                        boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
                    },
                },
                    innerBlocks,
                    el('div', {
                        style: {
                            position: 'absolute', top: '100%', left: '50%',
                            transform: 'translateX(-50%)',
                            border: '8px solid transparent', borderTopColor: '#333',
                        },
                    }),
                ),
            );
        } else {
            content = el('div', {
                style: {
                    border: '1px solid #e0e0e0', borderRadius: 8, overflow: 'hidden',
                },
            },
                el('div', {
                    style: {
                        padding: '12px 16px', background: '#f7f7f7', fontWeight: 600,
                        fontSize: 16, cursor: 'pointer', userSelect: 'none',
                        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    },
                },
                    el('span', null, summary),
                    el('span', { style: { fontSize: 18, color: '#999' } },
                        open ? '\u2212' : '+',
                    ),
                ),
                el('div', {
                    style: { padding: 16, display: open ? 'block' : 'none' },
                }, innerBlocks),
            );
        }

        return el(Fragment, null,
            el(InspectorControls, null,
                el(PanelBody, { title: 'Настройки', initialOpen: true },
                    el(TextControl, {
                        label: 'Заголовок', value: summary,
                        onChange: function (v) { setAttributes({ summary: v }); },
                        placeholder: 'Напр. Подробнее...',
                    }),
                    el(ToggleControl, {
                        label: 'Открыт по умолчанию', checked: open,
                        onChange: function (v) { setAttributes({ open: v }); },
                    }),
                    el(ToggleControl, {
                        label: 'Режим Tooltip',
                        help: 'Всплывающая подсказка при клике',
                        checked: tooltipMode,
                        onChange: function (v) { setAttributes({ tooltipMode: v }); },
                    }),
                ),
            ),
            el('div', blockProps, content),
        );
    }

    wp.blocks.registerBlockType('bm/tooltip', {
        apiVersion: 3,
        title: 'BM Tooltip / Details',
        icon: 'info',
        category: 'design',
        description: 'Collapsible details block with tooltip mode',
        keywords: ['tooltip', 'details', 'accordion', 'faq'],
        attributes: {
            summary: { type: 'string', default: 'Подробнее' },
            open: { type: 'boolean', default: false },
            tooltipMode: { type: 'boolean', default: false },
        },
        supports: {
            align: true,
            color: { text: true, background: true },
            spacing: { padding: true, margin: true },
            anchor: true,
        },
        edit: BMBlocksTooltipEdit,
        save: function () { return null; },
    });
})();
}); // wp.domReady
