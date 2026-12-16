// ===== Everafter – extras: fast loader, dark mode, hero slideshow, mobile-smooth reveal =====
(function () {
  // Fast non-blocking loader (hides immediately on DOMContentLoaded so mobile loads fast)
  var L = document.createElement('div');
  L.className = 'ea-loader';
  L.setAttribute('aria-hidden', 'true');
  L.innerHTML = '<div><span></span><span></span><span></span></div>';
  document.body.appendChild(L);

  function hideLoader() {
    L.classList.add('hide');
  }
  if (document.readyState === 'interactive' || document.readyState === 'complete') {
    requestAnimationFrame(hideLoader);
  } else {
    document.addEventListener('DOMContentLoaded', hideLoader);
  }
  setTimeout(hideLoader, 900);
  window.addEventListener('pageshow', hideLoader);

  // Dark / light toggle
  var ul = document.querySelector('.nav ul');
  if (ul) {
    var li = document.createElement('li');
    var btn = document.createElement('button');
    btn.className = 'theme-btn';
    btn.type = 'button';
    btn.innerHTML = '<span class="knob"></span>';
    li.appendChild(btn);
    ul.appendChild(li);
    var root = document.documentElement;
    function sync() {
      var dark = root.dataset.theme === 'dark';
      btn.setAttribute('aria-label', dark ? 'Light mode' : 'Dark mode');
      btn.title = btn.getAttribute('aria-label');
    }
    sync();
    btn.addEventListener('click', function () {
      var dark = root.dataset.theme === 'dark';
      root.dataset.theme = dark ? 'light' : 'dark';
      try { localStorage.setItem('everafter-theme', root.dataset.theme); } catch (e) {}
      sync();
    });
  }

  // Hero slideshow
  var slides = [].slice.call(document.querySelectorAll('.hero-slide'));
  var hero = document.querySelector('.hero');
  if (hero && slides.length > 1) {
    var dots = document.createElement('div');
    dots.className = 'hero-dots';
    var cur = 0, timer;
    slides.forEach(function (s, i) {
      var d = document.createElement('button');
      d.type = 'button';
      d.setAttribute('aria-label', 'Slide ' + (i + 1));
      d.addEventListener('click', function () { show(i); start(); });
      dots.appendChild(d);
    });
    hero.appendChild(dots);
    var dotEls = [].slice.call(dots.children);
    function show(n) {
      cur = (n + slides.length) % slides.length;
      slides.forEach(function (s, i) { s.classList.toggle('active', i === cur); });
      dotEls.forEach(function (d, i) { d.classList.toggle('active', i === cur); });
    }
    function start() { clearInterval(timer); timer = setInterval(function () { show(cur + 1); }, 5000); }
    show(0); start();
  }

  // Lightweight Snowfall (fewer particles on mobile for smooth FPS)
  var snow = document.querySelector('.snowfall');
  if (snow) {
    var count = window.innerWidth < 640 ? 10 : 20;
    var frag = document.createDocumentFragment();
    for (var k = 0; k < count; k++) {
      var f = document.createElement('span');
      f.className = 'snowflake';
      f.style.setProperty('--x', (Math.random() * 100).toFixed(1) + '%');
      f.style.setProperty('--size', (2 + Math.random() * 2.5).toFixed(1) + 'px');
      f.style.setProperty('--duration', (10 + Math.random() * 10).toFixed(1) + 's');
      f.style.setProperty('--delay', (Math.random() * -18).toFixed(1) + 's');
      f.style.setProperty('--drift', (Math.random() * 60 - 30).toFixed(0) + 'px');
      frag.appendChild(f);
    }
    snow.appendChild(frag);
  }

  // Contact send-button animation
  var wa = document.getElementById('waSendBtn');
  if (wa) wa.addEventListener('click', function () {
    wa.classList.add('is-sent');
    setTimeout(function () { wa.classList.remove('is-sent'); }, 3500);
  });

  // Fast, non-laggy Scroll Reveal
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var items = document.querySelectorAll('.step, .tcard, .design-select-card, .value, .sec-head');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.06, rootMargin: '0px 0px -20px 0px' });
    var counters = new Map();
    items.forEach(function (el) {
      var p = el.parentElement, n = counters.get(p) || 0;
      counters.set(p, n + 1);
      el.classList.add('reveal');
      el.style.transitionDelay = Math.min(n * 55, 220) + 'ms';
      io.observe(el);
    });
  }

  // Lazy-load live mini-previews on home/templates/customize cards cleanly
  var liveFrames = document.querySelectorAll('iframe.card-live-frame[data-src]');
  if (liveFrames.length) {
    var loadCardFrames = function () {
      liveFrames.forEach(function (ifr) {
        if (ifr.src) return;
        ifr.addEventListener('load', function () {
          var wrap = ifr.closest('.card-live-frame-wrap');
          if (wrap) wrap.classList.add('loaded');
        }, { once: true });
        ifr.src = ifr.getAttribute('data-src');
      });
    };
    if ('requestIdleCallback' in window) {
      requestIdleCallback(loadCardFrames, { timeout: 600 });
    } else {
      setTimeout(loadCardFrames, 200);
    }
  }
})();
