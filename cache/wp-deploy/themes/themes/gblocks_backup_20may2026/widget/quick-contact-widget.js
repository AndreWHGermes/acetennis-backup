(function () {
  if (window.AceQuickContactWidgetLoaded) {
    return;
  }

  window.AceQuickContactWidgetLoaded = true;

  function ensureMapScript(apiKey, callback) {
    if (!apiKey) {
      callback(false);
      return;
    }

    if (window.ymaps) {
      callback(true);
      return;
    }

    var existing = document.querySelector('script[data-qc-widget-map]');
    if (existing) {
      existing.addEventListener('load', function () {
        callback(true);
      }, { once: true });
      existing.addEventListener('error', function () {
        callback(false);
      }, { once: true });
      return;
    }

    var script = document.createElement('script');
    script.src = 'https://api-maps.yandex.ru/2.1/?lang=ru_RU&apikey=' + encodeURIComponent(apiKey);
    script.async = true;
    script.setAttribute('data-qc-widget-map', '1');
    script.addEventListener('load', function () {
      callback(true);
    }, { once: true });
    script.addEventListener('error', function () {
      callback(false);
    }, { once: true });
    document.head.appendChild(script);
  }

  function bindWidget(root) {
    var fab = root.querySelector('.qc-widget__fab');
    var panel = root.querySelector('.qc-widget__panel');
    var overlay = root.querySelector('.qc-widget__overlay');
    var close = root.querySelector('.qc-widget__close');
    var content = root.querySelector('.qc-widget__content');
    var branchSelect = root.querySelector('#qc-widget-branch');
    var addressNode = root.querySelector('#qc-widget-address');
    var mapNode = root.querySelector('#qc-widget-map');
    var mapTrigger = root.querySelector('#qc-widget-map-trigger');
    var phoneNode = root.querySelector('#qc-widget-phone');
    var phoneTextNode = root.querySelector('#qc-widget-phone-text');
    var whatsappNode = root.querySelector('#qc-widget-whatsapp');
    var telegramNode = root.querySelector('#qc-widget-telegram');
    var vkNode = root.querySelector('#qc-widget-vk');
    var maxNode = root.querySelector('#qc-widget-max');
    var locationField = root.querySelector('input[name="location"]');
    var focusables = root.querySelectorAll('.qc-widget__close, .qc-widget__select, .qc-widget__branch-map-link, .qc-widget__icon-link, .qc-widget__input, .qc-widget__submit');
    var branchData = {};
    var activeBranch = root.getAttribute('data-default-branch') || 'hasanskaya';
    var yandexMapsApiKey = root.getAttribute('data-yandex-maps-key') || '';
    var mapInstance = null;
    var placemarks = {};
    var mapReady = false;
    var mapRequested = false;

    try {
      branchData = JSON.parse(root.getAttribute('data-branches') || '{}');
    } catch (error) {
      branchData = {};
    }

    function setInteractiveState(isOpen) {
      var index;

      if ('inert' in content) {
        content.inert = !isOpen;
      }

      for (index = 0; index < focusables.length; index += 1) {
        focusables[index].tabIndex = isOpen ? 0 : -1;
      }
    }

    function tuneCf7Layout() {
      var forms = root.querySelectorAll('.qc-widget__cf7 form');
      var formIndex;

      for (formIndex = 0; formIndex < forms.length; formIndex += 1) {
        var form = forms[formIndex];
        var firstGroup = form.querySelector('.form-group:first-of-type');

        if (!firstGroup) {
          continue;
        }

        var phoneWrap = firstGroup.querySelector('.wpcf7-form-control-wrap[data-name="tel-number"]');
        var phoneInput = phoneWrap ? phoneWrap.querySelector('input') : null;
        var hiddenLocation = firstGroup.querySelector('.wpcf7-hidden');
        var submitButton = firstGroup.querySelector('.wpcf7-submit');
        var spinner = firstGroup.querySelector('.wpcf7-spinner');

        firstGroup.style.display = 'grid';
        firstGroup.style.gridTemplateColumns = 'minmax(0, 3fr) minmax(132px, 2fr)';
        firstGroup.style.alignItems = 'stretch';
        firstGroup.style.gap = '8px';

        if (phoneWrap) {
          phoneWrap.style.display = 'block';
          phoneWrap.style.gridColumn = '1';
          phoneWrap.style.width = '100%';
          phoneWrap.style.minWidth = '0';
          phoneWrap.style.margin = '0';
        }

        if (phoneInput) {
          phoneInput.style.width = '100%';
          phoneInput.style.margin = '0';
        }

        if (submitButton) {
          submitButton.style.display = 'block';
          submitButton.style.gridColumn = '2';
          submitButton.style.width = '100%';
          submitButton.style.maxWidth = 'none';
          submitButton.style.minWidth = '0';
          submitButton.style.margin = '0';
          submitButton.style.alignSelf = 'stretch';
        }

        if (hiddenLocation) {
          hiddenLocation.style.display = 'none';
        }

        if (spinner) {
          spinner.style.display = 'none';
        }
      }
    }

    function markMapUnavailable() {
      if (!mapNode || mapNode.hasAttribute('data-map-fallback')) {
        return;
      }

      mapNode.classList.add('is-loaded');
      mapNode.classList.add('is-unavailable');
      mapNode.setAttribute('data-map-fallback', '1');
      mapNode.innerHTML = 'Карта временно недоступна. Адрес можно открыть через кнопку рядом с выбором филиала.';
    }

    function applyBranch(branchKey) {
      var branch = branchData[branchKey];
      var key;

      if (!branch) {
        return;
      }

      activeBranch = branchKey;

      if (branchSelect) {
        branchSelect.value = branchKey;
      }

      if (addressNode) {
        addressNode.href = branch.mapHref;
      }

      if (whatsappNode) {
        whatsappNode.href = branch.whatsappHref;
      }
      if (telegramNode) {
        telegramNode.href = branch.telegramHref;
      }
      if (vkNode) {
        vkNode.href = branch.vkHref;
      }
      if (maxNode) {
        maxNode.href = branch.maxHref;
      }
      if (phoneNode) {
        phoneNode.href = branch.phoneHref;
      }
      if (phoneTextNode) {
        phoneTextNode.href = branch.phoneHref;
        phoneTextNode.textContent = branch.phoneLabel;
      }
      if (locationField) {
        locationField.value = branch.label;
      }

      for (key in placemarks) {
        if (Object.prototype.hasOwnProperty.call(placemarks, key)) {
          placemarks[key].options.set('iconColor', key === branchKey ? '#68b435' : '#1d3454');
        }
      }

      if (mapInstance) {
        if (mapInstance.balloon) {
          mapInstance.balloon.close();
        }

        mapInstance.panTo(branch.coords, {
          delay: 0,
          duration: 240
        });
      }
    }

    function initMap() {
      if (mapReady || !window.ymaps || !branchData[activeBranch] || !mapNode) {
        return;
      }

      window.ymaps.ready(function () {
        if (mapReady) {
          return;
        }

        var map = new window.ymaps.Map(mapNode, {
          center: branchData[activeBranch].coords,
          zoom: 10,
          controls: window.innerWidth >= 768 ? ['zoomControl'] : []
        }, {
          suppressMapOpenBlock: true
        });
        var key;

        mapReady = true;
        mapInstance = map;
        mapNode.classList.add('is-loaded');
        map.behaviors.disable('scrollZoom');

        if (window.innerWidth >= 768 && map.controls && map.controls.get('zoomControl')) {
          map.controls.get('zoomControl').options.set({
            size: 'small',
            position: {
              right: 12,
              top: 12
            }
          });
        }

        for (key in branchData) {
          if (Object.prototype.hasOwnProperty.call(branchData, key)) {
            (function (branchKey) {
              var branch = branchData[branchKey];
              var placemark = new window.ymaps.Placemark(
                branch.coords,
                {
                  hintContent: branch.label
                },
                {
                  preset: 'islands#circleDotIcon',
                  iconColor: branchKey === activeBranch ? '#68b435' : '#1d3454',
                  hasBalloon: false,
                  hideIconOnBalloonOpen: false,
                  openEmptyBalloon: false
                }
              );

              placemark.events.add('click', function () {
                applyBranch(branchKey);
              });

              placemarks[branchKey] = placemark;
              map.geoObjects.add(placemark);
            }(key));
          }
        }

        map.setBounds(map.geoObjects.getBounds(), {
          checkZoomRange: true,
          zoomMargin: [26, 56, 26, 26]
        });

        applyBranch(activeBranch);
      });
    }

    function requestMap() {
      if (mapRequested) {
        return;
      }

      mapRequested = true;
      ensureMapScript(yandexMapsApiKey, function (loaded) {
        if (loaded) {
          initMap();
        } else {
          markMapUnavailable();
        }
      });
    }

    function openWidget() {
      root.classList.add('is-open');
      fab.setAttribute('aria-expanded', 'true');
      panel.setAttribute('aria-hidden', 'false');
      setInteractiveState(true);
      tuneCf7Layout();
    }

    function closeWidget() {
      if (document.activeElement && panel.contains(document.activeElement)) {
        document.activeElement.blur();
      }

      root.classList.remove('is-open');
      fab.setAttribute('aria-expanded', 'false');
      panel.setAttribute('aria-hidden', 'true');
      setInteractiveState(false);
    }

    fab.addEventListener('click', openWidget);

    if (close) {
      close.addEventListener('click', function (event) {
        event.stopPropagation();
        closeWidget();
      });
    }

    if (overlay) {
      overlay.addEventListener('click', closeWidget);
    }

    if (branchSelect) {
      branchSelect.addEventListener('change', function () {
        applyBranch(branchSelect.value);
      });
    }

    if (mapTrigger) {
      mapTrigger.addEventListener('click', requestMap);
      mapTrigger.addEventListener('keydown', function (event) {
        if (event.key === 'Enter' || event.key === ' ') {
          event.preventDefault();
          requestMap();
        }
      });
    }

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && root.classList.contains('is-open')) {
        closeWidget();
      }
    });

    applyBranch(activeBranch);
    setInteractiveState(false);
    tuneCf7Layout();
  }

  function init() {
    var widgets = document.querySelectorAll('.qc-widget');
    var index;

    for (index = 0; index < widgets.length; index += 1) {
      if (!widgets[index].hasAttribute('data-widget-bound')) {
        widgets[index].setAttribute('data-widget-bound', '1');
        bindWidget(widgets[index]);
      }
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
}());
