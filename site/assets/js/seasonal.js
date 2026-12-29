/* Seasonal logo effects: petals, leaves, sparks, confetti and anniversary
   highlights appear around the header wordmark. Each effect is date-limited,
   follows the reduced-motion setting and has a ?season=name test option. */
(function () {
  'use strict';
  var link = document.querySelector('.mm-wordmark');
  if (!link || !Element.prototype.animate || !window.matchMedia) { return; }
  var now = new Date();
  var month = now.getMonth();
  var day = now.getDate();
  var year = now.getFullYear();
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  function easterSunday(y) {
    var a = y % 19;
    var b = Math.floor(y / 100);
    var c = y % 100;
    var d = Math.floor(b / 4);
    var e = b % 4;
    var f = Math.floor((b + 8) / 25);
    var g = Math.floor((b - f + 1) / 3);
    var h = (19 * a + b - d - g + 15) % 30;
    var i = Math.floor(c / 4);
    var k = c % 4;
    var l = (32 + 2 * e + 2 * i - h - k) % 7;
    var m = Math.floor((a + 11 * h + 22 * l) / 451);
    var monthIndex = Math.floor((h + l - 7 * m + 114) / 31) - 1;
    var dayIndex = ((h + l - 7 * m + 114) % 31) + 1;
    return new Date(y, monthIndex, dayIndex);
  }

  var easter = easterSunday(year);
  var easterStart = new Date(year, easter.getMonth(), easter.getDate() - 3);
  var easterEnd = new Date(year, easter.getMonth(), easter.getDate() + 4);
  var easterActive = now >= easterStart && now <= easterEnd;
  var testMatch = location.search.match(/[?&]season=([a-z-]+)/);
  var testMode = testMatch ? testMatch[1] : null;

  var mode = null;
  if (testMode) {
    mode = testMode;
  } else if (month === 11 && day === 1) {
    mode = 'anniversary';
  } else if (easterActive) {
    mode = 'easter';
  } else if (month === 4 && day === 17) {
    mode = 'constitution';
  } else if ((month === 2 && day >= 1) || (month === 3) || (month === 4 && day <= 16) ||
    (month === 4 && day >= 18 && day <= 19)) {
    mode = 'spring';
  } else if (month === 5 && day >= 20 && day <= 24) {
    mode = 'midsummer';
  } else if (month === 5 && day >= 25 && day <= 30) {
    mode = 'pride';
  } else if ((month === 5 && day >= 31) || (month >= 6 && month <= 7) || (month === 8 && day <= 21)) {
    mode = 'summer';
  } else if ((month === 8 && day >= 22) || month === 9 || month === 10) {
    mode = 'autumn';
  }

  if (!mode) { return; }

  var palettes = {
    spring: ['#b3e297', '#efadb2', '#d1e422', '#ffffff'],
    easter: ['#efadb2', '#a5cbed', '#d1e422', '#b3e297', '#ffffff'],
    constitution: ['#ee5648', '#ffffff', '#a5cbed', '#231f20'],
    midsummer: ['#d1e422', '#b3e297', '#231f20', '#ffffff'],
    pride: ['#ee5648', '#d1e422', '#b3e297', '#a5cbed', '#9a90cf', '#efadb2'],
    summer: ['#d1e422', '#a5cbed', '#b3e297', '#ffffff'],
    autumn: ['#ee5648', '#d1e422', '#efadb2', '#9a90cf', '#231f20'],
    anniversary: ['#231f20', '#d1e422', '#b3e297', '#a5cbed', '#efadb2', '#9a90cf']
  };
  var shapes = {
    spring: ['●', '❧', '✿'],
    easter: ['●', '◉', '✿'],
    constitution: ['◆', '●', '▰'],
    midsummer: ['✦', '✺', '•'],
    pride: ['●', '◆', '■'],
    summer: ['•', '✦', '☀'],
    autumn: ['◆', '🍂', '●'],
    anniversary: ['◆', '●', '✦']
  };

  var busy = false;

  function rand(a, b) { return a + Math.random() * (b - a); }
  function choose(items) { return items[Math.floor(Math.random() * items.length)]; }

  function particle(box) {
    var el = document.createElement('span');
    el.setAttribute('aria-hidden', 'true');
    var shape = choose(shapes[mode] || shapes.spring);
    var size = rand(12, 24);
    var startLeft = rand(box.left - 20, box.right + 20);
    var startTop = rand(box.top - 10, box.bottom);
    var drifting = mode === 'spring' || mode === 'easter' || mode === 'autumn';
    var rising = mode === 'constitution' || mode === 'midsummer' || mode === 'pride' ||
      mode === 'summer' || mode === 'anniversary';
    var horizontal = rand(-100, 100);
    var vertical = rising ? -rand(100, 210) : rand(100, 220);

    el.textContent = shape;
    el.style.cssText = 'position:fixed;pointer-events:none;z-index:9999;line-height:1;' +
      'left:' + startLeft.toFixed(0) + 'px;top:' + startTop.toFixed(0) + 'px;' +
      'font-size:' + size.toFixed(0) + 'px;' +
      'color:' + choose(palettes[mode] || palettes.spring) + ';';
    document.body.appendChild(el);

    var rotation = rand(-540, 540);
    var frames = [
      { transform: 'translate(0,0) rotate(0deg)', opacity: 0 },
      { opacity: 1, offset: 0.15 },
      { transform: 'translate(' + horizontal + 'px,' + vertical + 'px) rotate(' + rotation + 'deg)', opacity: 0 }
    ];
    var easing = drifting ? 'ease-in' : 'ease-out';
    var animation = el.animate(frames, {
      duration: rand(1600, 3200),
      delay: rand(0, 500),
      easing: easing,
      fill: 'forwards'
    });
    animation.onfinish = function () { el.remove(); };
  }

  function celebrate() {
    if (busy || reduce.matches) { return; }
    busy = true;
    var box = link.getBoundingClientRect();
    var count = mode === 'constitution' || mode === 'pride' || mode === 'anniversary' ? 36 : 28;
    for (var i = 0; i < count; i++) { particle(box); }
    setTimeout(function () { busy = false; }, 1500);
  }

  link.addEventListener('mouseenter', celebrate);
  link.addEventListener('focus', celebrate);
  link.addEventListener('touchstart', celebrate, { passive: true });
})();
