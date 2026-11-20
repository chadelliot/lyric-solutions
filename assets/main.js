(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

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

  // ---------- line-field canvas ----------
  var cv = $('#wave');
  if (cv) {
    var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    var mx = -999, my = -999, tmx = -999, visible = true, t0 = performance.now();
    var gap = 44;
    function resize() {
      var r = cv.getBoundingClientRect(); W = r.width; H = r.height;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); draw(0);
    }
    function draw(t) {
      ctx.clearRect(0, 0, W, H);
      ctx.lineWidth = 1.2; ctx.strokeStyle = 'rgba(11,15,26,.16)';
      var n = Math.ceil(W / gap) + 2;
      for (var i = 0; i < n; i++) {
        var x0 = i * gap - gap / 2;
        ctx.beginPath();
        for (var y = 0; y <= H; y += 14) {
          var dx = Math.sin(y * 0.006 + i * 0.5 + t * 0.0006) * 5;
          var dy = y - my, dxm = x0 - mx, d2 = dxm * dxm + dy * dy;
          var pull = Math.exp(-d2 / 26000) * 34;
          dx += (mx - x0) / (Math.abs(mx - x0) + 1) * -pull;
          if (y === 0) ctx.moveTo(x0 + dx, y); else ctx.lineTo(x0 + dx, y);
        }
        ctx.stroke();
      }
    }
    var hero = cv.parentElement;
    hero.addEventListener('mousemove', function (e) {
      var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top;
    });
    hero.addEventListener('mouseleave', function () { mx = -999; my = -999; });
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; }, { threshold: 0 }).observe(hero);
    window.addEventListener('resize', resize); resize();
    if (!reduce) (function loop(now) { if (visible) draw(now - t0); requestAnimationFrame(loop); })(0);
  }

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
  var lastSec = main && main.lastElementChild, pnl = $('.piano');
  if (lastSec && pnl) {
    new IntersectionObserver(function (es) { pnl.classList.toggle('hide', es[0].isIntersecting); }, { threshold: 0 }).observe(lastSec);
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
