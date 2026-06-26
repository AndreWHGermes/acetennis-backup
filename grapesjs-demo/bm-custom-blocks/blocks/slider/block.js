(function(wp) {
  var el = wp.element.createElement;
  var __ = wp.i18n.__;
  var registerBlockType = wp.blocks.registerBlockType;
  var InnerBlocks = wp.blockEditor.InnerBlocks;
  var InspectorControls = wp.blockEditor.InspectorControls;
  var PanelBody = wp.components.PanelBody;
  var RangeControl = wp.components.RangeControl;
  var ToggleControl = wp.components.ToggleControl;

  var ALLOWED = wp.blocks.getBlockTypes().map(function(b) { return b.name; });

  registerBlockType('bm/slider', {
    title: 'BM Slider',
    icon: 'slides',
    category: 'design',
    supports: { align: ['wide', 'full'] },

    attributes: {
      perViewDesktop: { type: 'number', default: 3 },
      perViewTablet: { type: 'number', default: 2 },
      perViewMobile: { type: 'number', default: 1 },
      gap: { type: 'number', default: 16 },
      autoplay: { type: 'boolean', default: false },
      arrows: { type: 'boolean', default: true },
      pagination: { type: 'boolean', default: true },
      height: { type: 'string', default: 'auto' },
    },

    edit: function(props) {
      var attrs = props.attributes;
      var set = props.setAttributes;
      var hasSlides = props.hasInnerBlocks;

      return [
        el(InspectorControls, null,
          el(PanelBody, { title: 'Количество слайдов', initialOpen: true },
            el(RangeControl, {
              label: 'Desktop',
              value: attrs.perViewDesktop,
              onChange: function(v) { set({ perViewDesktop: v }); },
              min: 1, max: 6,
            }),
            el(RangeControl, {
              label: 'Tablet',
              value: attrs.perViewTablet,
              onChange: function(v) { set({ perViewTablet: v }); },
              min: 1, max: 4,
            }),
            el(RangeControl, {
              label: 'Mobile',
              value: attrs.perViewMobile,
              onChange: function(v) { set({ perViewMobile: v }); },
              min: 1, max: 3,
            }),
            el(RangeControl, {
              label: 'Отступ между слайдами',
              value: attrs.gap,
              onChange: function(v) { set({ gap: v }); },
              min: 0, max: 40, step: 4,
            }),
          ),
          el(PanelBody, { title: 'Управление', initialOpen: false },
            el(ToggleControl, {
              label: 'Автовоспроизведение',
              checked: attrs.autoplay,
              onChange: function(v) { set({ autoplay: v }); },
            }),
            el(ToggleControl, {
              label: 'Стрелки навигации',
              checked: attrs.arrows,
              onChange: function(v) { set({ arrows: v }); },
            }),
            el(ToggleControl, {
              label: 'Точки (pagination)',
              checked: attrs.pagination,
              onChange: function(v) { set({ pagination: v }); },
            }),
          ),
        ),
        el('div', { className: 'bm-slider-editor' },
          el('div', {
            className: 'bm-slider-editor-label',
            style: {
              background: '#f0f0f0',
              padding: '8px 12px',
              borderRadius: '4px 4px 0 0',
              fontSize: '12px',
              color: '#666',
              display: 'flex',
              justifyContent: 'space-between',
            },
          },
            el('span', null, '🎠 Слайдер: ' + attrs.perViewDesktop + ' на десктопе, ' + attrs.perViewTablet + ' на планшете, ' + attrs.perViewMobile + ' на телефоне'),
          ),
          el('div', { style: { padding: '12px', background: '#fafafa', border: '1px dashed #ccc', borderRadius: '0 0 4px 4px' } },
            el(InnerBlocks, {
              allowedBlocks: ['core/cover', 'core/image', 'core/group', 'core/columns', 'core/heading', 'core/paragraph', 'core/buttons', 'core/column', 'bm/card'],
              templateLock: false,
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
