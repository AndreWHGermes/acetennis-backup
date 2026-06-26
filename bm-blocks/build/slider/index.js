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
        RangeControl = _b.RangeControl,
        ToggleControl = _b.ToggleControl,
        TextControl = _b.TextControl;

    var ALLOWED_BLOCKS = ['core/cover', 'core/image', 'core/heading', 'core/paragraph', 'core/buttons', 'core/group', 'bm/card'];

    function BMBlocksSliderEdit(props) {
        var attributes = props.attributes,
            setAttributes = props.setAttributes;
        var slidesDesktop = attributes.slidesDesktop,
            slidesTablet = attributes.slidesTablet,
            slidesMobile = attributes.slidesMobile,
            gap = attributes.gap,
            autoplay = attributes.autoplay,
            autoplaySpeed = attributes.autoplaySpeed,
            arrows = attributes.arrows,
            dots = attributes.dots,
            loop = attributes.loop,
            height = attributes.height;
        var blockProps = useBlockProps();

        var sliderStyle = {
            display: 'grid',
            gridTemplateColumns: 'repeat(' + Math.min(slidesDesktop, 3) + ', 1fr)',
            gap: gap + 'px',
        };
        if (height) {
            sliderStyle.minHeight = height;
        }

        return el(Fragment, null,
            el(InspectorControls, null,
                el(PanelBody, { title: 'Количество слайдов', initialOpen: true },
                    el(RangeControl, { label: 'На десктопе', value: slidesDesktop, onChange: function (v) { setAttributes({ slidesDesktop: v }); }, min: 1, max: 6 }),
                    el(RangeControl, { label: 'На планшете', value: slidesTablet, onChange: function (v) { setAttributes({ slidesTablet: v }); }, min: 1, max: 4 }),
                    el(RangeControl, { label: 'На мобильном', value: slidesMobile, onChange: function (v) { setAttributes({ slidesMobile: v }); }, min: 1, max: 3 }),
                    el(RangeControl, { label: 'Отступ между слайдами (px)', value: gap, onChange: function (v) { setAttributes({ gap: v }); }, min: 0, max: 60 }),
                ),
                el(PanelBody, { title: 'Настройки воспроизведения', initialOpen: false },
                    el(ToggleControl, { label: 'Автовоспроизведение', checked: autoplay, onChange: function (v) { setAttributes({ autoplay: v }); } }),
                    autoplay ? el(RangeControl, { label: 'Скорость автовоспр. (мс)', value: autoplaySpeed, onChange: function (v) { setAttributes({ autoplaySpeed: v }); }, min: 1000, max: 10000, step: 500 }) : null,
                    el(ToggleControl, { label: 'Зациклить', checked: loop, onChange: function (v) { setAttributes({ loop: v }); } }),
                ),
                el(PanelBody, { title: 'Навигация', initialOpen: false },
                    el(ToggleControl, { label: 'Стрелки', checked: arrows, onChange: function (v) { setAttributes({ arrows: v }); } }),
                    el(ToggleControl, { label: 'Точки', checked: dots, onChange: function (v) { setAttributes({ dots: v }); } }),
                ),
                el(PanelBody, { title: 'Размер', initialOpen: false },
                    el(TextControl, { label: 'Высота (опц., напр. 400px)', value: height, onChange: function (v) { setAttributes({ height: v }); }, placeholder: 'Напр. 400px' }),
                ),
            ),
            el('div', blockProps,
                el('div', { style: { padding: 12, background: '#f9f9f9', borderRadius: 4 } },
                    el('p', { style: { margin: '0 0 8px', fontSize: 12, color: '#888' } },
                        'Слайдер: ' + slidesDesktop + ' на десктопе / ' + slidesTablet + ' на планшете / ' + slidesMobile + ' на мобильном',
                    ),
                    el('div', { style: sliderStyle },
                        el(InnerBlocks, {
                            allowedBlocks: ALLOWED_BLOCKS,
                            template: [
                                ['bm/card', { imageMode: 'top' }],
                                ['bm/card', { imageMode: 'top' }],
                                ['bm/card', { imageMode: 'top' }],
                            ],
                            templateLock: false,
                            orientation: 'horizontal',
                        }),
                    ),
                ),
            ),
        );
    }

    wp.blocks.registerBlockType('bm/slider', {
        apiVersion: 3,
        title: 'BM Slider',
        icon: 'slides',
        category: 'design',
        description: 'Responsive slider with customizable slides per view',
        keywords: ['slider', 'carousel', 'slideshow'],
        attributes: {
            slidesDesktop: { type: 'number', default: 3 },
            slidesTablet: { type: 'number', default: 2 },
            slidesMobile: { type: 'number', default: 1 },
            gap: { type: 'number', default: 16 },
            autoplay: { type: 'boolean', default: false },
            autoplaySpeed: { type: 'number', default: 3000 },
            arrows: { type: 'boolean', default: true },
            dots: { type: 'boolean', default: true },
            loop: { type: 'boolean', default: true },
            height: { type: 'string', default: '' },
        },
        supports: {
            align: ['wide', 'full'],
            spacing: { padding: true, margin: true },
            anchor: true,
        },
        edit: BMBlocksSliderEdit,
        save: function () { return null; },
    });
})();
}); // wp.domReady
