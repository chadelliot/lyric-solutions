(function () {
  // reveal on scroll
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });

  // mobile nav
  var b = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (b) b.addEventListener('click', function () {
    var o = nav.classList.toggle('open'); b.setAttribute('aria-expanded', o);
  });

  // scroll-driven approach stage
  var sec = document.getElementById('approach-scroll');
  if (!sec) return;
  var track = sec.querySelector('.blue-track');
  var strips = sec.querySelectorAll('.strip');
  var notes = sec.querySelectorAll('.stage-note');
  var dots = sec.querySelectorAll('.d');
  var n = parseInt(sec.dataset.steps, 10), cur = -1;

  function set(i) {
    if (i === cur) return; cur = i;
    strips.forEach(function (s) { s.style.transform = 'translateX(-' + (i * 100) + '%)'; });
    notes.forEach(function (el, k) {
      el.classList.toggle('on', k === i);
      el.classList.toggle('past', k < i);
    });
    dots.forEach(function (d, k) { d.classList.toggle('on', k === i); });
  }
  function onScroll() {
    var r = track.getBoundingClientRect();
    var total = r.height - window.innerHeight;
    var p = Math.min(Math.max(-r.top / total, 0), 0.999);
    set(Math.floor(p * n));
  }
  // number strip widths are em-based; head/text are 100% based
  strips.forEach(function (s, idx) { if (idx === 0) s.dataset.em = '1'; });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  set(0); onScroll();
})();
