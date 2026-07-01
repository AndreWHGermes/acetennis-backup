/* global wp, jQuery */
( function( $ ) {
	function gbm-templateApplyThreeColumnLayout() {
		var $section = $( '#sub-accordion-section-gbm-template_colors_full' );
		if ( ! $section.length ) { return; }
		$section.find( '.customize-control' ).each( function() {
			var $control = $( this );
			var id = $control.attr( 'id' ) || '';
			if ( id === 'customize-control-gbm-template_core_colors_editor' || id === 'customize-control-gbm-template_palette_generate_button' || id.indexOf( 'customize-control-gbm-template_color_heading_' ) === 0 ) {
				$control.removeClass( 'gbm-template-three-col' ).addClass( 'gbm-template-full-row gbm-template-heading-row' );
				return;
			}
			// Hide legacy core color controls; we render them in compact custom UI.
			if ( id.indexOf( 'customize-control-gbm-template_color_seed_' ) === 0 || id === 'customize-control-gbm-template_custom_colors' ) {
				$control.hide();
				return;
			}
			$control.removeClass( 'gbm-template-three-col' );
		} );
		$section.find( '.wp-color-result-text' ).text( 'выбрать' );
	}

	function gbm-templateInitCustomColorsEditor() {
		var $input = $( '#customize-control-gbm-template_custom_colors input, #customize-control-gbm-template_custom_colors textarea' ).first();
		var $host = $( '#gbm-template-custom-colors-editor' );
		if ( ! $input.length || ! $host.length || $host.data( 'ready' ) ) { return; }
		var rows = [];
		try { rows = JSON.parse( $input.val() || '[]' ); } catch ( e ) { rows = []; }
		function toSlug( value ) {
			return ( value || '' ).toString().toLowerCase().replace( /[^a-z0-9]+/g, '-' ).replace( /^-+|-+$/g, '' );
		}
		function normalizeHex( value, fallback ) {
			var hex = ( value || '' ).toString().trim();
			if ( hex.charAt( 0 ) !== '#' ) { hex = '#' + hex; }
			if ( /^#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?$/.test( hex ) ) { return hex.toLowerCase(); }
			return ( fallback || '#000000' ).toLowerCase();
		}
		function sync() { $input.val( JSON.stringify( rows ) ).trigger( 'change' ); }
		function render() {
			var html = '';
			rows.forEach( function( r, i ) {
				var color = normalizeHex( r.color, '#000000' );
				html += '<div class="gbm-template-row" data-i="' + i + '">' +
					'<input class="g-name" placeholder="Название (english)" value="' + ( r.name || '' ) + '"/>' +
					'<input class="g-hex" placeholder="#000000" value="' + color + '"/>' +
					'<input class="g-color" type="color" value="' + color + '" title="Выбрать цвет"/>' +
					'<button type="button" class="g-del" aria-label="Удалить">×</button>' +
					'</div>';
			} );
			html += '<button type="button" class="button button-secondary g-add">Добавить цвет</button>';
			$host.html( html );
		}
		$host.on( 'click', '.g-add', function() { rows.push( { name: '', slug: '', color: '#000000' } ); render(); sync(); } );
		$host.on( 'click', '.g-del', function() { rows.splice( parseInt( $( this ).closest( '.gbm-template-row' ).data( 'i' ), 10 ), 1 ); render(); sync(); } );
		$host.on( 'input change', '.g-name,.g-hex,.g-color', function() {
			var $r = $( this ).closest( '.gbm-template-row' );
			var i = parseInt( $r.data( 'i' ), 10 );
			var name = $r.find( '.g-name' ).val() || '';
			var currentColor = $r.find( '.g-color' ).val() || '#000000';
			var hex;
			if ( $( this ).hasClass( 'g-color' ) ) {
				hex = normalizeHex( currentColor, '#000000' );
			} else {
				hex = normalizeHex( $r.find( '.g-hex' ).val(), currentColor );
			}
			$r.find( '.g-hex' ).val( hex );
			$r.find( '.g-color' ).val( hex );
			rows[ i ] = { name: name, slug: toSlug( name ), color: hex };
			sync();
		} );
		render();
		$host.data( 'ready', true );
	}
	function gbm-templateInitCoreColorsEditor() {
		var $host = $( '#gbm-template-core-colors-editor' );
		if ( ! $host.length || $host.data( 'ready' ) ) { return; }
		var core = [
			[ 'gbm-template_color_seed_brand', 'Brand' ],
			[ 'gbm-template_color_seed_brand-lighter', 'Brand Lighter' ],
			[ 'gbm-template_color_seed_brand-light', 'Brand Light' ],
			[ 'gbm-template_color_seed_brand-dark', 'Brand Dark' ],
			[ 'gbm-template_color_seed_brand-darker', 'Brand Darker' ],
			[ 'gbm-template_color_seed_accent', 'Accent' ],
			[ 'gbm-template_color_seed_accent-lighter', 'Accent Lighter' ],
			[ 'gbm-template_color_seed_accent-light', 'Accent Light' ],
			[ 'gbm-template_color_seed_accent-dark', 'Accent Dark' ],
			[ 'gbm-template_color_seed_accent-darker', 'Accent Darker' ],
			[ 'gbm-template_color_seed_neutral', 'Neutral' ],
			[ 'gbm-template_color_seed_neutral-lighter', 'Neutral Lighter' ],
			[ 'gbm-template_color_seed_neutral-light', 'Neutral Light' ],
			[ 'gbm-template_color_seed_neutral-dark', 'Neutral Dark' ],
			[ 'gbm-template_color_seed_neutral-darker', 'Neutral Darker' ],
			[ 'gbm-template_color_seed_success', 'Success' ],
			[ 'gbm-template_color_seed_info', 'Info' ],
			[ 'gbm-template_color_seed_warning', 'Warning' ],
			[ 'gbm-template_color_seed_danger', 'Danger' ]
		];
		core.forEach( function( item ) {
			$( '#customize-control-' + item[0] ).hide();
		} );
		function render() {
			var html = '';
			core.forEach( function( item ) {
				var id = item[0];
				var label = item[1];
				var val = '#000000';
				if ( wp.customize.has( id ) ) { val = wp.customize( id )() || '#000000'; }
				html += '<div class="gbm-template-core-row" data-id="' + id + '"><span class="g-core-label">' + label + '</span><input class="g-core-hex" value="' + val + '"/><input class="g-core-color" type="color" value="' + val + '"/></div>';
			} );
			$host.html( html );
		}
		$host.on( 'input change', '.g-core-hex,.g-core-color', function() {
			var $row = $( this ).closest( '.gbm-template-core-row' );
			var id = $row.data( 'id' );
			var hex = $( this ).hasClass( 'g-core-color' ) ? $row.find( '.g-core-color' ).val() : $row.find( '.g-core-hex' ).val();
			if ( hex.charAt( 0 ) !== '#' ) { hex = '#' + hex; }
			if ( ! /^#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?$/.test( hex ) ) { return; }
			hex = hex.toLowerCase();
			$row.find( '.g-core-hex' ).val( hex );
			$row.find( '.g-core-color' ).val( hex );
			if ( wp.customize.has( id ) ) { wp.customize( id ).set( hex ); }
		} );
		render();
		$host.data( 'ready', true );
	}

	wp.customize.bind( 'ready', function() {
		gbm-templateApplyThreeColumnLayout();
		gbm-templateInitCoreColorsEditor();
		gbm-templateInitCustomColorsEditor();
	} );
}( jQuery ) );
