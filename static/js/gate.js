// دەروازەی ئەنیمەیشن: دەستپێک (یەکەم جار) + گواستنەوە تەنیا لە دوگمەکانی بەشی سەرەوە (nav)
(function () {
  var h = document.documentElement, gate = document.getElementById('gate'), busy = false, S;
  try { S = sessionStorage; } catch (e) { S = null; }
  if (!gate) return;
  function openGate(delay, intro) {
    setTimeout(function () {
      h.classList.add('gate-open');
      setTimeout(function () { h.classList.remove('gate-on', 'gate-intro', 'gate-open'); }, intro ? 1250 : 750);
    }, delay);
  }
  if (h.classList.contains('gate-on')) {
    var intro = h.classList.contains('gate-intro');
    if (S) { S.setItem('spm_intro', '1'); S.removeItem('spm_t'); }
    void gate.offsetWidth;
    if (intro && document.readyState !== 'complete') window.addEventListener('load', function () { openGate(1500, true); });
    else openGate(intro ? 1500 : 60, intro);
  }
  function go(fn) {
    if (busy) return; busy = true;
    if (S) S.setItem('spm_t', '1');
    h.classList.add('gate-on', 'gate-open'); void gate.offsetWidth; h.classList.remove('gate-open');
    setTimeout(fn, 680);
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('nav a[href]');
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank' || a.hasAttribute('download')) return;
    var u = new URL(a.href, location.href);
    if (u.protocol.indexOf('http') !== 0 || u.origin !== location.origin) return;
    if (u.pathname === location.pathname && u.search === location.search && u.hash) return;
    e.preventDefault(); go(function () { location.href = a.href; });
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted) { busy = false; h.classList.remove('gate-on', 'gate-open', 'gate-intro'); } });
})();
