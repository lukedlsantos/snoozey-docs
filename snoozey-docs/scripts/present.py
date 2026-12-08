#!/usr/bin/env python3
"""Make a presenter version of a finished slide deck.

Usage:
  python3 present.py DECK.html [OUT.html]

The deck is an HTML file whose <body class="deck"> holds <section class="slide">
children, styled by a stylesheet linked in the head, with the slide size in
the CSS variables --d-w and --d-h (default 1280x720).

The output (default <stem>-interactive.html next to the deck) shows one slide
at a time, scaled to fit the window:
  Next / Back      buttons, arrow keys, Space (Shift+Space goes back),
                   PageUp / PageDown, Home / End, or a swipe
  F                full screen
  #3 in the URL    opens slide 3, and the URL follows the current slide
Headings, cards, .step boxes and list items fade and slide up as a slide
opens (staggered 60 ms; off when the viewer prefers reduced motion).
Elements with a data-count attribute count up to their number.

The <html> element gets class="deck", so the stylesheet always shows the full
slide here and never the stacked phone layout. Relative stylesheet, icon and
image paths are rewritten when OUT is in another folder. Nothing is fetched
from the internet. Always edit the deck itself and run this again.
"""
import os, re, sys
from pathlib import Path

MARK = "data-presenter"
SLIDE_RE = re.compile(r"<section\b[^>]*\bclass\s*=\s*[\"'][^\"']*\bslide\b", re.I)

STYLE = """
<style data-presenter>
html.deck, html.deck body.deck { height: 100%; margin: 0; overflow: hidden; }
html.deck body.deck { position: relative; touch-action: pan-y; }
html.deck body.deck > .slide {
  position: absolute; top: 50%; left: 50%; margin: 0 !important;
  width: var(--d-w, 1280px); height: var(--d-h, 720px); box-sizing: border-box;
  transform: translate(-50%, -50%) scale(var(--pz-scale, 1)); transform-origin: center center;
  visibility: hidden; opacity: 0; transition: opacity .25s ease, visibility 0s linear .25s;
}
html.deck body.deck > .slide.pz-current { visibility: visible; opacity: 1; transition: opacity .25s ease; }
.pz-bar { position: fixed; left: 0; top: 0; height: 3px; width: 0; background: currentColor; opacity: .55;
  transition: width .3s ease; z-index: 20; }
.pz-controls { position: fixed; left: 50%; bottom: 12px; transform: translateX(-50%); z-index: 20;
  display: flex; align-items: center; gap: 6px; padding: 4px; border-radius: 999px;
  background: rgba(20, 20, 20, .72); color: #fff; font: 500 13px/1 system-ui, -apple-system, sans-serif;
  opacity: .25; transition: opacity .2s ease; }
.pz-controls:hover, .pz-controls:focus-within, body.pz-moved .pz-controls { opacity: 1; }
.pz-controls button { appearance: none; border: 0; background: transparent; color: inherit; font: inherit;
  padding: 8px 12px; border-radius: 999px; cursor: pointer; }
.pz-controls button:hover, .pz-controls button:focus-visible { background: rgba(255, 255, 255, .16); outline: none; }
.pz-controls button:disabled { opacity: .35; cursor: default; }
.pz-count { min-width: 56px; text-align: center; font-variant-numeric: tabular-nums; }
html.deck .pz-anim { opacity: 0; transform: translateY(14px); }
html.deck .pz-anim.pz-go { opacity: 1; transform: none;
  transition: opacity .45s ease var(--pz-delay, 0ms), transform .45s ease var(--pz-delay, 0ms); }
@media (prefers-reduced-motion: reduce) {
  html.deck .pz-anim { opacity: 1; transform: none; transition: none; }
  html.deck body.deck > .slide { transition: none; }
}
@media print {
  html.deck, html.deck body.deck { height: auto; overflow: visible; }
  html.deck body.deck > .slide { position: relative; top: auto; left: auto; transform: none;
    visibility: visible; opacity: 1; break-after: page; }
  html.deck .pz-anim { opacity: 1; transform: none; }
  .pz-bar, .pz-controls { display: none; }
}
</style>
"""

