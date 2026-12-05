(function () {
  var G = window.DOT_GLYPHS || {};
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // real symbol glyphs
  document.querySelectorAll('[data-glyph]').forEach(function (el) {
    var s = G[el.getAttribute('data-glyph')];
    if (s && !el.firstElementChild) { el.innerHTML = s; el.setAttribute('aria-hidden', 'true'); }
  });

  // floating symbol decoration in the hero
  var deco = document.querySelector('[data-deco]');
  if (deco) {
    var spots = [
      ['share', 6, 14, 46], ['search', 84, 10, 40], ['back', 90, 46, 36], ['settings', 4, 58, 40],
      ['more', 50, 6, 34], ['bell', 72, 80, 38], ['mic', 12, 88, 34], ['camera', 44, 92, 36]
    ];
    spots.forEach(function (p, i) {
      if (!G[p[0]]) return;
      var span = document.createElement('span');
      span.innerHTML = G[p[0]];
      span.style.left = p[1] + '%'; span.style.top = p[2] + '%';
      span.style.setProperty('--s', p[3] + 'px');
      span.style.setProperty('--d', (-i * 0.9) + 's');
      deco.appendChild(span);
    });
  }

  // spring reveal
  var items = document.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  }

  // gallery arrows
  var gal = document.getElementById('gallery');
  document.querySelectorAll('[data-gal]').forEach(function (b) {
    b.addEventListener('click', function () {
      var step = (gal.querySelector('figure') || {}).offsetWidth || 220;
      gal.scrollBy({ left: Number(b.getAttribute('data-gal')) * (step + 18) * 2, behavior: reduce ? 'auto' : 'smooth' });
    });
  });

  // demo video: play (muted) while on screen; never fights a user's pause; no autoplay with reduced motion
  var vid = document.getElementById('demoVideo');
  if (vid && !reduce && 'IntersectionObserver' in window) {
    var userPaused = false, auto = false;
    vid.addEventListener('pause', function () { if (!auto) userPaused = true; auto = false; });
    vid.addEventListener('play', function () { userPaused = false; });
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting && e.intersectionRatio >= 0.5) {
          if (!userPaused && vid.paused) { var pr = vid.play(); if (pr && pr.catch) pr.catch(function () {}); }
        } else if (!vid.paused) { auto = true; vid.pause(); }
      });
    }, { threshold: [0, 0.5] }).observe(vid);
  }

  // site URL under the QR code
  var u = document.querySelector('[data-url]');
  if (u) u.textContent = location.origin + location.pathname.replace(/index\.html$/, '');
})();
