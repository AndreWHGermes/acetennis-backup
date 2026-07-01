(function () {
  var STORAGE_KEY = 'acePromoStackState';
  var PROMOS = [
    {
      id: 'lessons',
      title: 'Бесплатные уроки',
      text: 'Мини-разборы, советы по технике и полезные материалы для новичков.',
      actionLabel: 'Перейти',
      href: 'https://t.me/KapitonoviTennis',
      icon: '🎓'
    },
    {
      id: 'sales',
      title: 'Акции',
      text: 'Скидки, спецпредложения и выгодные форматы занятий для взрослых и детей.',
      actionLabel: 'Подробнее',
      href: '/aktsii-i-skidki-na-zanyatiya-bolshim-tennisom/',
      icon: '％'
    }
  ];

  function loadState() {
    try {
      return JSON.parse(window.localStorage.getItem(STORAGE_KEY) || '{}');
    } catch (error) {
      return {};
    }
  }

  function saveState(state) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (error) {
      return;
    }
  }

  function createStyles() {
    var style = document.createElement('style');
    style.textContent =
      '.promo-stack{position:absolute;z-index:12}' +
      '.promo-stack,.promo-stack *,.promo-stack *::before,.promo-stack *::after{box-sizing:border-box}' +
      '.promo-stack__dock{display:flex;align-items:flex-start;gap:10px}' +
      '.promo-stack__icon,.promo-stack__icon:hover,.promo-stack__icon:focus,.promo-stack__icon:active{width:40px;height:40px;padding:0;border:1px solid rgba(166,183,208,.42);border-radius:12px;background:rgba(255,255,255,.96) !important;box-shadow:0 10px 24px rgba(29,52,84,.12) !important;display:grid;place-items:center;font-size:18px;line-height:1;color:#000000 !important;cursor:pointer;outline:none}' +
      '.promo-stack__icon:hover,.promo-stack__icon:focus{transform:translateY(-1px);box-shadow:0 12px 26px rgba(29,52,84,.16) !important}' +
      '.promo-stack__layers{position:absolute;left:0;top:48px;width:min(312px,calc(100vw - 28px));pointer-events:none}' +
      '.promo-stack__card{position:absolute;left:0;right:0;padding:14px 14px 12px;border-radius:22px;background:rgba(255,255,255,.97);border:1px solid rgba(184,198,221,.42);box-shadow:0 18px 34px rgba(29,52,84,.14);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);opacity:0;transform:translateY(-6px) scale(.98);transition:opacity .22s ease,transform .26s ease,box-shadow .22s ease;pointer-events:none}' +
      '.promo-stack__card.is-open{opacity:1;transform:translateY(0) scale(1);pointer-events:auto}' +
      '.promo-stack__card[data-index="0"]{z-index:2}' +
      '.promo-stack__card[data-index="1"]{z-index:1;transform-origin:top left;left:14px;top:18px}' +
      '.promo-stack__card[data-index="1"].is-open{transform:translateY(0) scale(1)}' +
      '.promo-stack__card-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:8px}' +
      '.promo-stack__title{margin:0;font-family:"Manrope",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:14px;font-weight:800;line-height:1.2;color:#1d3454}' +
      '.promo-stack__close{width:28px;height:28px;flex:0 0 28px;padding:0;border:0;border-radius:999px;background:rgba(29,52,84,.14);color:#111827;font-size:18px;line-height:1;cursor:pointer}' +
      '.promo-stack__text{margin:0;color:#61748e;font-size:12px;line-height:1.55}' +
      '.promo-stack__actions{display:flex;gap:8px;margin-top:12px}' +
      '.promo-stack__action,.promo-stack__dismiss{flex:1 1 auto;display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:10px 12px;border-radius:16px;text-decoration:none !important;font-family:"Manrope",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:13px;font-weight:800;line-height:1.2;border:1px solid transparent;box-shadow:none !important;outline:none;transition:background-color .18s ease,border-color .18s ease,color .18s ease,transform .18s ease}' +
      '.promo-stack__action,.promo-stack__action:hover,.promo-stack__action:focus,.promo-stack__action:active{background:rgba(104,180,53,.14) !important;border-color:rgba(104,180,53,.24) !important;color:#1d3454 !important}' +
      '.promo-stack__dismiss,.promo-stack__dismiss:hover,.promo-stack__dismiss:focus,.promo-stack__dismiss:active{background:#eef3f8 !important;border-color:rgba(157,180,210,.42) !important;color:#61748e !important;cursor:pointer}' +
      '.promo-stack__action:hover,.promo-stack__dismiss:hover{transform:translateY(-1px)}' +
      '.promo-stack__icon.is-hidden{opacity:1}' +
      '.site-header{position:relative}' +
      '.site-header__inner{position:relative}' +
      '.site-header__inner .promo-stack{left:14px;top:calc(100% - 10px)}' +
      '@media (max-width:1024px){' +
        '.site-header__inner{grid-template-columns:auto minmax(0,1fr) auto;align-items:center}' +
        '.site-header__inner .promo-stack{left:155px;right:auto;top:16px}' +
        '.promo-stack__layers{left:0;right:auto;top:52px;width:min(296px,calc(100vw - 28px))}' +
        '.promo-stack__card[data-index="1"]{left:14px;right:auto;top:16px}' +
      '}' +
      '@media (max-width:767px){' +
        '.site-header__inner .promo-stack{left:140px;right:auto;top:16px}' +
        '.promo-stack__dock{gap:8px}' +
        '.promo-stack__icon{border-radius:10px;font-size:17px}' +
        '.promo-stack__layers{left:-138px;right:auto;top:46px;width:min(272px,calc(100vw - 28px))}' +
        '.promo-stack__card[data-index="1"]{left:10px;right:auto;top:14px}' +
        '.promo-stack__card{padding:13px 12px 11px;border-radius:20px}' +
        '.promo-stack__action,.promo-stack__dismiss{min-height:40px;font-size:12px}' +
      '}';
    document.head.appendChild(style);
  }

  function createMarkup(state) {
    var root = document.createElement('div');
    var dockHtml = PROMOS.map(function (promo, index) {
      return '<button class="promo-stack__icon' + (state[promo.id] === false ? ' is-hidden' : '') + '" type="button" data-promo-toggle="' + promo.id + '" aria-expanded="' + (state[promo.id] === false ? 'false' : 'true') + '" aria-label="' + promo.title + '">' + promo.icon + '</button>';
    }).join('');
    var cardsHtml = PROMOS.map(function (promo, index) {
      var isOpen = state[promo.id] !== false;
      return '' +
        '<section class="promo-stack__card' + (isOpen ? ' is-open' : '') + '" data-promo-card="' + promo.id + '" data-index="' + index + '">' +
          '<div class="promo-stack__card-head">' +
            '<h3 class="promo-stack__title">' + promo.title + '</h3>' +
            '<button class="promo-stack__close" type="button" data-promo-close="' + promo.id + '" aria-label="Свернуть">×</button>' +
          '</div>' +
          '<p class="promo-stack__text">' + promo.text + '</p>' +
          '<div class="promo-stack__actions">' +
            '<a class="promo-stack__action" data-promo-action="' + promo.id + '" href="' + promo.href + '"' + (/^https?:/i.test(promo.href) ? ' target="_blank" rel="noopener"' : '') + '>' + promo.actionLabel + '</a>' +
            '<button class="promo-stack__dismiss" type="button" data-promo-dismiss="' + promo.id + '">Скрыть</button>' +
          '</div>' +
        '</section>';
    }).join('');

    root.className = 'promo-stack';
    root.innerHTML =
      '<div class="promo-stack__dock">' + dockHtml + '</div>' +
      '<div class="promo-stack__layers">' + cardsHtml + '</div>';

    return root;
  }

  function syncPromo(root, promoId, isOpen, state) {
    var card = root.querySelector('[data-promo-card="' + promoId + '"]');
    var icon = root.querySelector('[data-promo-toggle="' + promoId + '"]');

    state[promoId] = isOpen;

    if (card) {
      card.classList.toggle('is-open', isOpen);
    }

    if (icon) {
      icon.classList.toggle('is-hidden', !isOpen);
      icon.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    }

    saveState(state);
  }

  function bind(root, state) {
    root.addEventListener('click', function (event) {
      var toggleId = event.target.getAttribute('data-promo-toggle');
      var closeId = event.target.getAttribute('data-promo-close');
      var dismissId = event.target.getAttribute('data-promo-dismiss');
      var action = event.target.closest('[data-promo-action]');
      var actionId;

      if (toggleId) {
        syncPromo(root, toggleId, true, state);
        return;
      }

      if (closeId) {
        event.preventDefault();
        event.stopPropagation();
        syncPromo(root, closeId, false, state);
        return;
      }

      if (dismissId) {
        event.preventDefault();
        syncPromo(root, dismissId, false, state);
        return;
      }

      if (action) {
        actionId = action.getAttribute('data-promo-action');

        if (actionId) {
          syncPromo(root, actionId, false, state);
        }
      }
    });
  }

  function init() {
    var headerInner = document.querySelector('.site-header__inner');
    var navigation = document.querySelector('#site-navigation');
    var state;
    var root;

    if (!headerInner || !navigation || document.querySelector('.promo-stack')) {
      return;
    }

    state = loadState();
    createStyles();
    root = createMarkup(state);
    headerInner.insertBefore(root, navigation);
    bind(root, state);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
