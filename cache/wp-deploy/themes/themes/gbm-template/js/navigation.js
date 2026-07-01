/**
 * File navigation.js.
 *
 * Handles toggling the navigation menu for small screens and enables TAB key
 * navigation support for dropdown menus.
 */
( function() {
	const siteNavigation = document.getElementById( 'site-navigation' );
	const masthead = document.getElementById( 'masthead' );

	function syncHeaderOffset() {
		if ( ! masthead ) {
			return;
		}

		document.documentElement.style.setProperty( '--site-header-height', masthead.offsetHeight + 'px' );
	}

	syncHeaderOffset();
	window.addEventListener( 'resize', syncHeaderOffset );
	window.addEventListener( 'orientationchange', syncHeaderOffset );
	window.addEventListener( 'load', syncHeaderOffset );

	// Return early if the navigation doesn't exist.
	if ( ! siteNavigation ) {
		return;
	}

	const button = siteNavigation.getElementsByTagName( 'button' )[ 0 ];

	// Return early if the button doesn't exist.
	if ( 'undefined' === typeof button ) {
		return;
	}

	const menu = siteNavigation.getElementsByTagName( 'ul' )[ 0 ];

	// Hide menu toggle button if menu is empty and return early.
	if ( 'undefined' === typeof menu ) {
		button.style.display = 'none';
		return;
	}

	if ( ! menu.classList.contains( 'nav-menu' ) ) {
		menu.classList.add( 'nav-menu' );
	}

	// Toggle the .toggled class and the aria-expanded value each time the button is clicked.
	button.addEventListener( 'click', function() {
		siteNavigation.classList.toggle( 'toggled' );

		if ( button.getAttribute( 'aria-expanded' ) === 'true' ) {
			button.setAttribute( 'aria-expanded', 'false' );
		} else {
			button.setAttribute( 'aria-expanded', 'true' );
		}
	} );

	// Remove the .toggled class and set aria-expanded to false when the user clicks outside the navigation.
	document.addEventListener( 'click', function( event ) {
		const isClickInside = siteNavigation.contains( event.target );

		if ( ! isClickInside ) {
			siteNavigation.classList.remove( 'toggled' );
			button.setAttribute( 'aria-expanded', 'false' );
		}
	} );

	// Get all the link elements within the menu.
	const links = menu.getElementsByTagName( 'a' );

	// Get all the link elements with children within the menu.
	const linksWithChildren = menu.querySelectorAll( '.menu-item-has-children > a, .page_item_has_children > a' );

	// Toggle focus each time a menu link is focused or blurred.
	for ( const link of links ) {
		link.addEventListener( 'focus', toggleFocus, true );
		link.addEventListener( 'blur', toggleFocus, true );
	}

	// Toggle focus each time a menu link with children receive a touch event.
	for ( const link of linksWithChildren ) {
		link.addEventListener( 'touchstart', toggleFocus, false );
	}

	/**
	 * Sets or removes .focus class on an element.
	 */
	function toggleFocus( event ) {
		if ( event.type === 'focus' || event.type === 'blur' ) {
			let self = this;
			// Move up through the ancestors of the current link until we hit .nav-menu.
			while ( ! self.classList.contains( 'nav-menu' ) ) {
				// On li elements toggle the class .focus.
				if ( 'li' === self.tagName.toLowerCase() ) {
					self.classList.toggle( 'focus' );
				}
				self = self.parentNode;
			}
		}

		if ( event.type === 'touchstart' ) {
			const menuItem = this.parentNode;
			event.preventDefault();
			for ( const link of menuItem.parentNode.children ) {
				if ( menuItem !== link ) {
					link.classList.remove( 'focus' );
				}
			}
			menuItem.classList.toggle( 'focus' );
		}
	}

	/**
	 * Desktop menu overflow: move extra top-level items into "..." dropdown.
	 * Works only on desktop and does not touch mobile/off-canvas behavior.
	 */
	function initDesktopOverflowMenu() {
		const desktopMq = window.matchMedia( '(min-width: 1025px)' );
		const nav = document.getElementById( 'site-navigation' );
		const headerInner = document.querySelector( '.site-header__inner' );
		const branding = document.querySelector( '.site-header .site-branding' );
		const contactBtn = document.querySelector( '.site-header .header-contact-btn' );
		if ( ! nav ) {
			return;
		}

		const list = nav.querySelector( '.menu, .nav-menu' );
		if ( ! list ) {
			return;
		}

		let overflowLi = null;
		const originalItems = [];

		function ensureOverflowItem() {
			if ( overflowLi ) {
				return overflowLi;
			}

			overflowLi = document.createElement( 'li' );
			overflowLi.className = 'menu-item menu-item-has-children menu-overflow-more';
			overflowLi.innerHTML = '<a href="#" aria-label="Ещё пункты меню">...</a><ul class="sub-menu"></ul>';

			const toggleLink = overflowLi.querySelector( 'a' );
			toggleLink.addEventListener( 'click', function( e ) {
				e.preventDefault();
				overflowLi.classList.toggle( 'focus' );
			} );

			return overflowLi;
		}

		function collectOriginalItems() {
			originalItems.length = 0;
			Array.from( list.children ).forEach( function( child ) {
				if ( child !== overflowLi ) {
					originalItems.push( child );
				}
			} );
		}

		function resetItems() {
			const overflowSub = overflowLi ? overflowLi.querySelector( '.sub-menu' ) : null;

			originalItems.forEach( function( item ) {
				list.appendChild( item );
			} );

			if ( overflowSub ) {
				while ( overflowSub.firstChild ) {
					list.appendChild( overflowSub.firstChild );
				}
			}

			if ( overflowLi && overflowLi.parentNode === list ) {
				list.removeChild( overflowLi );
			}
		}

		function fitToWidth() {
			if ( ! desktopMq.matches ) {
				resetItems();
				return;
			}

			const overflow = ensureOverflowItem();
			const overflowSub = overflow.querySelector( '.sub-menu' );
			resetItems();

			let availableWidth = Math.floor( nav.getBoundingClientRect().width );
			if ( headerInner && branding && contactBtn ) {
				const navRect = nav.getBoundingClientRect();
				const contactRect = contactBtn.getBoundingClientRect();
				const headerStyles = window.getComputedStyle( headerInner );
				const headerGap = parseFloat( headerStyles.columnGap || headerStyles.gap || 0 );
				const hardRightLimit = Math.floor( contactRect.left - navRect.left - headerGap );
				if ( hardRightLimit > 0 ) {
					availableWidth = Math.min( availableWidth, hardRightLimit );
				}
			}
			if ( ! availableWidth ) {
				return;
			}

			const topLevelItems = Array.from( originalItems );
			const listStyles = window.getComputedStyle( list );
			const itemGap = parseFloat( listStyles.columnGap || listStyles.gap || 0 );
			const itemWidths = topLevelItems.map( function( item ) {
				return Math.ceil( item.getBoundingClientRect().width );
			} );

			list.appendChild( overflow );
			const overflowWidth = Math.ceil( overflow.getBoundingClientRect().width ) || 44;
			list.removeChild( overflow );

			let usedWidth = itemWidths.reduce( function( sum, width ) {
				return sum + width;
			}, 0 ) + Math.max( 0, ( topLevelItems.length - 1 ) * itemGap );

			let needsOverflow = usedWidth > availableWidth;

			while ( needsOverflow && topLevelItems.length > 1 ) {
				const itemToMove = topLevelItems.pop();
				const removedWidth = itemWidths.pop() || 0;
				usedWidth -= removedWidth;
				if ( topLevelItems.length >= 1 ) {
					usedWidth -= itemGap;
				}

				if ( overflow.parentNode !== list ) {
					list.appendChild( overflow );
				}

				overflowSub.insertBefore( itemToMove, overflowSub.firstChild );
				needsOverflow = ( usedWidth + overflowWidth ) > availableWidth;
			}

			if ( overflowSub.children.length === 0 && overflow.parentNode === list ) {
				list.removeChild( overflow );
			}
		}

		collectOriginalItems();

		let resizeRaf = null;
		function onResize() {
			if ( resizeRaf ) {
				cancelAnimationFrame( resizeRaf );
			}
			resizeRaf = requestAnimationFrame( fitToWidth );
		}

		window.addEventListener( 'resize', onResize );
		window.addEventListener( 'orientationchange', onResize );
		window.addEventListener( 'load', onResize );
		if ( document.fonts && document.fonts.ready ) {
			document.fonts.ready.then( function() {
				syncHeaderOffset();
				onResize();
			} );
		}
		setTimeout( fitToWidth, 0 );
	}

	initDesktopOverflowMenu();
}() );
