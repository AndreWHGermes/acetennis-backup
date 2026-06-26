(function(wp) {
  var el = wp.element.createElement;
  var __ = wp.i18n.__;
  var registerBlockType = wp.blocks.registerBlockType;
  var InnerBlocks = wp.blockEditor.InnerBlocks;
  var InspectorControls = wp.blockEditor.InspectorControls;
  var PanelBody = wp.components.PanelBody;
  var RangeControl = wp.components.RangeControl;
  var ColorPalette = wp.components.ColorPalette;
  var TextControl = wp.components.TextControl;

  var COLORS = [
    { name: 'Белый', color: '#ffffff' },
    { name: 'Серый', color: '#f9fafb' },
    { name: 'Голубой', color: '#eef2ff' },
    { name: 'Зелёный', color: '#ecfdf5' },
    { name: 'Красный', color: '#fef2f2' },
    { name: 'Тёмный', color: '#1f2937' },
  ];

  registerBlockType('bm/card', {
    title: 'BM Card',
    icon: 'align-center',
    category: 'design',
    supports: { align: true },

    attributes: {
      padding: { type: 'number', default: 24 },
      bgColor: { type: 'string', default: '#ffffff' },
      radius: { type: 'number', default: 12 },
      shadow: { type: 'string', default: '0 1px 3px rgba(0,0,0,0.1)' },
      border: { type: 'string', default: '1px solid #e5e7eb' },
    },

    edit: function(props) {
      var attrs = props.attributes;
      var set = props.setAttributes;

      var style = {
        padding: attrs.padding + 'px',
        background: attrs.bgColor,
        borderRadius: attrs.radius + 'px',
        boxShadow: attrs.shadow,
        border: attrs.border,
        minHeight: '60px',
      };

      return [
        el(InspectorControls, null,
          el(PanelBody, { title: 'Настройки карточки', initialOpen: true },
            el(RangeControl, {
              label: 'Внутренний отступ',
              value: attrs.padding,
              onChange: function(v) { set({ padding: v }); },
              min: 0, max: 60, step: 4,
            }),
            el(RangeControl, {
              label: 'Скругление',
              value: attrs.radius,
              onChange: function(v) { set({ radius: v }); },
              min: 0, max: 30, step: 2,
            }),
            el(ColorPalette, {
              label: 'Цвет фона',
              value: attrs.bgColor,
              colors: COLORS,
              onChange: function(v) { set({ bgColor: v || '#ffffff' }); },
            }),
            el(TextControl, {
              label: 'Тень',
              value: attrs.shadow,
              onChange: function(v) { set({ shadow: v }); },
            }),
            el(TextControl, {
              label: 'Рамка',
              value: attrs.border,
              onChange: function(v) { set({ border: v }); },
            }),
          )
        ),
        el('div', { className: 'bm-card-editor', style: style },
          el(InnerBlocks, {
            templateLock: false,
            renderAppender: function() {
              return el(InnerBlocks.ButtonBlockAppender);
            },
          })
        ),
      ];
    },

    save: function() {
      return el(InnerBlocks.Content);
    },
  });
})(window.wp);
