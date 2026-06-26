const { __ } = wp.i18n;
const {
    useBlockProps,
    InspectorControls,
    InnerBlocks,
    RichText,
} = wp.blockEditor;
const {
    PanelBody,
    RangeControl,
    ToggleControl,
    TextControl,
} = wp.components;

const ALLOWED_BLOCKS = ['core/cover', 'core/image', 'core/heading', 'core/paragraph', 'core/buttons', 'core/group', 'bm/card'];

export default function Edit({ attributes, setAttributes }) {
    const {
        slidesDesktop,
        slidesTablet,
        slidesMobile,
        gap,
        autoplay,
        autoplaySpeed,
        arrows,
        dots,
        loop,
        height,
    } = attributes;

    const blockProps = useBlockProps();

    const sliderStyle = {
        display: 'grid',
        gridTemplateColumns: `repeat(${Math.min(slidesDesktop, 3)}, 1fr)`,
        gap: `${gap}px`,
        ...(height ? { minHeight: height } : {}),
    };

    return (
        <>
            <InspectorControls>
                <PanelBody title="Количество слайдов" initialOpen={true}>
                    <RangeControl
                        label="На десктопе"
                        value={slidesDesktop}
                        onChange={(val) => setAttributes({ slidesDesktop: val })}
                        min={1}
                        max={6}
                    />
                    <RangeControl
                        label="На планшете"
                        value={slidesTablet}
                        onChange={(val) => setAttributes({ slidesTablet: val })}
                        min={1}
                        max={4}
                    />
                    <RangeControl
                        label="На мобильном"
                        value={slidesMobile}
                        onChange={(val) => setAttributes({ slidesMobile: val })}
                        min={1}
                        max={3}
                    />
                    <RangeControl
                        label="Отступ между слайдами (px)"
                        value={gap}
                        onChange={(val) => setAttributes({ gap: val })}
                        min={0}
                        max={60}
                    />
                </PanelBody>

                <PanelBody title="Настройки воспроизведения" initialOpen={false}>
                    <ToggleControl
                        label="Автовоспроизведение"
                        checked={autoplay}
                        onChange={(val) => setAttributes({ autoplay: val })}
                    />
                    {autoplay && (
                        <RangeControl
                            label="Скорость автовоспр. (мс)"
                            value={autoplaySpeed}
                            onChange={(val) => setAttributes({ autoplaySpeed: val })}
                            min={1000}
                            max={10000}
                            step={500}
                        />
                    )}
                    <ToggleControl
                        label="Зациклить"
                        checked={loop}
                        onChange={(val) => setAttributes({ loop: val })}
                    />
                </PanelBody>

                <PanelBody title="Навигация" initialOpen={false}>
                    <ToggleControl
                        label="Стрелки"
                        checked={arrows}
                        onChange={(val) => setAttributes({ arrows: val })}
                    />
                    <ToggleControl
                        label="Точки"
                        checked={dots}
                        onChange={(val) => setAttributes({ dots: val })}
                    />
                </PanelBody>

                <PanelBody title="Размер" initialOpen={false}>
                    <TextControl
                        label="Высота (опц., напр. 400px)"
                        value={height}
                        onChange={(val) => setAttributes({ height: val })}
                        placeholder="Напр. 400px"
                    />
                </PanelBody>
            </InspectorControls>

            <div {...blockProps}>
                <div style={{ padding: 12, background: '#f9f9f9', borderRadius: 4 }}>
                    <p style={{ margin: '0 0 8px', fontSize: 12, color: '#888' }}>
                        Слайдер: {slidesDesktop} на десктопе / {slidesTablet} на планшете / {slidesMobile} на мобильном
                    </p>
                    <div style={sliderStyle}>
                        <InnerBlocks
                            allowedBlocks={ALLOWED_BLOCKS}
                            template={[
                                ['bm/card', { imageMode: 'top' }],
                                ['bm/card', { imageMode: 'top' }],
                                ['bm/card', { imageMode: 'top' }],
                            ]}
                            templateLock={false}
                            orientation="horizontal"
                        />
                    </div>
                </div>
            </div>
        </>
    );
}
