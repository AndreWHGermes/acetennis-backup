const { __ } = wp.i18n;
const {
    useBlockProps,
    InspectorControls,
    MediaUpload,
    MediaUploadCheck,
    InnerBlocks,
} = wp.blockEditor;
const {
    PanelBody,
    SelectControl,
    Button,
    RangeControl,
    ColorPalette,
    ToggleControl,
    FocalPointPicker,
    __experimentalUnitControl: UnitControl,
} = wp.components;
const { useState } = wp.element;

export default function Edit({ attributes, setAttributes }) {
    const { imageMode, imageUrl, imageId, imageAlt, borderWidth, borderColor, borderRadius, shadow, overlayOpacity } = attributes;
    const blockProps = useBlockProps();

    const imageModes = [
        { label: 'Изображение сверху', value: 'top' },
        { label: 'Фон: градиент снизу', value: 'bg-bottom' },
        { label: 'Фон: градиент слева', value: 'bg-left' },
    ];

    const onSelectImage = (media) => {
        setAttributes({
            imageUrl: media.url,
            imageId: media.id,
            imageAlt: media.alt || '',
        });
    };

    const removeImage = () => {
        setAttributes({ imageUrl: '', imageId: 0, imageAlt: '' });
    };

    const cardStyle = {};
    if (borderWidth > 0) {
        cardStyle.border = `${borderWidth}px solid ${borderColor || '#ddd'}`;
    }
    if (borderRadius) {
        cardStyle.borderRadius = borderRadius + 'px';
    }
    if (shadow) {
        cardStyle.boxShadow = '0 4px 20px rgba(0,0,0,0.12)';
    }

    const overlayGradient = imageMode === 'bg-bottom'
        ? 'linear-gradient(0deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 100%)'
        : 'linear-gradient(90deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)';

    return (
        <>
            <InspectorControls>
                <PanelBody title="Изображение" initialOpen={true}>
                    <SelectControl
                        label="Режим изображения"
                        value={imageMode}
                        options={imageModes}
                        onChange={(val) => setAttributes({ imageMode: val })}
                    />
                    <MediaUploadCheck>
                        <MediaUpload
                            onSelect={onSelectImage}
                            allowedTypes={['image']}
                            value={imageId}
                            render={({ open }) => (
                                <div style={{ marginTop: 8 }}>
                                    {imageUrl ? (
                                        <div style={{ position: 'relative', display: 'inline-block' }}>
                                            <img
                                                src={imageUrl}
                                                alt={imageAlt}
                                                style={{ maxWidth: '100%', maxHeight: 150, borderRadius: 4 }}
                                            />
                                            <div style={{ marginTop: 8, display: 'flex', gap: 8 }}>
                                                <Button onClick={open} variant="secondary" size="small">
                                                    Заменить
                                                </Button>
                                                <Button onClick={removeImage} variant="secondary" size="small" isDestructive>
                                                    Удалить
                                                </Button>
                                            </div>
                                        </div>
                                    ) : (
                                        <Button onClick={open} variant="primary">
                                            Выбрать изображение
                                        </Button>
                                    )}
                                </div>
                            )}
                        />
                    </MediaUploadCheck>
                </PanelBody>

                <PanelBody title="Градиент и наложение" initialOpen={false}>
                    {imageMode !== 'top' && (
                        <RangeControl
                            label="Непрозрачность градиента"
                            value={overlayOpacity}
                            onChange={(val) => setAttributes({ overlayOpacity: val })}
                            min={10}
                            max={100}
                        />
                    )}
                    {imageMode === 'bg-left' && (
                        <div style={{ background: '#f0f0f0', padding: 12, borderRadius: 4, marginTop: 8 }}>
                            <p style={{ margin: 0, fontSize: 12, color: '#666' }}>
                                Контент занимает 70% слева, справа 30% пусто
                            </p>
                        </div>
                    )}
                    {imageMode === 'bg-bottom' && (
                        <div style={{ background: '#f0f0f0', padding: 12, borderRadius: 4, marginTop: 8 }}>
                            <p style={{ margin: 0, fontSize: 12, color: '#666' }}>
                                Контент привязан к низу карточки с отступом
                            </p>
                        </div>
                    )}
                </PanelBody>

                <PanelBody title="Оформление" initialOpen={false}>
                    <RangeControl
                        label="Ширина рамки"
                        value={borderWidth}
                        onChange={(val) => setAttributes({ borderWidth: val })}
                        min={0}
                        max={10}
                    />
                    {borderWidth > 0 && (
                        <ColorPalette
                            label="Цвет рамки"
                            value={borderColor}
                            onChange={(val) => setAttributes({ borderColor: val })}
                        />
                    )}
                    <RangeControl
                        label="Скругление"
                        value={borderRadius}
                        onChange={(val) => setAttributes({ borderRadius: val })}
                        min={0}
                        max={40}
                    />
                    <ToggleControl
                        label="Тень"
                        checked={shadow}
                        onChange={(val) => setAttributes({ shadow: val })}
                    />
                </PanelBody>
            </InspectorControls>

            <div {...blockProps}>
                <div style={{
                    ...cardStyle,
                    overflow: 'hidden',
                    position: 'relative',
                    backgroundColor: imageMode !== 'top' && imageUrl ? 'transparent' : '#fff',
                    minHeight: imageMode !== 'top' && imageUrl ? 250 : 'auto',
                    backgroundImage: imageMode !== 'top' && imageUrl ? `url(${imageUrl})` : 'none',
                    backgroundSize: 'cover',
                    backgroundPosition: 'center',
                }}>
                    {/* Gradient overlay */}
                    {imageMode !== 'top' && imageUrl && (
                        <div style={{
                            position: 'absolute',
                            inset: 0,
                            background: overlayGradient,
                            opacity: overlayOpacity / 100,
                            zIndex: 1,
                        }} />
                    )}

                    {/* Image on top */}
                    {imageMode === 'top' && imageUrl && (
                        <div style={{ width: '100%' }}>
                            <img
                                src={imageUrl}
                                alt={imageAlt}
                                style={{
                                    width: '100%',
                                    height: 200,
                                    objectFit: 'cover',
                                    display: 'block',
                                    borderRadius: `${borderRadius}px ${borderRadius}px 0 0`,
                                }}
                            />
                        </div>
                    )}

                    {/* Content */}
                    <div style={{
                        padding: 24,
                        position: imageMode !== 'top' ? 'relative' : 'static',
                        zIndex: imageMode !== 'top' ? 2 : 'auto',
                        color: imageMode !== 'top' && imageUrl ? '#fff' : 'inherit',
                        display: 'flex',
                        flexDirection: 'column',
                        ...(imageMode === 'bg-bottom' && imageUrl ? {
                            minHeight: 300,
                            justifyContent: 'flex-end',
                            paddingTop: 100,
                        } : {}),
                        ...(imageMode === 'bg-left' && imageUrl ? {
                            maxWidth: '70%',
                        } : {}),
                    }}>
                        <InnerBlocks
                            template={[
                                ['core/heading', { level: 3, placeholder: 'Заголовок карточки' }],
                                ['core/paragraph', { placeholder: 'Описание карточки...' }],
                            ]}
                            templateLock={false}
                        />
                    </div>
                </div>
            </div>
        </>
    );
}
