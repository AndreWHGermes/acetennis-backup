const { __ } = wp.i18n;
const {
    useBlockProps,
    InspectorControls,
    InnerBlocks,
    RichText,
} = wp.blockEditor;
const {
    PanelBody,
    ToggleControl,
    TextControl,
} = wp.components;

export default function Edit({ attributes, setAttributes }) {
    const { summary, open, tooltipMode } = attributes;
    const blockProps = useBlockProps();

    return (
        <>
            <InspectorControls>
                <PanelBody title="Настройки" initialOpen={true}>
                    <TextControl
                        label="Заголовок"
                        value={summary}
                        onChange={(val) => setAttributes({ summary: val })}
                        placeholder="Напр. Подробнее..."
                    />
                    <ToggleControl
                        label="Открыт по умолчанию"
                        checked={open}
                        onChange={(val) => setAttributes({ open: val })}
                    />
                    <ToggleControl
                        label="Режим Tooltip"
                        help="Всплывающая подсказка при клике"
                        checked={tooltipMode}
                        onChange={(val) => setAttributes({ tooltipMode: val })}
                    />
                </PanelBody>
            </InspectorControls>

            <div {...blockProps}>
                {tooltipMode ? (
                    <div style={{ display: 'inline-block', position: 'relative', cursor: 'pointer' }}>
                        <span style={{
                            borderBottom: '1px dashed #999',
                            paddingBottom: 1,
                        }}>
                            {summary}
                        </span>
                        <div style={{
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
                        }}>
                            <InnerBlocks
                                template={[['core/paragraph', { placeholder: 'Текст подсказки...' }]]}
                                templateLock={false}
                            />
                            <div style={{
                                position: 'absolute',
                                top: '100%',
                                left: '50%',
                                transform: 'translateX(-50%)',
                                border: '8px solid transparent',
                                borderTopColor: '#333',
                            }} />
                        </div>
                    </div>
                ) : (
                    <div style={{
                        border: '1px solid #e0e0e0',
                        borderRadius: 8,
                        overflow: 'hidden',
                    }}>
                        <div style={{
                            padding: '12px 16px',
                            background: '#f7f7f7',
                            fontWeight: 600,
                            fontSize: 16,
                            cursor: 'pointer',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            userSelect: 'none',
                        }}>
                            <span>{summary}</span>
                            <span style={{ fontSize: 12, color: '#999' }}>
                                {open ? '−' : '+'}
                            </span>
                        </div>
                        <div style={{
                            padding: 16,
                            display: open ? 'block' : 'none',
                        }}>
                            <InnerBlocks
                                template={[['core/paragraph', { placeholder: 'Содержимое...' }]]}
                                templateLock={false}
                            />
                        </div>
                    </div>
                )}
            </div>
        </>
    );
}
