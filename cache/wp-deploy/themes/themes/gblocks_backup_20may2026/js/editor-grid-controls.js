( function( wp ) {
  var addFilter = wp.hooks.addFilter;
  var createHigherOrderComponent = wp.compose.createHigherOrderComponent;
  var el = wp.element.createElement;
  var Fragment = wp.element.Fragment;
  var InspectorControls = wp.blockEditor.InspectorControls;
  var PanelBody = wp.components.PanelBody;
  var RadioControl = wp.components.RadioControl;
  var __ = wp.i18n.__;

  function isGridGroup( props ) {
    return props &&
      props.name === 'core/group' &&
      props.attributes &&
      props.attributes.layout &&
      props.attributes.layout.type === 'grid';
  }

  addFilter(
    'blocks.registerBlockType',
    'gblocks/grid-mobile-mode-attribute',
    function( settings, name ) {
      if ( name !== 'core/group' ) {
        return settings;
      }

      settings.attributes = Object.assign( {}, settings.attributes, {
        acetMobileMode: {
          type: 'string',
          default: ''
        }
      } );

      return settings;
    }
  );

  addFilter(
    'editor.BlockEdit',
    'gblocks/grid-mobile-mode-controls',
    createHigherOrderComponent( function( BlockEdit ) {
      return function( props ) {
        if ( ! isGridGroup( props ) ) {
          return el( BlockEdit, props );
        }

        var currentMode = props.attributes.acetMobileMode || '';

        return el(
          Fragment,
          null,
          el( BlockEdit, props ),
          el(
            InspectorControls,
            null,
            el(
              PanelBody,
              {
                title: __( 'На мобильных', 'gblocks' ),
                initialOpen: true
              },
              el( RadioControl, {
                label: __( 'Режим блока', 'gblocks' ),
                selected: currentMode,
                options: [
                  { label: __( 'По умолчанию (1 в ряд)', 'gblocks' ), value: '' },
                  { label: __( '2 в ряд', 'gblocks' ), value: 'stack-2' },
                  { label: __( 'Слайдер', 'gblocks' ), value: 'slider' },
                  { label: __( 'Слайдер-мини', 'gblocks' ), value: 'slider-mini' },
                  { label: __( 'Скрыть на мобильных', 'gblocks' ), value: 'hide' }
                ],
                onChange: function( value ) {
                  props.setAttributes( { acetMobileMode: value || '' } );
                }
              } )
            )
          )
        );
      };
    }, 'withGblocksGridMobileModeControls' )
  );

  addFilter(
    'blocks.getSaveContent.extraProps',
    'gblocks/grid-mobile-mode-save-props',
    function( extraProps, blockType, attributes ) {
      if (
        blockType.name !== 'core/group' ||
        ! attributes ||
        ! attributes.layout ||
        attributes.layout.type !== 'grid' ||
        ! attributes.acetMobileMode
      ) {
        return extraProps;
      }

      return Object.assign( {}, extraProps, {
        'data-acet-mobile-mode': attributes.acetMobileMode
      } );
    }
  );
}( window.wp ) );
