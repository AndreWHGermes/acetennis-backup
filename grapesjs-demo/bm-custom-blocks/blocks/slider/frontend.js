document.addEventListener('DOMContentLoaded', function() {
  var sliders = document.querySelectorAll('.bm-slider-wrap');
  sliders.forEach(function(wrap) {
    var splideEl = wrap.querySelector('.splide');
    if (!splideEl) return;

    var desk = parseInt(wrap.dataset.perDesk) || 3;
    var tab = parseInt(wrap.dataset.perTab) || 2;
    var mob = parseInt(wrap.dataset.perMob) || 1;
    var gap = parseInt(wrap.dataset.gap) || 16;
    var auto = wrap.dataset.auto === 'true';
    var arrows = wrap.dataset.arrows !== 'false';
    var pag = wrap.dataset.pag !== 'false';

    new Splide(splideEl, {
      type: 'loop',
      perPage: desk,
      perMove: 1,
      gap: gap + 'px',
      autoplay: auto,
      interval: 4000,
      arrows: arrows,
      pagination: pag,
      breakpoints: {
        1024: { perPage: tab },
        640: { perPage: mob },
      },
    }).mount();
  });
});
