wp.domReady(function () {
(function () {
    var el = wp.element.createElement;
    var Fragment = wp.element.Fragment;
    var _a = wp.blockEditor,
        useBlockProps = _a.useBlockProps,
        InspectorControls = _a.InspectorControls,
        MediaUpload = _a.MediaUpload,
        MediaUploadCheck = _a.MediaUploadCheck,
        InnerBlocks = _a.InnerBlocks;
    var _b = wp.components,
        PanelBody = _b.PanelBody,
        SelectControl = _b.SelectControl,
        Button = _b.Button,
        RangeControl = _b.RangeControl,
        ColorPalette = _b.ColorPalette,
        ToggleControl = _b.ToggleControl;
    var useState = wp.element.useState;

    function BMBlocksCardEdit(props) {
        var attributes = props.attributes,
            setAttributes = props.setAttributes;
        var imageMode = attributes.imageMode,
            imageUrl = attributes.imageUrl,
            imageId = attributes.imageId,
            imageAlt = attributes.imageAlt,
            borderWidth = attributes.borderWidth,
            borderColor = attributes.borderColor,
            borderRadius = attributes.borderRadius,
            shadow = attributes.shadow,
            overlayOpacity = attributes.overlayOpacity;
        var blockProps = useBlockProps();

        var imageModes = [
            { label: 'Изображение сверху', value: 'top' },
            { label: 'Фон: градиент снизу', value: 'bg-bottom' },
            { label: 'Фон: градиент слева', value: 'bg-left' },
        ];

        function onSelectImage(media) {
            setAttributes({
                imageUrl: media.url,
                imageId: media.id,
                imageAlt: media.alt || '',
            });
        }

        function removeImage() {
            setAttributes({ imageUrl: '', imageId: 0, imageAlt: '' });
        }

        var cardStyle = {};
        if (borderWidth > 0) {
            cardStyle.border = borderWidth + 'px solid ' + (borderColor || '#ddd');
        }
        if (borderRadius) {
            cardStyle.borderRadius = borderRadius + 'px';
        }
        if (shadow) {
            cardStyle.boxShadow = '0 4px 20px rgba(0,0,0,0.12)';
        }

        var hasImage = imageUrl && imageUrl.length > 0;
        var isBgMode = hasImage && (imageMode === 'bg-bottom' || imageMode === 'bg-left');
        var overlayGradient = imageMode === 'bg-bottom'
            ? 'linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%)'
            : 'linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)';

        var contentStyle = {
            padding: 24,
            position: isBgMode ? 'relative' : 'static',
            zIndex: isBgMode ? 2 : 'auto',
            color: isBgMode ? '#fff' : 'inherit',
            display: 'flex',
            flexDirection: 'column',
        };
        if (imageMode === 'bg-bottom' && hasImage) {
            contentStyle.minHeight = 300;
            contentStyle.justifyContent = 'flex-end';
            contentStyle.paddingTop = 100;
        }
        if (imageMode === 'bg-left' && hasImage) {
            contentStyle.maxWidth = '70%';
        }

        var imagePanel = el(PanelBody, { title: 'Изображение', initialOpen: true },
            el(SelectControl, {
                label: 'Режим изображения',
                value: imageMode,
                options: imageModes,
                onChange: function (val) { setAttributes({ imageMode: val }); },
            }),
            el(MediaUploadCheck, null,
                el(MediaUpload, {
                    onSelect: onSelectImage,
                    allowedTypes: ['image'],
                    value: imageId,
                    render: function (obj) {
                        var open = obj.open;
                        if (hasImage) {
                            return el('div', { style: { marginTop: 8 } },
                                el('img', { src: imageUrl, alt: imageAlt, style: { maxWidth: '100%', maxHeight: 150, borderRadius: 4 } }),
                                el('div', { style: { marginTop: 8, display: 'flex', gap: 8 } },
                                    el(Button, { onClick: open, variant: 'secondary', size: 'small' }, 'Заменить'),
                                    el(Button, { onClick: removeImage, variant: 'secondary', size: 'small', isDestructive: true }, 'Удалить'),
                                ),
                            );
                        }
                        return el(Button, { onClick: open, variant: 'primary' }, 'Выбрать изображение');
                    },
                }),
            ),
        );

        var gradientPanel = el(PanelBody, { title: 'Градиент и наложение', initialOpen: false },
            imageMode !== 'top' && hasImage ? el(RangeControl, {
                label: 'Непрозрачность градиента',
                value: overlayOpacity,
                onChange: function (val) { setAttributes({ overlayOpacity: val }); },
                min: 10, max: 100,
            }) : null,
            imageMode === 'bg-left' && hasImage
                ? el('div', { style: { background: '#f0f0f0', padding: 12, borderRadius: 4, marginTop: 8 } },
                    el('p', { style: { margin: 0, fontSize: 12, color: '#666' } }, 'Контент занимает 70% слева, справа 30% пусто'),
                ) : null,
            imageMode === 'bg-bottom' && hasImage
                ? el('div', { style: { background: '#f0f0f0', padding: 12, borderRadius: 4, marginTop: 8 } },
                    el('p', { style: { margin: 0, fontSize: 12, color: '#666' } }, 'Контент привязан к низу карточки с отступом'),
                ) : null,
        );

        var stylePanel = el(PanelBody, { title: 'Оформление', initialOpen: false },
            el(RangeControl, {
                label: 'Ширина рамки', value: borderWidth,
                onChange: function (val) { setAttributes({ borderWidth: val }); },
                min: 0, max: 10,
            }),
            borderWidth > 0 ? el(ColorPalette, {
                label: 'Цвет рамки', value: borderColor,
                onChange: function (val) { setAttributes({ borderColor: val }); },
            }) : null,
            el(RangeControl, {
                label: 'Скругление', value: borderRadius,
                onChange: function (val) { setAttributes({ borderRadius: val }); },
                min: 0, max: 40,
            }),
            el(ToggleControl, {
                label: 'Тень', checked: shadow,
                onChange: function (val) { setAttributes({ shadow: val }); },
            }),
        );

        var imageTopStyle = {
            width: '100%', height: 200, objectFit: 'cover', display: 'block',
            borderRadius: borderRadius + 'px ' + borderRadius + 'px 0 0',
        };

        // Image on top
        var topImage = null;
        if (imageMode === 'top' && hasImage) {
            topImage = el('div', { style: { width: '100%', overflow: 'hidden' } },
                el('img', { src: imageUrl, alt: imageAlt, style: imageTopStyle }),
            );
        }

        // Background overlay
        var overlay = null;
        if (isBgMode) {
            overlay = el('div', {
                style: {
                    position: 'absolute', inset: 0, zIndex: 1,
                    background: overlayGradient, opacity: overlayOpacity / 100,
                },
            });
        }

        var innerStyle = { ...cardStyle, overflow: 'hidden', position: 'relative', minHeight: 'auto' };
        if (isBgMode) {
            innerStyle.backgroundColor = 'transparent';
            innerStyle.minHeight = 300;
            innerStyle.backgroundImage = 'url(' + imageUrl + ')';
            innerStyle.backgroundSize = 'cover';
            innerStyle.backgroundPosition = 'center';
        }

        var innerBlocks = el(InnerBlocks, {
            template: [
                ['core/heading', { level: 3, placeholder: 'Заголовок карточки' }],
                ['core/paragraph', { placeholder: 'Описание карточки...' }],
            ],
            templateLock: false,
        });

        return el(Fragment, null,
            el(InspectorControls, null, imagePanel, gradientPanel, stylePanel),
            el('div', blockProps,
                el('div', { style: innerStyle },
                    overlay,
                    topImage,
                    el('div', {
                        className: 'bm-card__contents',
                        style: contentStyle,
                    }, innerBlocks),
                ),
            ),
        );
    }

    wp.blocks.registerBlockType('bm/card', {
        apiVersion: 3,
        title: 'BM Card',
        icon: 'cover-image',
        category: 'design',
        description: 'Card with flexible image modes, border and shadow',
        keywords: ['card', 'box', 'image'],
        attributes: {
            imageMode: { type: 'string', default: 'top' },
            imageUrl: { type: 'string', default: '' },
            imageId: { type: 'number', default: 0 },
            imageAlt: { type: 'string', default: '' },
            borderWidth: { type: 'number', default: 0 },
            borderColor: { type: 'string', default: '' },
            borderRadius: { type: 'number', default: 8 },
            shadow: { type: 'boolean', default: false },
            overlayOpacity: { type: 'number', default: 50 },
        },
        supports: {
            align: true,
            color: { text: true, background: true },
            spacing: { padding: true, margin: true },
            anchor: true,
            __experimentalBorder: { color: true, radius: true, width: true, style: true },
        },
        edit: BMBlocksCardEdit,
        save: function () { return null; },
    });
})();
}); // wp.domReady