SCRIPT = """
<div class="pz-bar" aria-hidden="true" data-presenter></div>
<nav class="pz-controls" aria-label="Slide controls" data-presenter>
  <button type="button" class="pz-back" aria-label="Previous slide">Back</button>
  <span class="pz-count" aria-live="polite"></span>
  <button type="button" class="pz-next" aria-label="Next slide">Next</button>
  <button type="button" class="pz-full" aria-label="Full screen (F)">Full screen</button>
</nav>
<script data-presenter>
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('body.deck > .slide'));
  if (!slides.length) return;
  var root = document.documentElement, body = document.body;
  var bar = document.querySelector('.pz-bar'), count = document.querySelector('.pz-count');
  var back = document.querySelector('.pz-back'), next = document.querySelector('.pz-next');
  var full = document.querySelector('.pz-full');
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var current = -1, ANIM = 'h1, h2, h3, h4, .card, .step, li', STAGGER = 60;

  function fit() {
    var s = slides[0], w = s.offsetWidth || 1280, h = s.offsetHeight || 720;
    var scale = Math.min((window.innerWidth - 24) / w, (window.innerHeight - 64) / h);
    root.style.setProperty('--pz-scale', Math.max(scale, 0.1).toFixed(4));
  }

  function animTargets(slide) {
    var all = Array.prototype.slice.call(slide.querySelectorAll(ANIM));
    return all.filter(function (el) {
      for (var p = el.parentElement; p && p !== slide; p = p.parentElement) {
        if (all.indexOf(p) !== -1) return false;
      }
      return true;
    }).slice(0, 40);
  }

  function countUp(el) {
    var text = el.getAttribute('data-pz-text') || el.textContent;
    el.setAttribute('data-pz-text', text);
    var m = text.match(/-?[\\d,]*\\.?\\d+/);
    if (!m) return;
    var attr = el.getAttribute('data-count');
    var target = attr && !isNaN(parseFloat(attr)) ? parseFloat(attr) : parseFloat(m[0].replace(/,/g, ''));
    var decimals = (m[0].split('.')[1] || '').length, commas = m[0].indexOf(',') !== -1;
    var before = text.slice(0, m.index), after = text.slice(m.index + m[0].length);
    function show(v) {
      var s = v.toFixed(decimals);
      if (commas) s = Number(s).toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
      el.textContent = before + s + after;
    }
    if (still) { show(target); return; }
    var start = null, ms = 900;
    function step(t) {
      if (start === null) start = t;
      var k = Math.min((t - start) / ms, 1), eased = 1 - Math.pow(1 - k, 3);
      show(target * eased);
      if (k < 1) requestAnimationFrame(step);
    }
    show(0);
    requestAnimationFrame(step);
  }

  function enter(slide) {
    if (still) return;
    animTargets(slide).forEach(function (el, i) {
      el.classList.add('pz-anim');
      el.classList.remove('pz-go');
      el.style.setProperty('--pz-delay', (i * STAGGER) + 'ms');
    });
    void slide.offsetWidth;
    slide.querySelectorAll('.pz-anim').forEach(function (el) { el.classList.add('pz-go'); });
  }

  function go(n, fromHash) {
    n = Math.max(0, Math.min(slides.length - 1, n));
    if (n === current) return;
    if (current >= 0) slides[current].classList.remove('pz-current');
    current = n;
    var slide = slides[n];
    slide.classList.add('pz-current');
    enter(slide);
    slide.querySelectorAll('[data-count]').forEach(countUp);
    count.textContent = (n + 1) + ' / ' + slides.length;
    bar.style.width = ((n + 1) / slides.length * 100) + '%';
    back.disabled = n === 0;
    next.disabled = n === slides.length - 1;
    if (!fromHash && history.replaceState) history.replaceState(null, '', '#' + (n + 1));
  }

  function fromHash() {
    var n = parseInt((location.hash || '').replace('#', ''), 10);
    return isNaN(n) ? 0 : n - 1;
  }

  function toggleFull() {
    if (document.fullscreenElement) { document.exitFullscreen && document.exitFullscreen(); }
    else if (root.requestFullscreen) { root.requestFullscreen().catch(function () {}); }
  }

  back.addEventListener('click', function () { go(current - 1); });
  next.addEventListener('click', function () { go(current + 1); });
  full.addEventListener('click', toggleFull);
  window.addEventListener('hashchange', function () { go(fromHash(), true); });
  window.addEventListener('resize', fit);
  document.addEventListener('keydown', function (e) {
    var tag = (e.target && e.target.tagName) || '';
    if (/INPUT|TEXTAREA|SELECT/.test(tag) || e.metaKey || e.ctrlKey || e.altKey) return;
    var k = e.key;
    if (k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown' || (k === ' ' && !e.shiftKey)) { go(current + 1); }
    else if (k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp' || (k === ' ' && e.shiftKey)) { go(current - 1); }
    else if (k === 'Home') { go(0); }
    else if (k === 'End') { go(slides.length - 1); }
    else if (k === 'f' || k === 'F') { toggleFull(); }
    else { return; }
    e.preventDefault();
  });
  var sx = null, sy = null;
  document.addEventListener('touchstart', function (e) {
    sx = e.touches[0].clientX; sy = e.touches[0].clientY;
  }, { passive: true });
  document.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) go(current + (dx < 0 ? 1 : -1));
    sx = sy = null;
  }, { passive: true });
  var idle;
  document.addEventListener('mousemove', function () {
    body.classList.add('pz-moved');
    clearTimeout(idle);
    idle = setTimeout(function () { body.classList.remove('pz-moved'); }, 1800);
  });

  fit();
  go(fromHash(), true);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
})();
</script>
"""


