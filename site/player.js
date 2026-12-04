/* One audio element for the whole page, a fixed player bar, and a row per track. A row's play button toggles it; clicking or keying on a strip
   (in a row or in the bar) seeks. Loop one track, or play on down the same list. Space toggles when focus is not on a control. */
(function () {
  var a = new Audio(); a.preload = 'none'; a.loop = true;
  var cur = null, raf = 0, $ = function (id) { return document.getElementById(id); };
  var bar = $('bar'), bPlay = $('bar-play'), bTitle = $('bar-title'), bSub = $('bar-sub'), bCur = $('bar-cur'), bDur = $('bar-dur'),
      bSeek = $('bar-seek'), bMode = $('bar-mode'), bVol = $('bar-vol');
  function fmt(s) { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); }
  function dur(r) { return (isFinite(a.duration) && a.duration) || +r.dataset.dur || 1; }
  function btn(r) { return r.querySelector('.pl'); }
  function setOn(r, on) { r.classList.toggle('on', on); btn(r).setAttribute('aria-pressed', on ? 'true' : 'false'); }
  function paint() {
    if (!cur) return;
    var d = dur(cur), f = Math.min(1, a.currentTime / d) * 100 + '%';
    cur.querySelector('.head').style.left = f; cur.querySelector('.strip').setAttribute('aria-valuenow', Math.round(a.currentTime));
    bSeek.querySelector('.head').style.left = f; bSeek.setAttribute('aria-valuenow', Math.round(a.currentTime));
    bCur.textContent = fmt(a.currentTime); bDur.textContent = fmt(d);
  }
  function tick() { paint(); raf = requestAnimationFrame(tick); }
  function load(r) {
    var src = r.dataset.play;
    if (cur && cur !== r) { setOn(cur, false); cur.querySelector('.head').style.left = '0'; }
    cur = r;
    if (a.getAttribute('data-src') !== src) { a.src = src; a.setAttribute('data-src', src); }
    bar.hidden = false; document.body.classList.add('has-bar');
    bTitle.textContent = r.dataset.title; bSub.textContent = r.dataset.game + ' · ' + r.dataset.cue;
    bSeek.style.backgroundImage = 'url(' + r.dataset.strip + ')'; bSeek.setAttribute('aria-valuemax', Math.round(+r.dataset.dur));
    if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({ title: r.dataset.title, artist: 'Minecraft Mod Music', album: r.dataset.game });
  }
  function toggle(r) { if (cur === r && !a.paused) { a.pause(); return; } load(r); a.play(); }
  function seekTo(r, f) {
    load(r);
    var go = function () { a.currentTime = f * dur(r); a.play(); paint(); };
    if (a.readyState > 0) go(); else { a.addEventListener('loadedmetadata', go, { once: true }); a.load(); }
  }
  function frac(el, e) { var b = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - b.left) / b.width)); }
  a.addEventListener('play', function () { if (cur) setOn(cur, true); bPlay.setAttribute('aria-pressed', 'true'); cancelAnimationFrame(raf); tick(); });
  a.addEventListener('pause', function () { if (cur) setOn(cur, false); bPlay.setAttribute('aria-pressed', 'false'); cancelAnimationFrame(raf); paint(); });
  a.addEventListener('loadedmetadata', paint);
  a.addEventListener('ended', function () {                     // only fires when looping is off
    if (!cur) return;
    var rows = Array.prototype.slice.call(cur.parentElement.querySelectorAll('.row')), i = rows.indexOf(cur);
    var next = rows[(i + 1) % rows.length];
    if (next && next !== cur) { setOn(cur, false); load(next); a.play(); }
  });
  function setLoop(on) { a.loop = on; bMode.setAttribute('aria-pressed', on ? 'true' : 'false'); bMode.textContent = on ? 'Loop' : 'Play on'; }
  bMode.addEventListener('click', function () { setLoop(!a.loop); });
  bVol.addEventListener('input', function () { a.volume = +bVol.value; });
  bPlay.addEventListener('click', function () { if (cur) { if (a.paused) a.play(); else a.pause(); } });
  document.addEventListener('click', function (e) {
    var p = e.target.closest('.pl'); if (p) { toggle(p.closest('.row')); return; }
    var s = e.target.closest('.strip'); if (s) { seekTo(s.closest('.row'), frac(s, e)); return; }
    if (e.target.closest('#bar-seek') && cur) { a.currentTime = frac(bSeek, e) * dur(cur); paint(); return; }
    if (e.target.closest('#play-first')) { var r = document.querySelector('.row'); if (r) toggle(r); }
  });
  document.addEventListener('keydown', function (e) {
    var t = e.target, s = t.closest && (t.closest('.strip') || t.closest('#bar-seek'));
    if (s) {
      var r = s.closest('.row') || cur;
      if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (r) toggle(r); }
      else if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && cur) { e.preventDefault(); a.currentTime = Math.max(0, a.currentTime + (e.key === 'ArrowRight' ? 5 : -5)); paint(); }
      return;
    }
    if (e.key === ' ' && cur && !/^(INPUT|BUTTON|A|TEXTAREA|SELECT)$/.test(t.tagName)) { e.preventDefault(); if (a.paused) a.play(); else a.pause(); }
  });
})();
