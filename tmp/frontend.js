/**
 * GBlocks Block Modes — Frontend JS
 * Initialises Swiper.js on blocks with slider modes.
 */
(function () {
    'use strict';
    if (!window.Swiper) {
        if (window.console) console.warn('GBM: Swiper not loaded');
        return;
    }
    var MOBILE_BREAKPOINT = 781;
    function prepareSwiperDOM(el) {
        var wrapper = document.createElement('div');
        wrapper.className = 'swiper-wrapper';
        wrapper.setAttribute('data-gbm','1');
        var container = el.querySelector(':scope > .wp-block-group__inner-container');
        var children = container ? [].slice.call(container.children) : [].slice.call(el.children);
        children.forEach(function(child) {
            child.classList.add('swiper-slide');
            wrapper.appendChild(child);
        });
        if (container && container.children.length === 0) {
            container.remove();
        }
        el.appendChild(wrapper);
    }
    function addSliderUI(el, config) {
        if (config.freeMode) return; // freeMode — без UI (пагинация/навигация)
        var pag = document.createElement('div');
        pag.className = 'swiper-pagination';
        el.appendChild(pag);
        config.pagination = { el: '.swiper-pagination', clickable: true, type: 'bullets' };
        var next = document.createElement('div');
        next.className = 'swiper-button-next';
        el.appendChild(next);
        var prev = document.createElement('div');
        prev.className = 'swiper-button-prev';
        el.appendChild(prev);
        config.navigation = { nextEl: '.swiper-button-next', prevEl: '.swiper-button-prev' };
    }
    function getSwiperConfig(el) {
        var base = {
            loop: false,
            slidesPerGroup: 1,
            autoHeight: false,
            watchSlidesProgress: true,
            spaceBetween: 0
        };
        if (el.classList.contains('gbm-slider')) {
            base.slidesPerView = 'auto';
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 24;
            base.breakpoints = {};
            base.breakpoints[MOBILE_BREAKPOINT] = {
                slidesPerView: 1,
                spaceBetween: 0,
                slidesOffsetBefore: 0,
                slidesOffsetAfter: 0
            };
        } else if (el.classList.contains('gbm-slider-2')) {
            base.slidesPerView = 'auto';
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 24;
            base.breakpoints = {};
            base.breakpoints[MOBILE_BREAKPOINT] = {
                slidesPerView: 2,
                spaceBetween: 16,
                slidesOffsetBefore: 0,
                slidesOffsetAfter: 0
            };
        } else if (el.classList.contains('gbm-slider-3')) {
            base.slidesPerView = 'auto';
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 24;
            base.breakpoints = {};
            base.breakpoints[MOBILE_BREAKPOINT] = {
                slidesPerView: 3,
                spaceBetween: 16,
                slidesOffsetBefore: 0,
                slidesOffsetAfter: 0
            };
        } else if (el.classList.contains('gbm-slider-mob')) {
            if (window.innerWidth >= MOBILE_BREAKPOINT) return null;
            base.slidesPerView = 'auto';
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 24;
        } else if (el.classList.contains('gbm-slider-free')) {
            base.slidesPerView = 'auto';
            base.spaceBetween = 12;
            base.slidesOffsetBefore = 16;
            base.slidesOffsetAfter = 0;
            base.freeMode = true;
            base.freeModeMomentum = true;
            base.freeModeMomentumRatio = 1;
        }
        return base;
    }
    function initSlider(el) {
        if (el.swiperInitialized) return;
        var config = getSwiperConfig(el);
        if (!config) return;
        el.classList.add('swiper');
        prepareSwiperDOM(el);
        addSliderUI(el, config);
        try {
            el.swiperInstance = new Swiper(el, config);
            el.swiperInitialized = true;
        } catch(e) {
            if (window.console) console.warn('GBM Slider init error:', e && (e.message || e));
        }
    }
    function initAll() {
        try {
            document.querySelectorAll('.gbm-slider, .gbm-slider-2, .gbm-slider-3, .gbm-slider-mob, .gbm-slider-free').forEach(initSlider);
        } catch(e) {
            if (window.console) console.warn('GBM Slider error:', e && (e.message || e));
        }
    }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initAll);
    } else {
        initAll();
    }
})();
