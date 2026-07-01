/* global Swiper */
( function() {
  var mobileMediaQuery = window.matchMedia( '(max-width: 767px)' );

  function markLargeGridsForScroll() {
    var groups = document.querySelectorAll( '.wp-block-group' );

    groups.forEach( function( group ) {
      var isGrid = getComputedStyle( group ).display === 'grid' || group.className.indexOf( 'is-layout-grid' ) !== -1;
      var childCount = group.children ? group.children.length : 0;

      if ( isGrid && childCount > 3 ) {
        group.classList.add( 'landing-grid-scroll' );
      }
    } );
  }

  function isManagedBlock( el ) {
    return !! el && el.matches( '.wp-block-group, .wp-block-gallery' );
  }

  function isNativeRail( el ) {
    if ( ! isManagedBlock( el ) ) {
      return false;
    }

    if ( el.classList.contains( 'scroll-row' ) && mobileMediaQuery.matches ) {
      return true;
    }

    if ( el.classList.contains( 'scroll-row-mini' ) && mobileMediaQuery.matches ) {
      return true;
    }

    return false;
  }

  function isSwiperMode( el ) {
    if ( ! isManagedBlock( el ) ) {
      return false;
    }

    if ( el.classList.contains( 'slider-all' ) ) {
      return true;
    }

    if ( el.classList.contains( 'slider-pc-2' ) || el.classList.contains( 'slider-pc-3' ) ) {
      return true;
    }

    if ( el.classList.contains( 'slider-mobile' ) && mobileMediaQuery.matches ) {
      return true;
    }

    return false;
  }

  function getManagedBlocks() {
    return Array.prototype.filter.call(
      document.querySelectorAll( '.wp-block-group, .wp-block-gallery' ),
      isManagedBlock
    );
  }

  function getNativeRails() {
    return getManagedBlocks().filter( isNativeRail );
  }

  function getSwiperBlocks() {
    return getManagedBlocks().filter( isSwiperMode );
  }

  function resetNativeRailInlineStyles() {
    getNativeRails().forEach( function( el ) {
      el.style.removeProperty( 'width' );
      el.style.removeProperty( 'max-width' );
      el.style.removeProperty( 'margin-left' );
      el.style.removeProperty( 'margin-right' );
      el.style.removeProperty( 'padding-left' );
      el.style.removeProperty( 'padding-right' );
      el.style.removeProperty( 'left' );
      el.style.removeProperty( 'right' );
      el.style.removeProperty( 'transform' );
      el.style.removeProperty( 'position' );
      el.style.removeProperty( 'overflow' );
      el.style.removeProperty( 'overflow-x' );
      el.style.removeProperty( 'overflow-y' );
      el.style.removeProperty( 'box-sizing' );
    } );
  }

  function cleanupCarouselWrappers() {
    document.querySelectorAll( '.carousel-bleed' ).forEach( function( wrapper ) {
      var rail = Array.prototype.find.call( wrapper.children, isNativeRail );

      if ( ! rail ) {
        while ( wrapper.firstChild ) {
          wrapper.parentNode.insertBefore( wrapper.firstChild, wrapper );
        }

        wrapper.remove();
        return;
      }

      Array.prototype.slice.call( wrapper.children ).forEach( function( child ) {
        if ( child !== rail ) {
          child.remove();
        }
      } );
    } );
  }

  function wrapNativeRails() {
    getNativeRails().forEach( function( rail ) {
      if ( rail.parentElement && rail.parentElement.classList.contains( 'carousel-bleed' ) ) {
        rail.dataset.carouselWrapped = '1';
        return;
      }

      if ( rail.dataset.carouselWrapped === '1' ) {
        return;
      }

      var wrapper = document.createElement( 'div' );
      wrapper.className = 'carousel-bleed';
      rail.parentNode.insertBefore( wrapper, rail );
      wrapper.appendChild( rail );
      rail.dataset.carouselWrapped = '1';
    } );
  }

  function resetNativeRailScrollPosition() {
    var userInteractedClass = 'carousel-user-interacted';

    function markInteraction( rail ) {
      rail.classList.add( userInteractedClass );
    }

    function forceLeftEdge() {
      getNativeRails().forEach( function( rail ) {
        if ( ! rail.classList.contains( userInteractedClass ) ) {
          rail.scrollLeft = 0;

          if ( typeof rail.scrollTo === 'function' ) {
            rail.scrollTo( { left: 0, top: 0, behavior: 'auto' } );
          }
        }

        if ( rail.dataset.interactionBound ) {
          return;
        }

        var startX = null;
        var startY = null;

        rail.addEventListener( 'touchstart', function( e ) {
          if ( ! e.touches || ! e.touches.length ) {
            return;
          }

          startX = e.touches[0].clientX;
          startY = e.touches[0].clientY;
        }, { passive: true } );

        rail.addEventListener( 'touchmove', function( e ) {
          var dx;
          var dy;

          if ( rail.classList.contains( userInteractedClass ) || ! e.touches || ! e.touches.length || startX === null || startY === null ) {
            return;
          }

          dx = Math.abs( e.touches[0].clientX - startX );
          dy = Math.abs( e.touches[0].clientY - startY );

          if ( dx > 10 && dx > dy ) {
            markInteraction( rail );
          }
        }, { passive: true } );

        rail.addEventListener( 'touchend', function() {
          startX = null;
          startY = null;
        }, { passive: true } );

        rail.addEventListener( 'mousedown', function() {
          markInteraction( rail );
        } );

        rail.addEventListener( 'wheel', function( e ) {
          if ( Math.abs( e.deltaX ) > Math.abs( e.deltaY ) && Math.abs( e.deltaX ) > 2 ) {
            markInteraction( rail );
          }
        }, { passive: true } );

        rail.addEventListener( 'scroll', function() {
          if ( ! rail.classList.contains( userInteractedClass ) && rail.scrollLeft !== 0 ) {
            rail.scrollLeft = 0;
          }
        }, { passive: true } );

        rail.dataset.interactionBound = '1';
      } );
    }

    forceLeftEdge();
    requestAnimationFrame( forceLeftEdge );
    setTimeout( forceLeftEdge, 120 );
    setTimeout( forceLeftEdge, 500 );
    setTimeout( forceLeftEdge, 900 );
    setTimeout( forceLeftEdge, 1600 );
    window.addEventListener( 'resize', forceLeftEdge );
    window.addEventListener( 'pageshow', forceLeftEdge );
    window.addEventListener( 'load', forceLeftEdge );
  }

  function collectSwiperChildren( el ) {
    return Array.prototype.filter.call( el.children, function( child ) {
      return ! child.classList.contains( 'swiper-wrapper' ) &&
        ! child.classList.contains( 'swiper-pagination' ) &&
        ! child.classList.contains( 'swiper-button-prev' ) &&
        ! child.classList.contains( 'swiper-button-next' );
    } );
  }

  function ensureSwiperStructure( el ) {
    var wrapper;
    var slides;
    var pagination;
    var prevButton;
    var nextButton;
    var navContainer;

    if ( el.dataset.gblocksSwiperPrepared === '1' ) {
      return;
    }

    wrapper = document.createElement( 'div' );
    wrapper.className = 'swiper-wrapper';
    slides = collectSwiperChildren( el );

    slides.forEach( function( child ) {
      child.classList.add( 'swiper-slide' );
      wrapper.appendChild( child );
    } );

    pagination = document.createElement( 'div' );
    pagination.className = 'swiper-pagination';

    prevButton = document.createElement( 'div' );
    prevButton.className = 'swiper-button-prev';
    prevButton.setAttribute( 'role', 'button' );
    prevButton.setAttribute( 'tabindex', '0' );
    prevButton.setAttribute( 'aria-label', 'РџСЂРµРґС‹РґСѓС‰РёР№ СЃР»Р°Р№Рґ' );

    nextButton = document.createElement( 'div' );
    nextButton.className = 'swiper-button-next';
    nextButton.setAttribute( 'role', 'button' );
    nextButton.setAttribute( 'tabindex', '0' );
    nextButton.setAttribute( 'aria-label', 'РЎР»РµРґСѓСЋС‰РёР№ СЃР»Р°Р№Рґ' );

    el.appendChild( wrapper );

    if ( el.parentNode ) {
      navContainer = document.createElement( 'div' );
      navContainer.className = 'gblocks-swiper-nav pg-reviews-nav';
      navContainer.appendChild( prevButton );
      navContainer.appendChild( nextButton );
      el.parentNode.insertBefore( navContainer, el );
      el.gblocksNavContainer = navContainer;
      el.gblocksNavPrevEl = prevButton;
      el.gblocksNavNextEl = nextButton;
    } else {
      el.appendChild( prevButton );
      el.appendChild( nextButton );
    }

    el.appendChild( pagination );
    el.classList.add( 'swiper', 'gblocks-swiper-host' );
    el.dataset.gblocksSwiperPrepared = '1';
  }

  function destroySwiperStructure( el ) {
    var instance = el.gblocksSwiperInstance;
    var wrapper = el.querySelector( ':scope > .swiper-wrapper' );
    var pagination = el.querySelector( ':scope > .swiper-pagination' );
    var prevButton = el.querySelector( ':scope > .swiper-button-prev' );
    var nextButton = el.querySelector( ':scope > .swiper-button-next' );

    if ( instance && typeof instance.destroy === 'function' ) {
      instance.destroy( true, false );
      el.gblocksSwiperInstance = null;
    }

    if ( wrapper ) {
      Array.prototype.slice.call( wrapper.children ).forEach( function( child ) {
        child.classList.remove( 'swiper-slide' );
        el.insertBefore( child, wrapper );
      } );

      wrapper.remove();
    }

    if ( pagination ) {
      pagination.remove();
    }

    if ( prevButton ) {
      prevButton.remove();
    }

    if ( nextButton ) {
      nextButton.remove();
    }

    if ( el.gblocksNavContainer && el.gblocksNavContainer.parentNode ) {
      el.gblocksNavContainer.parentNode.removeChild( el.gblocksNavContainer );
    }

    el.gblocksNavContainer = null;
    el.gblocksNavPrevEl = null;
    el.gblocksNavNextEl = null;

    el.classList.remove( 'swiper', 'gblocks-swiper-host', 'swiper-initialized', 'swiper-backface-hidden' );
    delete el.dataset.gblocksSwiperPrepared;
  }

  function buildSwiperOptions( el ) {
    var isGallery = el.matches( '.wp-block-gallery' );
    var isReviews = el.classList.contains( 'pg-reviews' );
    var desktopSlidesPerView = null;
    var rootStyles = getComputedStyle( document.documentElement );
    var mobilePad = parseFloat( rootStyles.getPropertyValue( '--content-rail-pad-x-mobile' ) ) || 16;

    if ( el.classList.contains( 'slider-pc-2' ) ) {
      desktopSlidesPerView = 2;
    } else if ( el.classList.contains( 'slider-pc-3' ) ) {
      desktopSlidesPerView = 3;
    }

    return {
      slidesPerView: 1.12,
      spaceBetween: 16,
      slidesOffsetBefore: 0,
      slidesOffsetAfter: mobilePad * 2,
      watchOverflow: true,
      watchSlidesProgress: !! isReviews,
      watchSlidesVisibility: !! isReviews,
      resistanceRatio: 0.85,
      centeredSlides: false,
      pagination: {
        el: el.querySelector( ':scope > .swiper-pagination' ),
        clickable: true
      },
      navigation: {
        prevEl: el.gblocksNavPrevEl || el.querySelector( ':scope > .swiper-button-prev' ),
        nextEl: el.gblocksNavNextEl || el.querySelector( ':scope > .swiper-button-next' )
      },
      breakpoints: {
        768: {
          slidesPerView: el.classList.contains( 'slider-all' ) ? ( isGallery ? 2.2 : 1.3 ) : 1.12,
          spaceBetween: 20,
          slidesOffsetBefore: 0,
          slidesOffsetAfter: 0
        },
        1024: {
          slidesPerView: null !== desktopSlidesPerView ? desktopSlidesPerView : ( el.classList.contains( 'slider-all' ) ? ( isGallery ? 3 : 1.45 ) : 1.12 ),
          spaceBetween: 24,
          slidesOffsetBefore: 0,
          slidesOffsetAfter: 0
        }
      }
    };
  }

  function syncSwipers() {
    getManagedBlocks().forEach( function( el ) {
      if ( isSwiperMode( el ) ) {
        ensureSwiperStructure( el );

        if ( ! el.gblocksSwiperInstance && typeof window.Swiper === 'function' ) {
          el.gblocksSwiperInstance = new window.Swiper( el, buildSwiperOptions( el ) );
        } else if ( el.gblocksSwiperInstance ) {
          el.gblocksSwiperInstance.update();
        }
      } else if ( el.dataset.gblocksSwiperPrepared === '1' ) {
        destroySwiperStructure( el );
      }
    } );
  }

  function initScrollProgressBar() {
    var existing = document.querySelector( '[data-scroll-progress-bar="true"]' );
    var rootStyle = getComputedStyle( document.documentElement );
    var barColor = ( rootStyle.getPropertyValue( '--gold-strong-color' ) || '' ).trim() || 'rgb(170, 131, 83)';
    var bar = existing || document.createElement( 'div' );

    function updateProgress() {
      var doc = document.documentElement;
      var scrollTop = window.pageYOffset || doc.scrollTop || 0;
      var scrollRange = Math.max( doc.scrollHeight - window.innerHeight, 0 );
      var progress = scrollRange > 0 ? ( scrollTop / scrollRange ) * 100 : 0;
      var adminBar = document.getElementById( 'wpadminbar' );
      var topOffset = adminBar ? adminBar.offsetHeight : 0;

      bar.style.width = Math.max( 0, Math.min( progress, 100 ) ) + '%';
      bar.style.top = topOffset + 'px';
    }

    if ( ! existing ) {
      bar.setAttribute( 'data-scroll-progress-bar', 'true' );
      document.body.appendChild( bar );
    }

    bar.style.position = 'fixed';
    bar.style.top = '0px';
    bar.style.left = '0px';
    bar.style.width = '0%';
    bar.style.height = '3px';
    bar.style.background = barColor;
    bar.style.zIndex = '100000';
    bar.style.transition = 'width 0.1s';
    bar.style.pointerEvents = 'none';

    updateProgress();
    window.addEventListener( 'scroll', updateProgress, { passive: true } );
    window.addEventListener( 'resize', updateProgress );
    window.addEventListener( 'load', updateProgress );
  }

  function initAccordions() {
    function setPanelState( item, immediate ) {
      var panel = item.querySelector( ':scope > .wp-block-accordion-panel' );

      if ( ! panel ) {
        return;
      }

      var isOpen = item.classList.contains( 'is-open' );

      panel.style.overflow = 'hidden';
      panel.style.visibility = 'visible';

      if ( panel._acetAccordionHideTimer ) {
        window.clearTimeout( panel._acetAccordionHideTimer );
        panel._acetAccordionHideTimer = null;
      }

      if ( immediate ) {
        panel.style.transition = 'none';
        panel.style.maxHeight = isOpen ? panel.scrollHeight + 'px' : '0px';
        panel.style.opacity = isOpen ? '1' : '0';
        panel.style.visibility = isOpen ? 'visible' : 'hidden';
        panel.offsetHeight;
        panel.style.transition = '';
        return;
      }

      if ( isOpen ) {
        panel.style.maxHeight = panel.scrollHeight + 'px';
        panel.style.opacity = '1';
        panel.style.visibility = 'visible';

        window.setTimeout( function() {
          if ( item.classList.contains( 'is-open' ) ) {
            panel.style.maxHeight = panel.scrollHeight + 'px';
          }
        }, 380 );
      } else {
        panel.style.maxHeight = panel.scrollHeight + 'px';
        panel.style.opacity = '1';
        panel.style.visibility = 'visible';
        panel.offsetHeight;
        panel.style.maxHeight = '0px';
        panel.style.opacity = '0';

        panel._acetAccordionHideTimer = window.setTimeout( function() {
          if ( ! item.classList.contains( 'is-open' ) ) {
            panel.style.visibility = 'hidden';
          }
          panel._acetAccordionHideTimer = null;
        }, 380 );
      }
    }

    document.querySelectorAll( '.wp-block-accordion' ).forEach( function( accordion ) {
      var items = accordion.querySelectorAll( ':scope > .wp-block-accordion-item' );

      if ( ! items.length ) {
        return;
      }

      items.forEach( function( item ) {
        if ( item.dataset.acetAccordionBound === '1' ) {
          return;
        }

        setPanelState( item, true );

        var observer = new MutationObserver( function( mutations ) {
          mutations.forEach( function( mutation ) {
            if ( mutation.attributeName === 'class' ) {
              setPanelState( item, false );
            }
          } );
        } );

        observer.observe( item, { attributes: true } );

        window.addEventListener( 'resize', function() {
          if ( item.classList.contains( 'is-open' ) ) {
            setPanelState( item, true );
          }
        } );

        item.dataset.acetAccordionBound = '1';
      } );

      if ( Array.prototype.some.call( items, function( item ) { return item.classList.contains( 'is-open' ); } ) ) {
        return;
      }

      var firstItem = items[0];
      var toggle = firstItem.querySelector( '.wp-block-accordion-heading__toggle' );

      if ( toggle ) {
        toggle.click();
      }
    } );
  }

  function initReviewTextToggles() {
    var selector = '.pg-reviews .pg-rev-text';

    document.querySelectorAll( selector ).forEach( function( textEl, index ) {
      var button = textEl.nextElementSibling;
      var textId = textEl.id || ( 'pg-rev-text-' + index );

      textEl.id = textId;

      if ( ! button || ! button.classList || ! button.classList.contains( 'pg-rev-more' ) ) {
        button = document.createElement( 'button' );
        button.type = 'button';
        button.className = 'pg-rev-more';
        button.textContent = 'Р§РёС‚Р°С‚СЊ РїРѕР»РЅРѕСЃС‚СЊСЋ';
        textEl.insertAdjacentElement( 'afterend', button );
      }

      button.setAttribute( 'aria-controls', textId );
      button.setAttribute( 'aria-expanded', textEl.classList.contains( 'is-expanded' ) ? 'true' : 'false' );

      if ( button.dataset.pgRevBound !== '1' ) {
        button.addEventListener( 'click', function() {
          var isExpanded = textEl.classList.toggle( 'is-expanded' );
          button.textContent = isExpanded ? 'РЎРІРµСЂРЅСѓС‚СЊ' : 'Р§РёС‚Р°С‚СЊ РїРѕР»РЅРѕСЃС‚СЊСЋ';
          button.setAttribute( 'aria-expanded', isExpanded ? 'true' : 'false' );
        } );

        button.dataset.pgRevBound = '1';
      }

      textEl.classList.remove( 'is-expanded' );
      button.textContent = 'Р§РёС‚Р°С‚СЊ РїРѕР»РЅРѕСЃС‚СЊСЋ';
      button.setAttribute( 'aria-expanded', 'false' );

      button.hidden = textEl.scrollHeight <= textEl.clientHeight + 2;
    } );
  }

  function refreshInteractiveBlocks() {
    cleanupCarouselWrappers();
    syncSwipers();
    cleanupCarouselWrappers();
    wrapNativeRails();
    resetNativeRailInlineStyles();
    resetNativeRailScrollPosition();
  }

  function initReviewTextTogglesV2() {
    var selector = '.pg-reviews .pg-rev-text, .wp-block-group.slider-mobile .pg-rev-text, .wp-block-group.slider-all .pg-rev-text, .wp-block-group.slider-pc-2 .pg-rev-text, .wp-block-group.slider-pc-3 .pg-rev-text';
    var minToggleChars = 260;

    document.querySelectorAll( selector ).forEach( function( textEl, index ) {
      var button = textEl.nextElementSibling;
      var textId = textEl.id || ( 'pg-rev-text-' + index );
      var isExpanded = textEl.classList.contains( 'is-expanded' );
      var collapsedLabel = '\u0427\u0438\u0442\u0430\u0442\u044c \u043f\u043e\u043b\u043d\u043e\u0441\u0442\u044c\u044e';
      var expandedLabel = '\u0421\u0432\u0435\u0440\u043d\u0443\u0442\u044c';
      var plainTextLength = ( textEl.textContent || '' ).replace( /\s+/g, ' ' ).trim().length;
      var canToggle;
      var card = textEl.closest( '.card, .pg-review-card' );
      var reviewsBlock = textEl.closest( '.wp-block-group.slider-mobile, .wp-block-group.slider-all, .wp-block-group.slider-pc-2, .wp-block-group.slider-pc-3, .wp-block-group.pg-reviews' );

      textEl.id = textId;
      canToggle = plainTextLength > minToggleChars;

      if ( ! card ) {
        card = textEl.closest( '.wp-block-group' );
      }

      if ( card && card.classList && ! card.classList.contains( 'pg-reviews' ) ) {
        card.classList.add( 'pg-review-card' );
      }

      if ( reviewsBlock && reviewsBlock.classList && ! reviewsBlock.classList.contains( 'pg-reviews' ) ) {
        reviewsBlock.classList.add( 'pg-reviews' );
      }

      if ( ! canToggle ) {
        textEl.classList.remove( 'is-expanded' );
        if ( button && button.classList && button.classList.contains( 'pg-rev-more' ) ) {
          button.remove();
        }
        return;
      }

      if ( ! button || ! button.classList || ! button.classList.contains( 'pg-rev-more' ) ) {
        button = document.createElement( 'a' );
        button.href = '#';
        button.setAttribute( 'role', 'button' );
        button.className = 'pg-rev-more';
        button.textContent = collapsedLabel;
        textEl.insertAdjacentElement( 'afterend', button );
      } else if ( button.tagName && button.tagName.toLowerCase() === 'button' ) {
        var linkButton = document.createElement( 'a' );

        linkButton.href = '#';
        linkButton.setAttribute( 'role', 'button' );
        linkButton.className = button.className;
        linkButton.textContent = button.textContent || collapsedLabel;
        button.replaceWith( linkButton );
        button = linkButton;
      }

      button.setAttribute( 'aria-controls', textId );
      button.setAttribute( 'aria-expanded', isExpanded ? 'true' : 'false' );
      button.textContent = isExpanded ? expandedLabel : collapsedLabel;
      button.hidden = false;
      button.removeAttribute( 'hidden' );

      if ( button.dataset.pgRevBoundV2 !== '1' ) {
        button.addEventListener( 'click', function( event ) {
          event.preventDefault();
          var expanded = textEl.classList.toggle( 'is-expanded' );

          button.setAttribute( 'aria-expanded', expanded ? 'true' : 'false' );
          button.textContent = expanded ? expandedLabel : collapsedLabel;
          button.hidden = false;
          button.removeAttribute( 'hidden' );
        } );

        button.dataset.pgRevBoundV2 = '1';
      }
    } );
  }

  function initSmartToc() {
    var desktopToc = document.querySelector( '.single-post .blog-layout__toc' );
    var mobileToc = document.querySelector( '.single-post .blog-layout__toc-mobile' );
    var desktopSelect = desktopToc ? desktopToc.querySelector( '.blog-toc-select' ) : null;
    var mobileSelect = mobileToc ? mobileToc.querySelector( '.blog-toc-select' ) : null;
    var desktopLinks = desktopToc ? Array.prototype.slice.call( desktopToc.querySelectorAll( '.blog-toc a[href^="#"]' ) ) : [];
    var mobileLinks = mobileToc ? Array.prototype.slice.call( mobileToc.querySelectorAll( '.blog-toc a[href^="#"]' ) ) : [];
    var ids = [];
    var sections = [];
    var ticking = false;
    var desktopCompactState = null;

    if ( ! desktopToc && ! mobileToc ) {
      return;
    }

    desktopLinks.forEach( function( link ) {
      var href = link.getAttribute( 'href' ) || '';
      var id = href.replace( /^#/, '' );

      if ( id && ids.indexOf( id ) === -1 ) {
        ids.push( id );
      }
    } );

    [ desktopSelect, mobileSelect ].forEach( function( select ) {
      if ( ! select ) {
        return;
      }

      Array.prototype.forEach.call( select.options, function( option ) {
        if ( option.value && ids.indexOf( option.value ) === -1 ) {
          ids.push( option.value );
        }
      } );
    } );

    sections = ids.map( function( id ) {
      return document.getElementById( id );
    } ).filter( Boolean );

    function setMobileStickyTopOnce() {
      var header = document.querySelector( '.site-header' );
      var top = 8;

      if ( ! mobileToc ) {
        return;
      }

      if ( header ) {
        top = Math.ceil( header.getBoundingClientRect().height ) + 8;
      }

      if ( document.body.classList.contains( 'admin-bar' ) ) {
        top += window.innerWidth <= 782 ? 46 : 32;
      }

      mobileToc.style.setProperty( '--toc-mobile-sticky-top', top + 'px' );
    }

    function setActiveId( id ) {
      [ desktopLinks, mobileLinks ].forEach( function( links ) {
        links.forEach( function( link ) {
          var href = ( link.getAttribute( 'href' ) || '' ).replace( /^#/, '' );
          link.classList.toggle( 'is-active', !! id && href === id );
        } );
      } );

      [ desktopSelect, mobileSelect ].forEach( function( select ) {
        if ( ! select ) {
          return;
        }

        select.value = id || '';
      } );
    }

    function smoothScrollToSection( id ) {
      var target = id ? document.getElementById( id ) : null;
      var offset = 0;
      var header = document.querySelector( '.site-header' );
      var stickyToc = window.innerWidth > 1024 ? desktopToc : mobileToc;

      if ( ! target ) {
        return;
      }

      if ( header ) {
        offset += Math.ceil( header.getBoundingClientRect().height );
      }

      if ( stickyToc ) {
        offset += Math.ceil( stickyToc.getBoundingClientRect().height ) + 10;
      } else {
        offset += 12;
      }

      window.scrollTo( {
        top: Math.max( target.getBoundingClientRect().top + window.pageYOffset - offset, 0 ),
        behavior: 'smooth'
      } );
    }

    function detectActiveId() {
      var offset = 180;
      var probe = ( window.pageYOffset || 0 ) + offset;
      var activeId = '';

      sections.forEach( function( section ) {
        if ( section.offsetTop <= probe ) {
          activeId = section.id;
        }
      } );

      return activeId;
    }

    function updateCompactState() {
      var triggerH2 = null;
      var triggerH2Top = 0;
      var h2List = [];
      var desktopStickyTop = 0;
      var desktopCompact = false;
      var compactEnterOffset = 8;
      var compactExitOffset = 28;

      h2List = Array.prototype.slice.call( document.querySelectorAll( '.single-post .entry-content h2[id], .single-post .entry-content h2' ) );
      triggerH2 = h2List.length > 1 ? h2List[1] : h2List[0];

      if ( ! triggerH2 ) {
        if ( desktopToc ) {
          desktopToc.classList.remove( 'is-compact' );
        }
        if ( mobileToc ) {
          mobileToc.classList.remove( 'is-compact' );
        }
        return;
      }

      triggerH2Top = triggerH2.getBoundingClientRect().top;

      if ( window.innerWidth > 1024 ) {
        if ( desktopToc ) {
          desktopStickyTop = parseFloat( window.getComputedStyle( desktopToc ).top ) || 0;
          if ( desktopCompactState === null ) {
            desktopCompactState = triggerH2Top <= ( desktopStickyTop - compactEnterOffset );
          } else if ( desktopCompactState ) {
            desktopCompactState = triggerH2Top <= ( desktopStickyTop + compactExitOffset );
          } else {
            desktopCompactState = triggerH2Top <= ( desktopStickyTop - compactEnterOffset );
          }
          desktopCompact = !! desktopCompactState;
          desktopToc.classList.toggle( 'is-compact', desktopCompact );
        }
        if ( mobileToc ) {
          mobileToc.classList.remove( 'is-compact' );
        }
      } else {
        desktopCompactState = null;
        if ( desktopToc ) {
          desktopToc.classList.remove( 'is-compact' );
        }
        if ( mobileToc ) {
          mobileToc.classList.remove( 'is-compact' );
        }
      }
    }

    function updateTocUi() {
      setActiveId( detectActiveId() );
      updateCompactState();
      ticking = false;
    }

    function onScroll() {
      if ( ticking ) {
        return;
      }

      ticking = true;
      window.requestAnimationFrame( updateTocUi );
    }

    [ desktopSelect, mobileSelect ].forEach( function( select ) {
      if ( ! select || select.dataset.tocBound === '1' ) {
        return;
      }

      select.addEventListener( 'change', function() {
        if ( select.value ) {
          setActiveId( select.value );
          smoothScrollToSection( select.value );
          if ( window.history && typeof window.history.replaceState === 'function' ) {
            window.history.replaceState( null, '', '#' + select.value );
          }
        }
      } );

      select.dataset.tocBound = '1';
    } );

    [ desktopLinks, mobileLinks ].forEach( function( links ) {
      links.forEach( function( link ) {
        if ( link.dataset.tocBound === '1' ) {
          return;
        }

        link.addEventListener( 'click', function( event ) {
          var id = ( link.getAttribute( 'href' ) || '' ).replace( /^#/, '' );

          if ( ! id ) {
            return;
          }

          event.preventDefault();
          setActiveId( id );
          smoothScrollToSection( id );

          if ( window.history && typeof window.history.replaceState === 'function' ) {
            window.history.replaceState( null, '', '#' + id );
          }
        } );

        link.dataset.tocBound = '1';
      } );
    } );

    setMobileStickyTopOnce();
    updateTocUi();

    window.addEventListener( 'scroll', onScroll, { passive: true } );
    window.addEventListener( 'resize', function() {
      setMobileStickyTopOnce();
      updateTocUi();
    } );
    window.addEventListener( 'load', function() {
      setMobileStickyTopOnce();
      updateTocUi();
    } );
  }

  function initDetailsAccordion() {
    var detailsBlocks = document.querySelectorAll( '#primary .entry-content details.wp-block-details' );
    var modal = document.querySelector( '.pg-details-modal' );

    function ensureModal() {
      if ( modal ) {
        return modal;
      }

      modal = document.createElement( 'div' );
      modal.className = 'pg-details-modal';
      modal.innerHTML =
        '<div class="pg-details-modal__backdrop" data-pg-details-close></div>' +
        '<div class="pg-details-modal__dialog" role="dialog" aria-modal="true" aria-labelledby="pg-details-modal-title">' +
          '<button type="button" class="pg-details-modal__close" aria-label="Закрыть" data-pg-details-close>×</button>' +
          '<h3 id="pg-details-modal-title" class="pg-details-modal__title"></h3>' +
          '<div class="pg-details-modal__content"></div>' +
        '</div>';

      document.body.appendChild( modal );

      modal.addEventListener( 'click', function( event ) {
        if ( event.target && event.target.hasAttribute( 'data-pg-details-close' ) ) {
          modal.classList.remove( 'is-open' );
        }
      } );

      document.addEventListener( 'keydown', function( event ) {
        if ( event.key === 'Escape' && modal.classList.contains( 'is-open' ) ) {
          modal.classList.remove( 'is-open' );
        }
      } );

      return modal;
    }

    detailsBlocks.forEach( function( detailsEl ) {
      var summary = detailsEl.querySelector( ':scope > summary' );
      var content = detailsEl.querySelector( ':scope > .pg-details-content' );
      var bodyNodes;
      var helpButton;

      if ( ! summary ) {
        return;
      }

      if ( ! content ) {
        content = document.createElement( 'div' );
        content.className = 'pg-details-content';
        bodyNodes = Array.prototype.slice.call( detailsEl.children ).filter( function( child ) {
          return child !== summary;
        } );
        bodyNodes.forEach( function( node ) {
          content.appendChild( node );
        } );
        detailsEl.appendChild( content );
      }

      detailsEl.open = false;

      helpButton = summary.querySelector( '.pg-details-help' );
      if ( ! helpButton ) {
        helpButton = document.createElement( 'button' );
        helpButton.type = 'button';
        helpButton.className = 'pg-details-help';
        helpButton.setAttribute( 'aria-label', 'Подробнее' );
        helpButton.textContent = '?';
        summary.appendChild( helpButton );
      }

      if ( helpButton.dataset.pgHelpBound !== '1' ) {
        function openDetailsModal() {
          var modalEl = ensureModal();
          var modalTitle = modalEl.querySelector( '.pg-details-modal__title' );
          var modalContent = modalEl.querySelector( '.pg-details-modal__content' );

          if ( modalTitle ) {
            modalTitle.textContent = summary.textContent ? summary.textContent.trim().replace(/\?$/, '').trim() : 'Подробнее';
          }

          if ( modalContent ) {
            modalContent.innerHTML = content ? content.innerHTML : '';
          }

          modalEl.classList.remove( 'is-open' );
          window.requestAnimationFrame( function() {
            window.requestAnimationFrame( function() {
              modalEl.classList.add( 'is-open' );
            } );
          } );
        }

        helpButton.addEventListener( 'click', function( event ) {
          event.preventDefault();
          event.stopPropagation();
          openDetailsModal();
        } );

        helpButton.dataset.pgHelpBound = '1';
      }

      if ( detailsEl.dataset.pgDetailsBound === '1' ) {
        return;
      }

      summary.addEventListener( 'click', function( event ) {
        event.preventDefault();
      } );

      detailsEl.dataset.pgDetailsBound = '1';
    } );
  }
function init() {
    markLargeGridsForScroll();
    initAccordions();
    initReviewTextTogglesV2();
    initScrollProgressBar();
    initSmartToc();
    initDetailsAccordion();
    refreshInteractiveBlocks();
    window.addEventListener( 'resize', refreshInteractiveBlocks );
    window.addEventListener( 'resize', initReviewTextTogglesV2 );
    window.addEventListener( 'resize', initDetailsAccordion );
  }

  if ( document.readyState === 'loading' ) {
    document.addEventListener( 'DOMContentLoaded', init );
  } else {
    init();
  }
}() );

