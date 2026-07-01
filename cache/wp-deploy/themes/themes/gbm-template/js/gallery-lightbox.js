(function () {
  var pswpModuleUrl = "/wp-content/themes/gbm-template/js/vendor/photoswipe/photoswipe.esm.js";
  var pswpLightboxUrl = "/wp-content/themes/gbm-template/js/vendor/photoswipe/photoswipe-lightbox.esm.js";
  var pswpCssUrl = "/wp-content/themes/gbm-template/css/vendor/photoswipe/photoswipe.css";

  function ensureCss() {
    if (document.querySelector('link[data-pswp-css="1"]')) return;
    var link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = pswpCssUrl;
    link.setAttribute("data-pswp-css", "1");
    document.head.appendChild(link);
  }

  function parseSrcsetWidth(srcset, targetSrc) {
    if (!srcset || !targetSrc) return 0;
    var normalizedTarget = targetSrc.split("?")[0];
    var parts = srcset.split(",");
    for (var i = 0; i < parts.length; i += 1) {
      var item = parts[i].trim();
      var segs = item.split(/\s+/);
      var url = (segs[0] || "").split("?")[0];
      var wToken = segs[1] || "";
      if (url === normalizedTarget && /w$/.test(wToken)) {
        var w = parseInt(wToken, 10);
        if (w > 0) return w;
      }
    }
    return 0;
  }

  function getImageDimensions(img) {
    var attrW = parseInt(img.getAttribute("width") || "", 10) || 0;
    var attrH = parseInt(img.getAttribute("height") || "", 10) || 0;
    var naturalW = img.naturalWidth || 0;
    var naturalH = img.naturalHeight || 0;
    var src = img.currentSrc || img.src || "";
    var srcsetW = parseSrcsetWidth(img.getAttribute("srcset") || "", src);

    var width = naturalW || srcsetW || attrW || 1200;
    var ratio = 1;
    if (naturalW > 0 && naturalH > 0) {
      ratio = naturalH / naturalW;
    } else if (attrW > 0 && attrH > 0) {
      ratio = attrH / attrW;
    }
    var height = naturalH || (width * ratio) || attrH || 1200;

    return {
      width: Math.max(1, Math.round(width)),
      height: Math.max(1, Math.round(height))
    };
  }

  function ensureAnchors(gallery) {
    var images = gallery.querySelectorAll(".wp-block-image img");
    images.forEach(function (img) {
      var parent = img.parentElement;
      if (parent && parent.tagName === "A") return;
      var a = document.createElement("a");
      a.href = img.currentSrc || img.src || "";
      var dims = getImageDimensions(img);
      a.dataset.pswpWidth = String(dims.width);
      a.dataset.pswpHeight = String(dims.height);
      img.parentNode.insertBefore(a, img);
      a.appendChild(img);
    });
  }

  async function init() {
    var galleries = document.querySelectorAll(".wp-block-gallery");
    if (!galleries.length) return;

    ensureCss();
    galleries.forEach(ensureAnchors);

    var mod = await import(pswpLightboxUrl);
    var PhotoSwipeLightbox = mod.default;

    var lightbox = new PhotoSwipeLightbox({
      gallery: ".wp-block-gallery",
      children: ".wp-block-image > a",
      pswpModule: () => import(pswpModuleUrl),
      spacing: 0,
      loop: true,
      initialZoomLevel: "fit",
      secondaryZoomLevel: 1,
      maxZoomLevel: 4,
      showHideAnimationType: "fade",
      showAnimationDuration: 120,
      hideAnimationDuration: 90,
      zoomAnimationDuration: 120,
      bgOpacity: 0.92
    });

    lightbox.on("domItemData", function (e) {
      var img = e.itemData.element && e.itemData.element.querySelector("img");
      if (!img) return;
      var dims = getImageDimensions(img);
      if (!e.itemData.src) e.itemData.src = img.currentSrc || img.src || e.itemData.src;
      if (!e.itemData.width) e.itemData.width = dims.width;
      if (!e.itemData.height) e.itemData.height = dims.height;
      e.itemData.alt = img.alt || "";
    });

    lightbox.init();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
