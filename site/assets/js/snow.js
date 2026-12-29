/* Winter season: snowflakes fall from the header wordmark when a reader
   hovers over it, focuses it or touches it. Active from 2 December to
   28 December and 2 January to 6 January (or with ?snow=1 in the address,
   for testing). The New Year period uses its separate animation. Readers who prefer
   reduced motion see nothing. The flakes are decoration: aria-hidden, no
   pointer events, removed when they land. */
(function () {
  'use strict';
  var link = document.querySelector('.mm-wordmark');
  if (!link || !Element.prototype.animate || !window.matchMedia) { return; }
  var now = new Date(), m = now.getMonth(), d = now.getDate();
  var winter = (m === 11 && d >= 2 && d <= 28) || (m === 0 && d >= 2 && d <= 6);
  var season = winter;
  if (!season && !/[?&]snow=1\b/.test(location.search)) { return; }
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  var COLOURS = ['#ffffff', '#ffffff', '#a5cbed'];  // mostly white, some --mm-blue
  var busy = false;

  function rand(a, b) { return a + Math.random() * (b - a); }

  function flake(box) {
    var el = document.createElement('span');
    el.textContent = '❄';
    el.setAttribute('aria-hidden', 'true');
    var size = rand(16, 34);
    el.style.cssText = 'position:fixed;pointer-events:none;z-index:9999;line-height:1;' +
      'left:' + rand(box.left - 20, box.right + 20).toFixed(0) + 'px;' +
      'top:' + rand(box.top, box.bottom).toFixed(0) + 'px;' +
      'font-size:' + size.toFixed(0) + 'px;' +
      'color:' + COLOURS[Math.floor(Math.random() * COLOURS.length)] + ';' +
      'text-shadow:0 0 2px rgba(35,31,32,.7);';
    document.body.appendChild(el);
    var fall = rand(140, 320), drift = rand(-60, 60), spin = rand(-240, 240);
    var a = el.animate([
      { transform: 'translate(0,0) rotate(0deg)', opacity: 0 },
      { opacity: 1, offset: 0.15 },
      { transform: 'translate(' + drift + 'px,' + fall + 'px) rotate(' + spin + 'deg)', opacity: 0 }
    ], { duration: rand(1800, 3400), delay: rand(0, 600), easing: 'ease-in', fill: 'forwards' });
    a.onfinish = function () { el.remove(); };
  }

  function snow() {
    if (busy || reduce.matches) { return; }
    busy = true;
    var box = link.getBoundingClientRect();
    for (var i = 0; i < 28; i++) { flake(box); }
    setTimeout(function () { busy = false; }, 1500);
  }

  link.addEventListener('mouseenter', snow);
  link.addEventListener('focus', snow);
  link.addEventListener('touchstart', snow, { passive: true });
})();
