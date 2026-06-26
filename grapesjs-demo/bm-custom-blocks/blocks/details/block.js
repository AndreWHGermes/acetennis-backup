(function(wp) {
  var el = wp.element.createElement;
  var __ = wp.i18n.__;
  var registerBlockType = wp.blocks.registerBlockType;
  var InnerBlocks = wp.blockEditor.InnerBlocks;
  var InspectorControls = wp.blockEditor.InspectorControls;
  var PanelBody = wp.components.PanelBody;
  var TextControl = wp.components.TextControl;
  var ToggleControl = wp.components.ToggleControl;

  registerBlockType('bm/details', {
    title: 'BM Details',
    icon: 'info',
    category: 'design',

    attributes: {
      title: { type: 'string', default: 'Подробнее' },
      open: { type: 'boolean', default: false },
      tooltip: { type: 'boolean', default: false },
    },

    edit: function(props) {
      var attrs = props.attributes;
      var set = props.setAttributes;

      return [
        el(InspectorControls, null,
          el(PanelBody, { title: 'Настройки Details', initialOpen: true },
            el(TextControl, {
              label: 'Заголовок (summary)',
              value: attrs.title,
              onChange: function(v) { set({ title: v }); },
            }),
            el(ToggleControl, {
              label: 'Открыт по умолчанию',
              checked: attrs.open,
              onChange: function(v) { set({ open: v }); },
            }),
            el(ToggleControl, {
              label: 'Режим подсказки (tooltip)',
              help: 'Показывать как всплывающую подсказку при клике',
              checked: attrs.tooltip,
              onChange: function(v) { set({ tooltip: v }); },
            }),
          ),
        ),
        el('div', { className: 'bm-details-editor' },
          el('div', {
            style: {
              padding: '8px 12px',
              background: '#f9fafb',
              border: '1px solid #e5e7eb',
              borderRadius: '8px 8px 0 0',
              fontWeight: 600,
              fontSize: '14px',
              cursor: 'pointer',
            },
          },
            '▶ ' + attrs.title,
          ),
          el('div', {
            style: {
              padding: '12px',
              border: '1px solid #e5e7eb',
              borderTop: 'none',
              borderRadius: '0 0 8px 8px',
              background: '#fff',
            },
          },
            el(InnerBlocks, {
              allowedBlocks: ['core/paragraph', 'core/heading', 'core/list', 'core/image', 'core/buttons'],
              renderAppender: function() {
                return el(InnerBlocks.ButtonBlockAppender);
              },
            }),
          ),
        ),
      ];
    },

    save: function() {
      return el(InnerBlocks.Content);
    },
  });
})(window.wp);
