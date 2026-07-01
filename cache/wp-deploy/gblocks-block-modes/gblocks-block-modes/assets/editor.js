( function( wp, config ) {
	if ( ! wp || ! config || ! Object.keys( config ).length ) {
		return;
	}

	var addFilter = wp.hooks.addFilter;
	var createHigherOrderComponent = wp.compose.createHigherOrderComponent;
	var el = wp.element.createElement;
	var Fragment = wp.element.Fragment;
	var InspectorControls = wp.blockEditor.InspectorControls;
	var PanelBody = wp.components.PanelBody;
	var RadioControl = wp.components.RadioControl;
	var __ = wp.i18n.__;
	var legacyModeToClassMap = {
		'stack-2': 'gbm-grid-2-mob',
		'slider': 'slider-mobile',
		'slider-mini': 'scroll-row-mini',
		'hide': 'mobile-hide'
	};
	var classToLegacyModeMap = {
		'gbm-grid-2-mob': 'stack-2',
		'slider-mobile': 'slider',
		'scroll-row-mini': 'slider-mini',
		'mobile-hide': 'hide'
	};

	function tokenizeClasses( className ) {
		if ( ! className ) {
			return [];
		}

		return className
			.split( /\s+/ )
			.map( function( item ) {
				return item.trim();
			} )
			.filter( Boolean );
	}

	function buildClassName( originalClassName, managedClasses, nextClassName ) {
		var managedSet = {};
		var baseClasses;

		managedClasses.forEach( function( className ) {
			managedSet[ className ] = true;
		} );

		baseClasses = tokenizeClasses( originalClassName ).filter( function( className ) {
			return ! managedSet[ className ];
		} );

		if ( nextClassName ) {
			baseClasses.push( nextClassName );
		}

		return baseClasses.join( ' ' ).trim();
	}

	function appendClassIfMissing( className, nextClassName ) {
		var tokens;

		if ( ! nextClassName ) {
			return className || '';
		}

		tokens = tokenizeClasses( className );

		if ( tokens.indexOf( nextClassName ) === -1 ) {
			tokens.push( nextClassName );
		}

		return tokens.join( ' ' ).trim();
	}

	function getSelectedManagedClass( className, managedClasses ) {
		var tokens = tokenizeClasses( className );
		var found = managedClasses.find( function( item ) {
			return tokens.indexOf( item ) !== -1;
		} );

		return found || '';
	}

	function getLegacyModeFromHtml( innerHTML ) {
		var match;

		if ( ! innerHTML || typeof innerHTML !== 'string' ) {
			return '';
		}

		match = innerHTML.match( /data-acet-mobile-mode=["']([^"']+)["']/i );

		return match && match[1] ? match[1] : '';
	}

	function isGroupGridLayout( attributes ) {
		var layout = attributes && attributes.layout ? attributes.layout : null;

		return !! ( layout && layout.type === 'grid' );
	}

	function isGlobalGroupMode( className ) {
		return className === 'mobile-hide';
	}

	function mergeModeOptions( primaryOptions, secondaryOptions ) {
		var map = {};
		var merged = [];

		( primaryOptions || [] ).concat( secondaryOptions || [] ).forEach( function( option ) {
			if ( ! option || ! option.className || map[ option.className ] ) {
				return;
			}
			map[ option.className ] = true;
			merged.push( option );
		} );

		return merged;
	}

	function mergeManagedClasses( firstList, secondList ) {
		var map = {};
		var merged = [];

		( firstList || [] ).concat( secondList || [] ).forEach( function( className ) {
			if ( ! className || map[ className ] ) {
				return;
			}
			map[ className ] = true;
			merged.push( className );
		} );

		return merged;
	}

	function resolveConfigKey( blockName, attributes, configMap ) {
		if ( blockName !== 'core/group' ) {
			return blockName;
		}

		if ( isGroupGridLayout( attributes ) && configMap['core/group-grid'] ) {
			return 'core/group-grid';
		}

		return 'core/group';
	}

	addFilter(
		'blocks.registerBlockType',
		'gbm/register-legacy-mobile-mode-attribute',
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
		'blocks.getBlockAttributes',
		'gbm/migrate-legacy-mobile-mode',
		function( attributes, blockType, innerHTML ) {
			var legacyMode;
			var nextAttributes;
			var hasLegacyAttrInHtml;

			if ( ! blockType || blockType.name !== 'core/group' ) {
				return attributes;
			}

			hasLegacyAttrInHtml = !! getLegacyModeFromHtml( innerHTML );
			legacyMode = attributes.acetMobileMode || getLegacyModeFromHtml( innerHTML );

			if ( ! legacyMode ) {
				return attributes;
			}

			nextAttributes = Object.assign( {}, attributes );

			if ( legacyMode ) {
				nextAttributes.acetMobileMode = legacyMode;
			}

			// Keep saved HTML validation stable: when legacy mode is read from raw HTML,
			// don't mutate className during parsing (it can trigger block recovery).
			if ( ! hasLegacyAttrInHtml && legacyModeToClassMap[ legacyMode ] ) {
				nextAttributes.className = appendClassIfMissing( attributes.className || '', legacyModeToClassMap[ legacyMode ] );
			}

			return nextAttributes;
		}
	);

	// Intentionally do not mutate saved markup for core/group.
	// Adding/removing wrapper props in save filters can trigger Gutenberg
	// validation errors ("unexpected or invalid content") for existing posts.

	addFilter(
		'editor.BlockEdit',
		'gbm/block-mode-controls',
		createHigherOrderComponent( function( BlockEdit ) {
			return function( props ) {
				var resolvedKey = resolveConfigKey( props.name, props.attributes || {}, config );
				var blockConfig = config[ resolvedKey ];
				var globalConfig = config['global/all'] || null;
				var currentMode;
				var options;
				var availableOptions;
				var availableClasses;
				var managedClassesForMutation;
				var blockOptions;
				var globalOptions;
				var controlLabel;
				var isGridGroup;

				if ( ! blockConfig && ! globalConfig ) {
					return el( BlockEdit, props );
				}

				isGridGroup = props.name === 'core/group' ? isGroupGridLayout( props.attributes || {} ) : true;
				blockOptions = ( blockConfig && blockConfig.options ? blockConfig.options : [] ).filter( function( option ) {
					if ( props.name !== 'core/group' ) {
						return true;
					}

					if ( isGridGroup ) {
						return true;
					}

					return isGlobalGroupMode( option.className );
				} );
				globalOptions = globalConfig && globalConfig.options ? globalConfig.options : [];
				availableOptions = mergeModeOptions( blockOptions, globalOptions );
				managedClassesForMutation = mergeManagedClasses(
					blockConfig && blockConfig.managedClasses ? blockConfig.managedClasses : [],
					globalConfig && globalConfig.managedClasses ? globalConfig.managedClasses : []
				);
				availableClasses = availableOptions.map( function( option ) {
					return option.className;
				} );
				currentMode = getSelectedManagedClass( props.attributes.className || '', availableClasses );
				controlLabel = ( blockConfig && blockConfig.label ) || ( globalConfig && globalConfig.label ) || __( 'Режим блока', 'gblocks-block-modes' );
				options = [
					{ label: __( 'Не выбрано', 'gblocks-block-modes' ), value: '' }
				].concat(
					availableOptions.map( function( option ) {
						return {
							label: option.label,
							value: option.className
						};
					} )
				);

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
								title: __( 'Режимы блока', 'gblocks-block-modes' ),
								initialOpen: true
							},
							el( RadioControl, {
								label: controlLabel,
								selected: currentMode,
								options: options,
								onChange: function( value ) {
									var nextClassName = buildClassName(
										props.attributes.className || '',
										managedClassesForMutation,
										value || ''
									);
									var nextAttributes = {
										className: nextClassName || undefined
									};

									if ( props.name === 'core/group' ) {
										nextAttributes.acetMobileMode = classToLegacyModeMap[ value || '' ] || '';
									}

									props.setAttributes( nextAttributes );
								}
							} )
						)
					)
				);
			};
		}, 'withGbmBlockModeControls' )
	);
}( window.wp, window.GBlocksBlockModesConfig || {} ) );
