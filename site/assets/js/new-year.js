/* New Year season: confetti rises around the header wordmark when a reader
   hovers over it, focuses it or touches it. Active from 29 December to
   1 January (or with ?new-year=1 in the address, for testing). Readers who
   prefer reduced motion see nothing. The pieces are decoration: aria-hidden,
   no pointer events, and removed when the animation finishes. */
(function () {
  'use strict';
  var link = document.querySelector('.mm-wordmark');
  if (!link || !Element.prototype.animate || !window.matchMedia) { return; }
  var now = new Date(), m = now.getMonth(), d = now.getDate();
  var season = (m === 11 && d >= 29) || (m === 0 && d <= 1);
  if (!season && !/[?&]new-year=1\b/.test(location.search)) { return; }
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  var COLOURS = ['#231f20', '#d1e422', '#a5cbed', '#efadb2', '#9a90cf'];
  var busy = false;

  function rand(a, b) { return a + Math.random() * (b - a); }

  function confetti(box) {
    var el = document.createElement('span');
    el.setAttribute('aria-hidden', 'true');
    var size = rand(5, 10);
    var start = rand(box.left - 10, box.right + 10);
    var rise = rand(100, 190);
    var drift = rand(-90, 90);
    el.style.cssText = 'position:fixed;pointer-events:none;z-index:9999;' +
      'width:' + size.toFixed(0) + 'px;' +
      'height:' + (size * rand(1.5, 2.5)).toFixed(0) + 'px;' +
      'left:' + start.toFixed(0) + 'px;' +
      'top:' + rand(box.top + 20, box.bottom).toFixed(0) + 'px;' +
      'background:' + COLOURS[Math.floor(Math.random() * COLOURS.length)] + ';';
    document.body.appendChild(el);
    var a = el.animate([
      { transform: 'translate(0,0) rotate(0deg)', opacity: 0 },
      { opacity: 1, offset: 0.15 },
      { transform: 'translate(' + drift + 'px,-' + rise + 'px) rotate(' + rand(180, 540).toFixed(0) + 'deg)', opacity: 0 }
    ], { duration: rand(1500, 2800), delay: rand(0, 500), easing: 'ease-out', fill: 'forwards' });
    a.onfinish = function () { el.remove(); };
  }

  function celebrate() {
    if (busy || reduce.matches) { return; }
    busy = true;
    var box = link.getBoundingClientRect();
    for (var i = 0; i < 36; i++) { confetti(box); }
    setTimeout(function () { busy = false; }, 1500);
  }

  link.addEventListener('mouseenter', celebrate);
  link.addEventListener('focus', celebrate);
  link.addEventListener('touchstart', celebrate, { passive: true });
})();
