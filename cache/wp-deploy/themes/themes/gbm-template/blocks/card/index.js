( function( blocks, element, blockEditor, components, i18n, data ) {
	var el = element.createElement;
	var Fragment = element.Fragment;
	var __ = i18n.__;
	var InspectorControls = blockEditor.InspectorControls;
	var BlockControls = blockEditor.BlockControls;
	var useBlockProps = blockEditor.useBlockProps;
	var InnerBlocks = blockEditor.InnerBlocks;
	var MediaUpload = blockEditor.MediaUpload;
	var MediaUploadCheck = blockEditor.MediaUploadCheck;
	var PanelBody = components.PanelBody;
	var ToggleControl = components.ToggleControl;
	var RangeControl = components.RangeControl;
	var Button = components.Button;
	var BaseControl = components.BaseControl;
	var ColorPalette = components.ColorPalette;
	var ToolbarGroup = components.ToolbarGroup;
	var ToolbarButton = components.ToolbarButton;

	blocks.registerBlockType( 'gbm-template/card', {
		edit: function( props ) {
			var attributes = props.attributes;
			var setAttributes = props.setAttributes;

			// Build class string.
			var className = 'wp-block-gbm-template-card';
			if ( attributes.variant && 'default' !== attributes.variant ) {
				className += ' ' + attributes.variant;
			}

			// Background image inline style.
			var bgStyle = {};
			if ( attributes.bgImageUrl ) {
				bgStyle.backgroundImage = 'url(' + attributes.bgImageUrl + ')';
				bgStyle.backgroundSize = 'cover';
				bgStyle.backgroundRepeat = 'no-repeat';
				bgStyle.backgroundPosition = 'center';
				if ( attributes.bgImageFixed ) {
					bgStyle.backgroundAttachment = 'fixed';
				}
			}

			var blockProps = useBlockProps( {
				className: className,
				style: bgStyle,
			} );

			// Toolbar: variant selector (native select in toolbar).
			var currentVariant = attributes.variant || 'default';
			var variantControls = el(
				BlockControls,
				{ group: 'inline' },
				el(
					ToolbarGroup,
					null,
					el(
						ToolbarButton,
						{
							icon: 'layout',
							label: __( 'Variant:', 'gbm-template' ),
						},
						__( 'Style', 'gbm-template' )
					),
					el( 'select', {
						className: 'components-select-control__input',
						value: currentVariant,
						'aria-label': __( 'Card Variant', 'gbm-template' ),
						onChange: function( e ) {
							setAttributes( { variant: e.target.value } );
						},
						style: {
							marginLeft: '4px',
							fontSize: '13px',
							minHeight: '30px',
						},
					},
						el( 'option', { value: 'default' }, __( 'Default', 'gbm-template' ) ),
						el( 'option', { value: 'outline' }, __( 'Outline', 'gbm-template' ) ),
						el( 'option', { value: 'outline-muted' }, __( 'Outline Muted', 'gbm-template' ) ),
						el( 'option', { value: 'outline-accent' }, __( 'Outline Accent', 'gbm-template' ) ),
						el( 'option', { value: 'outline-ghost' }, __( 'Outline Ghost', 'gbm-template' ) ),
						el( 'option', { value: 'ghost' }, __( 'Ghost', 'gbm-template' ) ),
						el( 'option', { value: 'noshadow' }, __( 'No Shadow', 'gbm-template' ) ),
						el( 'option', { value: 'gradient-brand' }, __( 'Gradient Brand', 'gbm-template' ) ),
						el( 'option', { value: 'gradient-accent' }, __( 'Gradient Accent', 'gbm-template' ) ),
						el( 'option', { value: 'gradient-neutral' }, __( 'Gradient Neutral', 'gbm-template' ) ),
					)
				)
			);

			// Inspector panel: background image.
			var bgImagePanel = el(
				PanelBody,
				{
					title: __( 'Background Image', 'gbm-template' ),
					initialOpen: false,
				},
				el(
					MediaUploadCheck,
					null,
					el(
						BaseControl,
						{ label: __( 'Image', 'gbm-template' ) },
						el( MediaUpload, {
							allowedTypes: [ 'image' ],
							value: attributes.bgImageId,
							onSelect: function( media ) {
								setAttributes( {
									bgImageId: media.id,
									bgImageUrl: media.url,
								} );
							},
							render: function( obj ) {
								return el( 'div', { style: { display: 'flex', gap: '8px', flexWrap: 'wrap' } },
									el( Button, {
										variant: 'secondary',
										onClick: obj.open,
									}, attributes.bgImageUrl ? __( 'Replace Image', 'gbm-template' ) : __( 'Select Image', 'gbm-template' ) ),
									attributes.bgImageUrl ? el( Button, {
										variant: 'tertiary',
										isDestructive: true,
										onClick: function() {
											setAttributes( {
												bgImageId: 0,
												bgImageUrl: '',
												bgImageOverlay: false,
												bgImageOverlayColor: '',
												bgImageFixed: false,
											} );
										},
									}, __( 'Remove', 'gbm-template' ) ) : null
								);
							},
						} )
					)
				),
				// Thumbnail preview.
				attributes.bgImageUrl ? el( 'div', {
					style: {
						marginTop: '8px',
						padding: '4px',
						border: '1px solid #ddd',
						borderRadius: '4px',
						background: '#f0f0f0',
					},
				},
					el( 'img', {
						src: attributes.bgImageUrl,
						alt: __( 'Background preview', 'gbm-template' ),
						style: { maxWidth: '100%', height: 'auto', display: 'block' },
					} )
				) : null,
				// Fixed background toggle.
				attributes.bgImageUrl ? el( ToggleControl, {
					label: __( 'Fixed background (parallax)', 'gbm-template' ),
					checked: !! attributes.bgImageFixed,
					onChange: function( val ) {
						setAttributes( { bgImageFixed: val } );
					},
				} ) : null,
				// Overlay toggle.
				attributes.bgImageUrl ? el( ToggleControl, {
					label: __( 'Enable overlay', 'gbm-template' ),
					checked: !! attributes.bgImageOverlay,
					onChange: function( val ) {
						setAttributes( {
							bgImageOverlay: val,
							bgImageOverlayColor: val && ! attributes.bgImageOverlayColor ? '#000000' : attributes.bgImageOverlayColor,
						} );
					},
				} ) : null,
				// Overlay colour.
				attributes.bgImageUrl && attributes.bgImageOverlay ? el( ColorPalette, {
					label: __( 'Overlay color', 'gbm-template' ),
					value: attributes.bgImageOverlayColor,
					onChange: function( val ) {
						setAttributes( { bgImageOverlayColor: val } );
					},
					clearable: true,
				} ) : null,
				// Overlay opacity.
				attributes.bgImageUrl && attributes.bgImageOverlay ? el( RangeControl, {
					label: __( 'Overlay opacity', 'gbm-template' ),
					value: attributes.bgImageOverlayOpacity,
					onChange: function( val ) {
						setAttributes( { bgImageOverlayOpacity: val } );
					},
					min: 0,
					max: 100,
					step: 5,
				} ) : null
			);

			return el(
				Fragment,
				null,
				variantControls,
				el( InspectorControls, null, bgImagePanel ),
				el( 'div', blockProps,
					el( 'div', { className: 'wp-block-gbm-template-card__inner' },
						el( InnerBlocks, {
							allowedBlocks: true,
							templateLock: false,
							renderAppender: InnerBlocks.ButtonBlockAppender,
						} )
					)
				)
			);
		},

		// save() must return InnerBlocks.Content so WordPress
		// can serialize inner blocks into post_content.
		// The full wrapper structure is added by render.php on the frontend.
		save: function() {
			return el( InnerBlocks.Content );
		},
	} );
} )(
	window.wp.blocks,
	window.wp.element,
	window.wp.blockEditor,
	window.wp.components,
	window.wp.i18n,
	window.wp.data
);
