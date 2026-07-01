(function () {
  function syncHeaderOffset() {
    var masthead = document.getElementById('masthead');

    if (!masthead) {
      return;
    }

    document.documentElement.style.setProperty('--site-header-height', masthead.offsetHeight + 'px');
  }

  function getDirectChildBySelectors(parent, selectors) {
    var childNodes = parent.children || [];
    var selectorList = selectors.split(',').map(function (selector) {
      return selector.trim();
    });

    for (var i = 0; i < childNodes.length; i += 1) {
      var child = childNodes[i];

      for (var j = 0; j < selectorList.length; j += 1) {
        if (child.matches && child.matches(selectorList[j])) {
          return child;
        }
      }
    }

    return null;
  }

  function createPanel(menuList) {
    var panel = document.createElement('aside');
    panel.className = 'off-canvas-menu';
    panel.setAttribute('aria-hidden', 'true');

    var nav = document.createElement('nav');
    nav.className = 'off-canvas-menu__nav';
    nav.appendChild(menuList.cloneNode(true));
    panel.appendChild(nav);
    document.body.appendChild(panel);
    return panel;
  }

  function createBackdrop() {
    var backdrop = document.createElement('div');
    backdrop.className = 'off-canvas-backdrop';
    backdrop.setAttribute('aria-hidden', 'true');
    document.body.appendChild(backdrop);
    return backdrop;
  }

  function setupAccordion(panel) {
    var itemsWithChildren = panel.querySelectorAll('.menu-item-has-children, .page_item_has_children');
    var activeClasses = [
      'current-menu-item',
      'current-menu-parent',
      'current-menu-ancestor',
      'current_page_item',
      'current_page_parent',
      'current_page_ancestor'
    ];

    if (!itemsWithChildren.length) {
      return;
    }

    function isActiveItem(item) {
      return activeClasses.some(function (className) {
        return item.classList.contains(className);
      });
    }

    function hasActiveDescendant(item) {
      return !!item.querySelector('.current-menu-item, .current-menu-parent, .current-menu-ancestor, .current_page_item, .current_page_parent, .current_page_ancestor');
    }

    function setSubmenuState(item, expanded, immediate) {
      var submenu = getDirectChildBySelectors(item, '.sub-menu, .children');
      var toggle = getDirectChildBySelectors(item, '.off-canvas-menu__submenu-toggle');

      if (!submenu) {
        return;
      }

      submenu.setAttribute('aria-hidden', expanded ? 'false' : 'true');

      if (toggle) {
        toggle.setAttribute('aria-expanded', expanded ? 'true' : 'false');
        toggle.setAttribute('aria-label', expanded ? 'Свернуть подменю' : 'Раскрыть подменю');
      }

      if (expanded) {
        item.classList.add('is-open');
        submenu.style.visibility = 'visible';

        if (immediate) {
          submenu.style.maxHeight = 'none';
          submenu.style.opacity = '1';
          return;
        }

        if (!submenu.style.maxHeight || submenu.style.maxHeight === 'none') {
          submenu.style.maxHeight = '0px';
        }

        requestAnimationFrame(function () {
          submenu.style.maxHeight = submenu.scrollHeight + 'px';
          submenu.style.opacity = '1';
        });

        return;
      }

      item.classList.remove('is-open');

      if (immediate) {
        submenu.style.maxHeight = '0px';
        submenu.style.opacity = '0';
        submenu.style.visibility = 'hidden';
        return;
      }

      if (!submenu.style.maxHeight || submenu.style.maxHeight === 'none') {
        submenu.style.maxHeight = submenu.scrollHeight + 'px';
      }

      submenu.offsetHeight;
      submenu.style.maxHeight = '0px';
      submenu.style.opacity = '0';

      window.setTimeout(function () {
        if (!item.classList.contains('is-open')) {
          submenu.style.visibility = 'hidden';
        }
      }, 320);
    }

    function collapseItem(item, immediate) {
      var submenu = getDirectChildBySelectors(item, '.sub-menu, .children');

      if (submenu) {
        Array.prototype.forEach.call(
          submenu.querySelectorAll('.menu-item-has-children.is-open, .page_item_has_children.is-open'),
          function (childItem) {
            setSubmenuState(childItem, false, true);
          }
        );
      }

      setSubmenuState(item, false, immediate);
    }

    function closeSiblingItems(item) {
      var parentList = item.parentElement;

      if (!parentList) {
        return;
      }

      Array.prototype.forEach.call(parentList.children, function (sibling) {
        if (sibling !== item && sibling.matches && sibling.matches('.menu-item-has-children, .page_item_has_children')) {
          collapseItem(sibling, false);
        }
      });
    }

    function expandItem(item, immediate) {
      closeSiblingItems(item);
      setSubmenuState(item, true, immediate);
    }

    itemsWithChildren.forEach(function (item, index) {
      var link = getDirectChildBySelectors(item, 'a');
      var submenu = getDirectChildBySelectors(item, '.sub-menu, .children');

      if (!link || !submenu) {
        return;
      }

      item.classList.add('off-canvas-menu__item--has-children');

      var submenuId = submenu.id || ('off-canvas-submenu-' + index);
      submenu.id = submenuId;
      submenu.setAttribute('aria-hidden', 'true');
      submenu.style.maxHeight = '0px';
      submenu.style.opacity = '0';
      submenu.style.visibility = 'hidden';

      submenu.addEventListener('transitionend', function (event) {
        if (event.propertyName !== 'max-height') {
          return;
        }

        if (item.classList.contains('is-open')) {
          submenu.style.maxHeight = 'none';
        }
      });

      var toggle = document.createElement('button');
      toggle.type = 'button';
      toggle.className = 'off-canvas-menu__submenu-toggle';
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-controls', submenuId);
      toggle.setAttribute('aria-label', 'Раскрыть подменю');
      toggle.innerHTML = '<span class="off-canvas-menu__submenu-toggle-icon" aria-hidden="true"></span>';

      item.insertBefore(toggle, submenu);

      toggle.addEventListener('click', function (event) {
        event.preventDefault();
        event.stopPropagation();

        if (item.classList.contains('is-open')) {
          collapseItem(item, false);
        } else {
          expandItem(item, false);
        }
      });
    });

    itemsWithChildren.forEach(function (item) {
      collapseItem(item, true);
    });

    itemsWithChildren.forEach(function (item) {
      if (isActiveItem(item) || hasActiveDescendant(item)) {
        expandItem(item, true);
      }
    });
  }

  function initOffCanvas() {
    var toggle = document.querySelector('#site-navigation .menu-toggle');
    var menuList = document.querySelector('#site-navigation #primary-menu') || document.querySelector('#site-navigation .menu');
    var page = document.getElementById('page');

    if (!toggle || !menuList || !page) {
      return;
    }

    var panel = createPanel(menuList);
    var backdrop = createBackdrop();
    setupAccordion(panel);

    function openMenu() {
      syncHeaderOffset();
      document.body.classList.add('off-canvas-open');
      panel.setAttribute('aria-hidden', 'false');
      toggle.setAttribute('aria-expanded', 'true');
      toggle.setAttribute('aria-label', 'Закрыть меню');
    }

    function closeMenu() {
      document.body.classList.remove('off-canvas-open');
      panel.setAttribute('aria-hidden', 'true');
      toggle.setAttribute('aria-expanded', 'false');
      toggle.setAttribute('aria-label', 'Открыть меню');
    }

    toggle.addEventListener(
      'click',
      function (event) {
        event.preventDefault();
        event.stopPropagation();

        if (event.stopImmediatePropagation) {
          event.stopImmediatePropagation();
        }

        if (document.body.classList.contains('off-canvas-open')) {
          closeMenu();
        } else {
          openMenu();
        }
      },
      true
    );

    backdrop.addEventListener('click', function () {
      closeMenu();
    });

    panel.addEventListener('click', function (event) {
      if (event.target === panel) {
        closeMenu();
        return;
      }

      event.stopPropagation();
    });

    panel.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        closeMenu();
      });
    });

    document.querySelectorAll('#site-navigation .menu-toggle').forEach(function (btn) {
      btn.setAttribute('aria-label', 'Открыть меню');
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && document.body.classList.contains('off-canvas-open')) {
        closeMenu();
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      syncHeaderOffset();
      initOffCanvas();
    });
  } else {
    syncHeaderOffset();
    initOffCanvas();
  }
})();
