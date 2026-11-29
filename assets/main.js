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

  // Approach: point-cloud landscape that swells like slow sound waves
  var wv = $('.proc .wave');
  if (wv) {
    var wc = wv.getContext('2d'), WW = 0, WH = 0, wdpr = Math.min(window.devicePixelRatio || 1, 2), wvis = true;
    var COLS = 110, ROWS = 36;
    var wsize = function () {
      var r = wv.getBoundingClientRect(); WW = r.width; WH = r.height;
      wv.width = WW * wdpr; wv.height = WH * wdpr; wc.setTransform(wdpr, 0, 0, wdpr, 0, 0); wdraw(0);
    };
    var wdraw = function (t) {
      wc.clearRect(0, 0, WW, WH);
      var hy = WH * 0.34, span = WH - hy, cols = WW < 700 ? 64 : COLS;
      for (var j = 0; j < ROWS; j++) {
        var z = (j + 1) / ROWS;                    // 0 far .. 1 near
        var p = Math.pow(z, 1.7);
        var ybase = hy + span * (0.04 + 0.96 * p) * 0.92;
        var spread = WW * (0.5 + 1.1 * p);          // rows widen toward the viewer
        var hs = (0.012 + 0.2 * p) * WH;            // swell height grows with proximity
        for (var i = 0; i < cols; i++) {
          var u = i / (cols - 1) - 0.5;
          var x = WW / 2 + u * spread;
          if (x < -10 || x > WW + 10) continue;
          // slow rolling terrain + a soft ripple travelling out from the centre
          var h = Math.sin(u * 5.2 + t * 0.00042 + z * 3.1) * 0.55
                + Math.sin(u * 11 - t * 0.00031 + z * 6.4) * 0.28
                + Math.sin(z * 9 - t * 0.00055) * 0.22;
          var d = Math.sqrt(u * u * 1.6 + (z - 0.5) * (z - 0.5));
          h += Math.sin(d * 14 - t * 0.0009) * Math.exp(-d * 2.4) * 0.9;
          var y = ybase - h * hs;
          var peak = Math.max(0, h) * 0.9;
          var a = Math.min(0.85, 0.1 + 0.45 * p + peak * 0.35);
          var rad = 0.5 + 1.6 * p + peak * 0.5;
          wc.fillStyle = peak > 0.55 ? 'rgba(225,236,255,' + a + ')' : 'rgba(130,168,232,' + a + ')';
          wc.beginPath(); wc.arc(x, y, rad, 0, 6.2832); wc.fill();
        }
      }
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


  // ---------- about hero: values, office-hours light, Chicago clock, roaming spotlight ----------
  (function () {
    var h = $('.ah'), w = $('.ahw'); if (!h || !w) return;
    var st = $('.ah-st', h), hr = $('[data-hrs]', h), vl = $('[data-val]', h), ch = $('[data-chi]', h), g = $('.ah-glow', w);
    var vals = ['01 · In harmony with you', '02 · Craft over shortcuts', '03 · Give back'];
    var fmt = null, parts = null;
    try {
      fmt = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', hour: 'numeric', minute: '2-digit', timeZoneName: 'short' });
      parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', weekday: 'short', hour: 'numeric', hourCycle: 'h23' });
    } catch (e) {}
    var DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    var hours = function () {
      if (!parts) return { on: false, txt: 'Mon–Fri 9–5 CT' };
      var o = {}; parts.formatToParts(new Date()).forEach(function (p) { o[p.type] = p.value; });
      var d = DAYS.indexOf(o.weekday), hh = +o.hour, wk = d >= 1 && d <= 5;
      if (wk && hh >= 9 && hh < 17) return { on: true, txt: 'Online now' };
      var next = (wk && hh < 9) ? 'today' : (d === 5 || d === 6 || d === 0) ? 'Monday' : 'tomorrow';
      return { on: false, txt: 'Offline · back ' + next + ' 9 AM' };
    };
    var vi = -1, t0 = performance.now();
    var tick = function () {
      var s = Math.floor((performance.now() - t0) / 1000), x = hours();
      st.classList.toggle('on', x.on); st.classList.toggle('off', !x.on); hr.textContent = x.txt;
      if (fmt) ch.textContent = fmt.format(new Date());
      var k = Math.floor(s / 4) % vals.length;
      if (k !== vi) { var first = vi < 0; vi = k; if (first) vl.textContent = vals[k]; else { vl.style.opacity = 0; setTimeout(function () { vl.textContent = vals[k]; vl.style.opacity = 1; }, 250); } }
    };
    vl.style.transition = 'opacity .25s';
    tick();
    if (reduce) { g.style.left = '30%'; g.style.top = '260px'; return; }
    setInterval(tick, 500);
    // spotlight: follows the pointer anywhere over the hero and the gradient block; roams on its own when idle
    var gx = 320, gy = 320, tx = 320, ty = 320, last = 0, px = 0, py = 0, has = false;
    var place = function () { var b = w.getBoundingClientRect(); tx = px - b.left; ty = py - b.top; };
    w.addEventListener('pointermove', function (e) { px = e.clientX; py = e.clientY; has = true; last = performance.now(); place(); });
    window.addEventListener('scroll', function () { if (has && performance.now() - last < 2500) place(); }, { passive: true });
    (function loop(now) {
      if (now - last > 2500) {
        var b = w.getBoundingClientRect();
        tx = b.width * (0.5 + 0.38 * Math.sin(now / 5200)); ty = b.height * (0.5 + 0.44 * Math.sin(now / 11000 + 1));
      }
      gx += (tx - gx) * 0.045; gy += (ty - gy) * 0.045; g.style.left = gx + 'px'; g.style.top = gy + 'px';
      requestAnimationFrame(loop);
    })(0);
  })();

  // ---------- who we help: playlist accordion ----------
  (function () {
    var items = $$('.pl-item[id]'); if (!items.length) return;
    var set = function (it, on) {
      if (on) it.setAttribute('data-open', ''); else it.removeAttribute('data-open');
      $('.pl-row', it).setAttribute('aria-expanded', on ? 'true' : 'false');
    };
    var open = function (it, scroll) {
      items.forEach(function (o) { set(o, o === it && !it.hasAttribute('data-open')); });
      var isOpen = it.hasAttribute('data-open');
      try { history.replaceState(null, '', isOpen ? '#' + it.id : location.pathname); } catch (e) {}
      if (isOpen && scroll) setTimeout(function () { it.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }, 120);
    };
    items.forEach(function (it) { $('.pl-row', it).addEventListener('click', function () { open(it, true); }); });
    var h = location.hash.slice(1), first = h && document.getElementById(h);
    if (first && first.classList.contains('pl-item')) { set(first, true); }
  })();


  // ---------- home: who we help video component ----------
  (function () {
    var stage = document.querySelector('.wv-stage'); if (!stage) return;
    var vids = [].slice.call(stage.querySelectorAll('.wv')), tabs = [].slice.call(document.querySelectorAll('.wv-tabs button')),
        pp = stage.querySelector('.wv-pp'), reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var cur = 0, paused = reduce, auto = !reduce, timer = null;
    function load(v) { var s = v.querySelector('source'); if (s && !s.src && s.dataset.src) { s.src = s.dataset.src; v.load(); } }
    function play(v) { if (paused) return; var p = v.play && v.play(); if (p && p.catch) p.catch(function () {}); }
    function show(i) {
      cur = i;
      vids.forEach(function (v, k) { var on = k === i; v.classList.toggle('on', on); if (on) { load(v); v.currentTime = 0; play(v); } else v.pause(); });
      tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); t.tabIndex = k === i ? 0 : -1; });
      var nx = vids[(i + 1) % vids.length]; if (nx) load(nx);
    }
    function sched() { clearTimeout(timer); if (auto && !paused) timer = setTimeout(function () { show((cur + 1) % vids.length); sched(); }, 7000); }
    tabs.forEach(function (t, k) {
      t.addEventListener('click', function () { auto = false; clearTimeout(timer); show(k); });
      t.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
        e.preventDefault(); var k2 = (k + d + tabs.length) % tabs.length; auto = false; clearTimeout(timer); show(k2); tabs[k2].focus();
      });
    });
    function setPaused(p) {
      paused = p; pp.setAttribute('aria-pressed', p ? 'true' : 'false'); pp.setAttribute('aria-label', p ? 'Play videos' : 'Pause videos');
      if (p) { vids.forEach(function (v) { v.pause(); }); clearTimeout(timer); } else { play(vids[cur]); sched(); }
    }
    pp.addEventListener('click', function () { setPaused(!paused); });
    setPaused(reduce); show(0); sched();
  })();
})();
