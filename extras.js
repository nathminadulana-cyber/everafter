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

  // Dark / light toggle and mobile quick actions
  var ul = document.querySelector('.nav ul');
  var navWrap = document.querySelector('.nav .wrap');
  if (ul && navWrap) {
    var themeItem = document.createElement('li');
    var themeSwitch = document.createElement('label');
    var themeCheckbox = document.createElement('input');
    var themeContainer = document.createElement('span');
    themeItem.className = 'theme-switch-item';
    themeSwitch.className = 'ea-theme-switch';
    themeCheckbox.className = 'ea-theme-switch__checkbox';
    themeCheckbox.type = 'checkbox';
    themeCheckbox.setAttribute('aria-label', 'Dark mode');
    themeContainer.className = 'ea-theme-switch__container';
    themeContainer.innerHTML =
      '<span class="ea-theme-switch__clouds"></span>' +
      '<span class="ea-theme-switch__stars-container" aria-hidden="true">' +
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 55" fill="none">' +
          '<path fill-rule="evenodd" clip-rule="evenodd" d="M135.831 3.00688C135.055 3.85027 134.111 4.29946 133 4.35447C134.111 4.40947 135.055 4.85867 135.831 5.71123C136.607 6.55462 136.996 7.56303 136.996 8.72727C136.996 7.95722 137.172 7.25134 137.525 6.59129C137.886 5.93124 138.372 5.39954 138.98 5.00535C139.598 4.60199 140.268 4.39114 141 4.35447C139.88 4.2903 138.936 3.85027 138.16 3.00688C137.384 2.16348 136.996 1.16425 136.996 0C136.996 1.16425 136.607 2.16348 135.831 3.00688ZM31 23.3545C32.1114 23.2995 33.0551 22.8503 33.8313 22.0069C34.6075 21.1635 34.9956 20.1642 34.9956 19C34.9956 20.1642 35.3837 21.1635 36.1599 22.0069C36.9361 22.8503 37.8798 23.2903 39 23.3545C38.2679 23.3911 37.5976 23.602 36.9802 24.0053C36.3716 24.3995 35.8864 24.9312 35.5248 25.5913C35.172 26.2513 34.9956 26.9572 34.9956 27.7273C34.9956 26.563 34.6075 25.5546 33.8313 24.7112C33.0551 23.8587 32.1114 23.4095 31 23.3545ZM0 36.3545C1.11136 36.2995 2.05513 35.8503 2.83131 35.0069C3.6075 34.1635 3.99559 33.1642 3.99559 32C3.99559 33.1642 4.38368 34.1635 5.15987 35.0069C5.93605 35.8503 6.87982 36.2903 8 36.3545C7.26792 36.3911 6.59757 36.602 5.98015 37.0053C5.37155 37.3995 4.88644 37.9312 4.52481 38.5913C4.172 39.2513 3.99559 39.9572 3.99559 40.7273C3.99559 39.563 3.6075 38.5546 2.83131 37.7112C2.05513 36.8587 1.11136 36.4095 0 36.3545ZM56.8313 24.0069C56.0551 24.8503 55.1114 25.2995 54 25.3545C55.1114 25.4095 56.0551 25.8587 56.8313 26.7112C57.6075 27.5546 57.9956 28.563 57.9956 29.7273C57.9956 28.9572 58.172 28.2513 58.5248 27.5913C58.8864 26.9312 59.3716 26.3995 59.9802 26.0053C60.5976 25.602 61.2679 25.3911 62 25.3545C60.8798 25.2903 59.9361 24.8503 59.1599 24.0069C58.3837 23.1635 57.9956 22.1642 57.9956 21C57.9956 22.1642 58.3837 23.1635 59.1599 24.0069C59.9361 24.8503 60.8798 25.2903 62 25.3545C61.2679 25.3911 60.5976 25.602 59.9802 26.0053C59.3716 26.3995 58.8864 26.9312 58.5248 27.5913C58.172 28.2513 57.9956 28.9572 57.9956 29.7273C57.9956 28.563 57.6075 27.5546 56.8313 26.7112C56.0551 25.8587 55.1114 25.4095 54 25.3545Z" fill="currentColor"/>' +
        '</svg>' +
      '</span>' +
      '<span class="ea-theme-switch__circle-container">' +
        '<span class="ea-theme-switch__sun-moon-container">' +
          '<span class="ea-theme-switch__moon">' +
            '<span class="ea-theme-switch__spot"></span>' +
            '<span class="ea-theme-switch__spot"></span>' +
            '<span class="ea-theme-switch__spot"></span>' +
          '</span>' +
        '</span>' +
      '</span>';
    themeSwitch.append(themeCheckbox, themeContainer);
    themeItem.appendChild(themeSwitch);
    ul.appendChild(themeItem);

    var quickActions = document.createElement('div');
    quickActions.className = 'nav-quick-actions';
    var burger = navWrap.querySelector('.burger');
    var mobileControls = document.createElement('div');
    mobileControls.className = 'nav-mobile-controls';
    navWrap.insertBefore(mobileControls, burger || ul);
    mobileControls.appendChild(quickActions);
    if (burger) mobileControls.appendChild(burger);

    var root = document.documentElement;
    var mobileNav = window.matchMedia('(max-width: 900px)');
    function syncThemeSwitch() {
      var dark = root.dataset.theme === 'dark';
      themeCheckbox.checked = dark;
      themeCheckbox.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
      themeSwitch.title = themeCheckbox.getAttribute('aria-label');
    }
    function placeThemeSwitch() {
      if (mobileNav.matches) {
        quickActions.appendChild(themeSwitch);
        themeItem.hidden = true;
      } else {
        themeItem.appendChild(themeSwitch);
        themeItem.hidden = false;
      }
    }
    syncThemeSwitch();
    placeThemeSwitch();
    if (mobileNav.addEventListener) mobileNav.addEventListener('change', placeThemeSwitch);
    else mobileNav.addListener(placeThemeSwitch);
    themeCheckbox.addEventListener('change', function () {
      var dark = root.dataset.theme === 'dark';
      root.dataset.theme = dark ? 'light' : 'dark';
      try { localStorage.setItem('everafter-theme', root.dataset.theme); } catch (e) {}
      syncThemeSwitch();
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

  // Fill template-card previews edge-to-edge with no phone/mockup frame
  var liveFrames = document.querySelectorAll('iframe.card-live-frame[data-src]');
  if (liveFrames.length) {
    function fitCardPreview(ifr) {
      var wrap = ifr.closest('.card-live-frame-wrap');
      if (!wrap) return;
      var scale = Math.max(wrap.clientWidth / 390, wrap.clientHeight / 844);
      if (scale > 0) ifr.style.setProperty('--card-preview-scale', String(scale));
    }

    if ('ResizeObserver' in window) {
      var frameResizeObserver = new ResizeObserver(function (entries) {
        entries.forEach(function (entry) {
          var ifr = entry.target.querySelector('.card-live-frame');
          if (ifr) fitCardPreview(ifr);
        });
      });
      liveFrames.forEach(function (ifr) {
        var wrap = ifr.closest('.card-live-frame-wrap');
        if (wrap) frameResizeObserver.observe(wrap);
      });
    }

    var loadCardFrames = function () {
      liveFrames.forEach(function (ifr) {
        if (ifr.src) return;
        fitCardPreview(ifr);
        ifr.addEventListener('load', function () {
          var wrap = ifr.closest('.card-live-frame-wrap');
          fitCardPreview(ifr);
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

  var templateFilters = document.querySelectorAll('[data-template-filter]');
  var templateCards = document.querySelectorAll('[data-template-category]');
  var templateGrid = document.querySelector('.template-cards');
  var templateEmpty = document.querySelector('[data-template-empty]');
  if (templateFilters.length && templateCards.length && templateGrid && templateEmpty) {
    templateFilters.forEach(function (button) {
      button.addEventListener('click', function () {
        var category = button.getAttribute('data-template-filter');
        var visibleCount = 0;
        templateFilters.forEach(function (filter) {
          var isActive = filter === button;
          filter.classList.toggle('is-active', isActive);
          filter.setAttribute('aria-pressed', String(isActive));
        });
        templateCards.forEach(function (card) {
          var isVisible = card.getAttribute('data-template-category') === category;
          card.hidden = !isVisible;
          if (isVisible) visibleCount += 1;
        });
        templateGrid.hidden = visibleCount === 0;
        templateEmpty.hidden = visibleCount !== 0;
      });
    });
  }
})();
