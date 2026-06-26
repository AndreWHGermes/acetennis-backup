document.addEventListener('DOMContentLoaded', function () {
    const sliders = document.querySelectorAll('[data-splide]');
    sliders.forEach(function (el) {
        try {
            const options = JSON.parse(el.getAttribute('data-splide'));
            if (typeof Splide !== 'undefined') {
                new Splide(el, options).mount();
            }
        } catch (e) {
            console.warn('BM Slider: invalid options', e);
        }
    });
});
