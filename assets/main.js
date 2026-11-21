(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // ---------- vinyl loader: spins at 33⅓ rpm until everything needed is loaded ----------
  (function () {
    var L = document.getElementById('loader'), root = document.documentElement;
    if (!L) { root.classList.add('loaded'); return; }
    if (root.classList.contains('no-loader')) { root.classList.add('loaded'); L.remove(); return; }
    var pctEl = $('#pct'), t0 = performance.now(), MIN = 1900, done = 0, finished = false;
    var imgs = $$('img').filter(function (i) { return i.loading !== 'lazy'; });
    var total = imgs.length + 2;
    function bump() { done++; }
    imgs.forEach(function (img) {
      if (img.complete) bump(); else { img.addEventListener('load', bump); img.addEventListener('error', bump); }
    });
    ((document.fonts && document.fonts.ready) || Promise.resolve()).then(bump);
    if (document.readyState === 'complete') bump(); else window.addEventListener('load', bump);
    function finish() {
      if (finished) return; finished = true;
      pctEl.textContent = '100';
      setTimeout(function () {
        L.classList.add('done'); root.classList.add('loaded');
        try { sessionStorage.setItem('lsSeen', '1'); } catch (e) {}
        setTimeout(function () { L.remove(); }, 900);
      }, 300);
    }
    var shown = 0;
    (function tick(now) {
      var target = Math.min(done / total * 100, Math.min((now - t0) / MIN, 1) * 100);
      shown += (target - shown) * 0.14;
      if (target >= 100 && shown > 99.4) shown = 100;
      pctEl.textContent = Math.round(shown);
      if (shown >= 100) return finish();
      requestAnimationFrame(tick);
    })(t0);
    setTimeout(finish, 9000);   // never trap a visitor behind the loader
  })();

  // reveal on scroll
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  $$('.reveal').forEach(function (el) { io.observe(el); });

  // mobile nav
  var b = $('.burger'), nav = $('#nav');
  if (b) b.addEventListener('click', function () { b.setAttribute('aria-expanded', nav.classList.toggle('open')); });

  // fixed footer reveal: main margin = footer height
  var foot = $('.foot'), main = $('main');
  function sizeFoot() { if (foot && main) main.style.marginBottom = foot.offsetHeight + 'px'; }
  sizeFoot(); window.addEventListener('resize', sizeFoot); window.addEventListener('load', sizeFoot);

  // ---------- stack: first card grows from full-bleed to card ----------
  // The backdrop (not a scaled copy of the content) expands, so nothing is rasterised at huge size and nothing flickers.
  var stack = $('.stack'), first = stack && $('.sc.first', stack), bg = first && $('.bg', first);
  if (stack && first && bg) {
    var upd = function () {
      if (reduce) { return; }
      var vh = window.innerHeight, r = first.getBoundingClientRect();
      var p = Math.min(Math.max(1 - (r.top - 84) / (vh * 0.9), 0), 1);
      var e = 1 - Math.pow(1 - p, 3);
      var ex = (1 - e) * Math.max(window.innerWidth, vh) * 0.7;
      bg.style.inset = (-ex).toFixed(1) + 'px';
      bg.style.borderRadius = (25 * e).toFixed(1) + 'px';
    };
    window.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd); upd();
  }

  // optional videos: fade in only if the file exists
  $$('.vid').forEach(function (v) {
    v.addEventListener('loadeddata', function () { v.classList.add('ok'); if (v.play) v.play().catch(function () {}); });
  });

  // stock-video playlist: crossfade through the clips that exist
  $$('.vlist').forEach(function (list) {
    var vids = $$('video', list), ready = [], cur = -1, timer = null, visible = true;
    function show(i) {
      if (!ready.length) return;
      var next = ready[i % ready.length];
      vids.forEach(function (v) { if (v !== next) v.classList.remove('on'); });
      try { next.currentTime = 0; next.play(); } catch (e) {}
      next.classList.add('on'); cur = i % ready.length;
      clearTimeout(timer);
      timer = setTimeout(function () { if (visible) show(cur + 1); else timer = setTimeout(arguments.callee, 1500); }, 5500);
    }
    vids.forEach(function (v) {
      v.addEventListener('loadeddata', function () { ready.push(v); if (ready.length === 1 && !reduce) show(0); });
      v.addEventListener('error', function () { v.remove(); });
    });
    new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting;
      vids.forEach(function (v) { if (!visible && v.pause) v.pause(); else if (visible && v.classList.contains('on')) v.play().catch(function () {}); });
    }, { threshold: 0.1 }).observe(list);
  });

  // header logo turns white over dark sections
  var hdr = $('.site-header'), ticking = false;
  function tint() {
    ticking = false;
    var els = document.elementsFromPoint(90, 40), dark = false;
    for (var i = 0; i < els.length; i++) {
      if (els[i].closest('.site-header')) continue;
      dark = !!els[i].closest('[data-dk]'); break;
    }
    hdr.classList.toggle('dark', dark);
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(tint); } }, { passive: true });
  window.addEventListener('resize', tint); tint();

  // piano stays clear of the last section (and therefore the footer's own keys)
  var lastSec = main && main.lastElementChild, pnl = $('.piano'), promo = $('#promo');
  if (lastSec && (pnl || promo)) {
    new IntersectionObserver(function (es) {
      if (pnl) pnl.classList.toggle('hide', es[0].isIntersecting);
      if (promo) promo.classList.toggle('hide', es[0].isIntersecting);
    }, { threshold: 0 }).observe(lastSec);
  }

  // CTA pop-up: dismissible for the session
  if (promo) {
    try { if (sessionStorage.getItem('promoX')) promo.classList.add('gone'); } catch (e) {}
    var px = $('.x', promo);
    if (px) px.addEventListener('click', function () {
      promo.classList.add('gone'); try { sessionStorage.setItem('promoX', '1'); } catch (e) {}
    });
  }

  // previous stack card's notes fade away as the next card slides in
  var cardsAll = $$('.sc');
  if (cardsAll.length > 1) {
    var fade = function () {
      var vh = window.innerHeight;
      for (var i = 0; i < cardsAll.length - 1; i++) {
        var top = cardsAll[i + 1].getBoundingClientRect().top;
        var f = 1 - Math.min(Math.max((vh * 0.95 - top) / (vh * 0.6), 0), 1);
        cardsAll[i].style.setProperty('--f', f.toFixed(3));
      }
    };
    window.addEventListener('scroll', fade, { passive: true }); window.addEventListener('resize', fade); fade();
  }

  // Approach: layered sound wave behind the pinned stage
  var wv = $('.pin .wave');
  if (wv) {
    var wc = wv.getContext('2d'), WW = 0, WH = 0, wdpr = Math.min(window.devicePixelRatio || 1, 2), wvis = true;
    var layers = [
      { a: 0.9, f: 0.0085, s: 0.0011, c: 'rgba(110,155,224,.52)', w: 1.8, p: 0 },
      { a: 0.65, f: 0.0125, s: -0.0016, c: 'rgba(110,155,224,.34)', w: 1.4, p: 1.7 },
      { a: 0.45, f: 0.019, s: 0.0021, c: 'rgba(160,190,240,.24)', w: 1.2, p: 3.1 },
      { a: 0.3, f: 0.03, s: -0.0027, c: 'rgba(160,190,240,.16)', w: 1, p: 4.6 }
    ];
    var wsize = function () {
      var r = wv.getBoundingClientRect(); WW = r.width; WH = r.height;
      wv.width = WW * wdpr; wv.height = WH * wdpr; wc.setTransform(wdpr, 0, 0, wdpr, 0, 0); wdraw(0);
    };
    var wdraw = function (t) {
      // Sound as drifting particles: dots ride slow waveforms, with fainter companions that swell and settle.
      wc.clearRect(0, 0, WW, WH);
      var mid = WH * 0.55, amp = WH * 0.15, step = 9;
      layers.forEach(function (L, li) {
        var r = 1.1 + (li === 0 ? 0.9 : li === 1 ? 0.5 : 0.2);
        wc.fillStyle = L.c.replace(/[\d.]+\)$/, function (m) { return Math.min(parseFloat(m) * 1.5, 0.8) + ')'; });
        for (var x = 0, i = 0; x <= WW; x += step, i++) {
          var env = 0.3 + 0.7 * Math.abs(Math.sin(x * 0.0016 + t * 0.0001 + L.p));     // slow swelling envelope
          var wave = Math.sin(x * L.f + t * L.s * 1.1 + L.p) * amp * L.a * env;
          var y = mid + wave;
          wc.beginPath(); wc.arc(x, y, r, 0, 6.2832); wc.fill();
          var drift = Math.sin(t * 0.00035 + i * 1.3 + L.p);
          wc.globalAlpha = 0.45;
          wc.beginPath(); wc.arc(x + drift * 2, y - wave * 0.28 + drift * 7, r * 0.75, 0, 6.2832); wc.fill();
          wc.beginPath(); wc.arc(x - drift * 2, y + wave * 0.28 - drift * 7, r * 0.75, 0, 6.2832); wc.fill();
          wc.globalAlpha = 1;
        }
      });
    };
    new IntersectionObserver(function (es) { wvis = es[0].isIntersecting; }, { threshold: 0 }).observe(wv);
    window.addEventListener('resize', wsize); wsize();
    if (!reduce) (function wloop(now) { if (wvis) wdraw(now); requestAnimationFrame(wloop); })(0);
  }

  // ---------- playable piano ----------
  var pn = $('.piano');
  if (pn) {
    var ac = null;
    function tone(semi) {
      try {
        ac = ac || new (window.AudioContext || window.webkitAudioContext)();
        var o = ac.createOscillator(), g = ac.createGain(), f = 130.81 * Math.pow(2, semi / 12);
        o.type = 'triangle'; o.frequency.value = f; o.connect(g); g.connect(ac.destination);
        var t = ac.currentTime; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.14, t + 0.01);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 1.1); o.start(t); o.stop(t + 1.15);
      } catch (e) {}
    }
    function build() {
      pn.innerHTML = '';
      var n = Math.max(12, Math.round(window.innerHeight / 34)), h = 100 / n;
      var offs = [0, 2, 4, 5, 7, 9, 11], blackAfter = { 0: 1, 1: 3, 3: 6, 4: 8, 5: 10 };
      for (var i = 0; i < n; i++) {
        var idx = n - 1 - i, oct = Math.floor(idx / 7), deg = idx % 7, semi = oct * 12 + offs[deg];
        var w = document.createElement('div'); w.className = 'w';
        w.style.top = (i * h) + '%'; w.style.height = h + '%'; w.dataset.s = semi; pn.appendChild(w);
        // black key sits on boundary above this white key if a black lies between deg and deg+1
        if (blackAfter[deg] !== undefined && i > 0) {
          var bk = document.createElement('div'); bk.className = 'b';
          bk.style.top = (i * h - h * 0.3) + '%'; bk.style.height = (h * 0.6) + '%'; bk.dataset.s = semi + 1; pn.appendChild(bk);
        }
      }
    }
    var play = function (e) {
      var k = e.target.closest('.w,.b'); if (!k) return;
      k.classList.add('on'); setTimeout(function () { k.classList.remove('on'); }, 160); tone(+k.dataset.s);
    };
    pn.addEventListener('pointerdown', play);
    build(); window.addEventListener('resize', build);
  }

  // ---------- approach pinned stepper ----------
  var st = $('#stepper');
  if (st) {
    var n2 = +st.dataset.steps, cur = -1;
    var strip = $('.strip', st), shapes = $$('.shape svg', st), hs = $$('.body h3', st), ps = $$('.body p', st), dots = $$('.dots i', st);
    var step = function (i) {
      if (i === cur) return; cur = i;
      strip.style.transform = 'translateY(-' + (i * 0.8) + 'em)';
      [shapes, hs, ps, dots].forEach(function (list) { list.forEach(function (el, k) { el.classList.toggle('on', k === i); }); });
    };
    var onS = function () {
      var r = st.getBoundingClientRect(), total = r.height - window.innerHeight;
      step(Math.floor(Math.min(Math.max(-r.top / total, 0), 0.999) * n2));
    };
    window.addEventListener('scroll', onS, { passive: true }); window.addEventListener('resize', onS); onS();
  }
})();
