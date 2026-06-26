document.addEventListener('DOMContentLoaded', function () {
    var sliders = document.querySelectorAll('[data-bm-slider]');
    sliders.forEach(function (el) {
        try {
            var optionsStr = el.getAttribute('data-bm-slider');
            if (!optionsStr) return;
            var options = JSON.parse(optionsStr);
            if (typeof Splide !== 'undefined') {
                new Splide(el, options).mount();
            }
        } catch (e) {
            console.warn('BM Slider: invalid options', e);
        }
    });
});
