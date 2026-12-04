(function () {
  'use strict';
  var QS = window.DOT_QUESTIONS || [];
  var $ = function (id) { return document.getElementById(id); };
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var ICONS = {
    share: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 10H6V21H18V10H16"/><path d="M12 3V15"/><path d="M8 7L12 3L16 7"/></svg>',
    add: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M12 8v8M8 12h8"/></svg>',
    more: '<svg viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="5" r="1.9"/><circle cx="12" cy="12" r="1.9"/><circle cx="12" cy="19" r="1.9"/></svg>'
  };
  var FLAME = '<svg viewBox="0 0 64 80" aria-hidden="true"><path d="M32 4c4 14 22 22 22 44a22 22 0 0 1-44 0c0-10 5-17 10-22 1 7 4 11 8 12-2-14 0-24 4-34z"/><path d="M32 40c2 7 11 11 11 21a11 11 0 0 1-22 0c0-5 3-9 6-11 1 4 2 5 4 6-1-6 0-11 1-16z"/></svg>';

  /* ---------- storage (never throws) ---------- */
  var KEY = 'dot.play.v1';
  function load() {
    var d = null;
    try { d = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { d = null; }
    if (!d || typeof d !== 'object') d = {};
    if (!Array.isArray(d.days)) d.days = [];
    if (!Array.isArray(d.codex)) d.codex = [];
    if (typeof d.plays !== 'number') d.plays = 0;
    return d;
  }
  function save(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) { /* private mode / full: ignore */ } }

  function ymd(dt) {
    var m = dt.getMonth() + 1, day = dt.getDate();
    return dt.getFullYear() + '-' + (m < 10 ? '0' : '') + m + '-' + (day < 10 ? '0' : '') + day;
  }
  function streak(days) {
    var set = {}; days.forEach(function (x) { set[x] = 1; });
    var d = new Date();
    if (!set[ymd(d)]) d.setDate(d.getDate() - 1);
    var n = 0;
    while (set[ymd(d)]) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }

  var state = load();

  /* ---------- screens ---------- */
  function show(id) {
    ['home', 'quiz', 'result'].forEach(function (s) { $(s).hidden = s !== id; });
    var el = $(id);
    el.classList.remove('enter'); void el.offsetWidth; el.classList.add('enter');
    window.scrollTo(0, 0);
  }

  function renderHome() {
    $('statStreak').textContent = streak(state.days);
    $('statPlays').textContent = state.plays;
    $('statCodex').textContent = state.codex.length;
  }

  /* ---------- quiz ---------- */
  var i = 0, score = 0, got = [];

  function shuffle(a) {
    a = a.slice();
    for (var k = a.length - 1; k > 0; k--) { var j = Math.floor(Math.random() * (k + 1)); var t = a[k]; a[k] = a[j]; a[j] = t; }
    return a;
  }

  function start() {
    i = 0; score = 0; got = [];
    show('quiz');
    renderQuestion();
  }

  function renderQuestion() {
    var q = QS[i];
    $('count').textContent = (i + 1) + '/' + QS.length;
    var bars = document.querySelectorAll('.progress i');
    bars.forEach(function (b, k) { b.className = k < i ? 'done' : (k === i ? 'now' : ''); });
    $('tag').textContent = q.warmup ? '暖身題' : '第 ' + (i + 1) + ' 題';
    var g = $('glyph');
    g.innerHTML = q.svg;
    g.setAttribute('role', 'img');
    g.setAttribute('aria-label', '一個手機符號');
    g.classList.remove('pop'); void g.offsetWidth; g.classList.add('pop');

    var opts = shuffle([q.answer].concat(q.wrong));
    var box = $('options');
    box.innerHTML = '';
    opts.forEach(function (text, k) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'opt';
      b.innerHTML = '<span class="n" aria-hidden="true">' + (k + 1) + '</span><span></span>';
      b.lastChild.textContent = text;
      b.addEventListener('click', function () { answer(b, text === q.answer); });
      box.appendChild(b);
    });
    var t = $('questionTitle');
    t.setAttribute('tabindex', '-1');
    try { t.focus({ preventScroll: true }); } catch (e) { /* old browsers */ }
  }

  function answer(btn, ok) {
    var q = QS[i];
    var all = document.querySelectorAll('.opt');
    all.forEach(function (b) {
      b.disabled = true;
      if (b.lastChild.textContent === q.answer) b.classList.add('right');
      else if (b !== btn) b.classList.add('dim');
    });
    if (!ok) btn.classList.add('wrong');
    if (ok) { score++; got.push(q.id); }
    if (ok && navigator.vibrate && !reduce) { try { navigator.vibrate(18); } catch (e) {} }

    var last = i === QS.length - 1;
    var sheet = $('sheet'), next = $('nextBtn');
    sheet.className = 'sheet ' + (ok ? 'ok' : 'no');
    if (ok) {
      $('sheetTitle').textContent = '答對了！';
      $('sheetXp').textContent = '+10 經驗';
      $('sheetXp').hidden = false;
      $('sheetText').textContent = '「' + q.name + '」：' + q.answer + '。';
      next.className = 'btn btn-yellow';
      next.textContent = last ? '看今天的成果' : '下一題';
    } else {
      $('sheetTitle').textContent = '差一點！';
      $('sheetXp').hidden = true;
      $('sheetText').textContent = '這是「' + q.name + '」。' + q.meaning;
      next.className = 'btn btn-green';
      next.textContent = last ? '知道了，看成果' : '知道了，下一題';
    }
    setTimeout(function () {
      $('backdrop').hidden = false;
      sheet.hidden = false;
      next.focus();
    }, reduce ? 0 : 280);
  }

  function next() {
    $('sheet').hidden = true;
    $('backdrop').hidden = true;
    i++;
    if (i < QS.length) renderQuestion();
    else finish();
  }

  function finish() {
    var today = ymd(new Date());
    if (state.days.indexOf(today) < 0) state.days.push(today);
    state.days = state.days.slice(-120);
    state.plays++;
    got.forEach(function (id) { if (state.codex.indexOf(id) < 0) state.codex.push(id); });
    save(state);

    $('score').textContent = score;
    var s = streak(state.days);
    $('resStreak').textContent = s;
    $('result-title').textContent = score >= 3 ? '今天的火焰點亮了！' : '完成了！火焰點亮了！';

    // week (Mon–Sun)
    var names = ['一', '二', '三', '四', '五', '六', '日'];
    var now = new Date(), dow = (now.getDay() + 6) % 7;
    var mon = new Date(now); mon.setDate(now.getDate() - dow);
    var w = $('week'); w.innerHTML = '';
    for (var k = 0; k < 7; k++) {
      var d = new Date(mon); d.setDate(mon.getDate() + k);
      var on = state.days.indexOf(ymd(d)) >= 0;
      var el = document.createElement('div');
      el.className = 'day' + (on ? ' on' : '') + (k === dow ? ' today' : '');
      el.innerHTML = '<span>' + (k === dow ? '今天' : names[k]) + '</span><i>' + FLAME + '</i>';
      el.setAttribute('aria-label', '星期' + names[k] + (on ? '，有練習' : '，沒有練習'));
      w.appendChild(el);
    }

    var c = $('collected'); c.innerHTML = '';
    QS.forEach(function (q, k) {
      var have = got.indexOf(q.id) >= 0;
      var chip = document.createElement('div');
      chip.className = 'chip' + (have ? '' : ' miss');
      chip.style.animationDelay = (k * 0.08) + 's';
      chip.innerHTML = q.svg + '<span></span>';
      chip.lastChild.textContent = have ? q.name : q.name + '（再練）';
      c.appendChild(chip);
    });
    $('codexTotal').textContent = '圖鑑裡已經有 ' + state.codex.length + ' 個符號。';

    show('result');
    var f = $('flame');
    f.classList.remove('lit');
    setTimeout(function () { f.classList.add('lit'); }, reduce ? 0 : 250);
  }

  $('startBtn').addEventListener('click', start);
  $('againBtn').addEventListener('click', start);
  $('nextBtn').addEventListener('click', next);
  $('quitBtn').addEventListener('click', function () {
    $('sheet').hidden = true; $('backdrop').hidden = true;
    renderHome(); show('home');
  });

  /* ---------- install prompts ---------- */
  var standalone = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || window.navigator.standalone === true;
  var ua = navigator.userAgent || '';
  var isAndroid = /Android/.test(ua);
  var isIOS = !isAndroid && (/iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1));
  var deferred = null;

  var slots = [];
  document.querySelectorAll('[data-install]').forEach(function (slot) {
    var node = document.importNode($('installTpl').content, true);
    node.querySelectorAll('[data-g]').forEach(function (el) { el.innerHTML = ICONS[el.getAttribute('data-g')] || ''; el.setAttribute('aria-hidden', 'true'); });
    slot.appendChild(node);
    slots.push(slot.querySelector('.install'));
  });

  function paintInstall(mode) {
    slots.forEach(function (card) {
      card.hidden = !mode;
      card.querySelector('.install-ios').hidden = mode !== 'ios';
      card.querySelector('.install-android').hidden = mode !== 'android';
      card.querySelector('.install-other').hidden = mode !== 'other';
    });
  }

  if (standalone) {
    paintInstall(null);
  } else if (isIOS) {
    paintInstall('ios');
  } else if (isAndroid) {
    paintInstall('other'); // replaced by the button once Chrome says it's installable
  } else {
    paintInstall(null);
  }

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    if (!standalone) paintInstall('android');
  });
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.install-btn');
    if (!b || !deferred) return;
    deferred.prompt();
    deferred.userChoice.then(function () { deferred = null; }).catch(function () {});
  });
  window.addEventListener('appinstalled', function () { deferred = null; paintInstall(null); });

  /* ---------- offline ---------- */
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js').catch(function () {});
    });
  }

  renderHome();
  // deep link: /play/#start jumps straight into the quiz
  if (location.hash === '#start') start();
})();
