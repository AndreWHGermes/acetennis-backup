(function () {
  if (window.AceQuickContactWidgetLoaded) {
    return;
  }

  if (document.querySelector('script[src*="/widget/quick-contact-widget.js"]')) {
    return;
  }

  var currentScript = document.currentScript;
  var fallbackSrc = '';

  if (currentScript && currentScript.src) {
    fallbackSrc = currentScript.src.replace('/js/quick-contact-widget.js', '/widget/quick-contact-widget.js');
  }

  if (!fallbackSrc) {
	fallbackSrc = '/wp-content/themes/gblocks/widget/quick-contact-widget.js';
  }

  var script = document.createElement('script');
  script.src = fallbackSrc;
  script.defer = true;
  script.setAttribute('data-legacy-quick-contact-widget', '1');
  document.head.appendChild(script);
})();