def add_deck_class(text):
    m = re.search(r"<html\b[^>]*>", text, re.I)
    if not m:
        return '<html class="deck">' + text
    tag = m.group(0)
    cls = re.search(r"\bclass\s*=\s*([\"'])(.*?)\1", tag, re.I | re.S)
    if cls:
        names = cls.group(2).split()
        if "deck" in names:
            return text
        new_tag = tag[:cls.start(2)] + " ".join(names + ["deck"]) + tag[cls.end(2):]
    else:
        new_tag = tag[:-1].rstrip("/").rstrip() + ' class="deck">'
    return text[:m.start()] + new_tag + text[m.end():]


def is_relative(url):
    return bool(url) and not re.match(r"^([a-z][a-z0-9+.-]*:|//|#|/)", url, re.I)


def rewrite_paths(text, src_dir, out_dir):
    """Point relative link hrefs and image/media srcs at the deck's folder from out_dir."""
    if src_dir.resolve() == out_dir.resolve():
        return text

    def fix(url):
        if not is_relative(url):
            return url
        path, rest = re.match(r"([^?#]*)(.*)", url, re.S).groups()
        target = os.path.relpath((src_dir / path).resolve(), out_dir.resolve())
        return target.replace(os.sep, "/") + rest

    def tag(m):
        whole = m.group(0)
        attr = "href" if m.group(1).lower() == "link" else "src"
        return re.sub(r"(\b%s\s*=\s*)([\"'])(.*?)\2" % attr,
                      lambda a: a.group(1) + a.group(2) + fix(a.group(3)) + a.group(2), whole, flags=re.I | re.S)

    return re.sub(r"<(link|img|source|video|audio|script)\b[^>]*>", tag, text, flags=re.I)


def build(text, src_path, out_path):
    """Return the presenter HTML for a deck's source text."""
    if not SLIDE_RE.search(text):
        raise ValueError("no <section class=\"slide\"> found")
    if MARK in text:
        raise ValueError("this file is already a presenter version; run present.py on the deck itself")
    text = rewrite_paths(text, Path(src_path).parent, Path(out_path).parent)
    text = add_deck_class(text)
    head_end = re.search(r"</head\s*>", text, re.I)
    text = text[:head_end.start()] + STYLE + text[head_end.start():] if head_end else STYLE + text
    body_end = None
    for body_end in re.finditer(r"</body\s*>", text, re.I):
        pass
    if body_end:
        return text[:body_end.start()] + SCRIPT + text[body_end.start():]
    return text + SCRIPT


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help") or len(argv) > 2:
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 1
    src = Path(argv[0]).expanduser()
    if not src.is_file():
        print(f"Deck not found: {src}", file=sys.stderr)
        return 1
    out = Path(argv[1]).expanduser() if len(argv) > 1 else src.with_name(f"{src.stem}-interactive.html")
    if out.resolve() == src.resolve():
        print("OUT must be a different file from the deck.", file=sys.stderr)
        return 1
    try:
        html_out = build(src.read_text(encoding="utf-8"), src, out)
    except ValueError as err:
        print(f"{src.name}: {err}.", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_out, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
