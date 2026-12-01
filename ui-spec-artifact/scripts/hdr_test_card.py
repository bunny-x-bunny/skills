"""The skill's HDR test card: every way a page can try to light something, against five swatches, each cell with
a name to report. A capture cannot show HDR, so the card is read by a person on the display itself.
    python hdr_test_card.py OUT.html"""
import base64
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdr_swatch  # noqa: E402

SWATCHES = (("1", "white x4", "#FFFFFF", 4.0), ("2", "white x2", "#FFFFFF", 2.0), ("3", "green x2.6", "#63C08B", 2.6),
            ("4", "teal x3", "#58C4D0", 3.0), ("5", "teal x6", "#58C4D0", 6.0))


def uri(colour, boost):
    return "data:image/jpeg;base64," + base64.b64encode(hdr_swatch.swatch(colour, boost)).decode()


css_vars = "".join('--s%s:url("%s");--p%s:%s;' % (n, uri(c, b), n, c) for n, _, c, b in SWATCHES)
ROWS = (
    ("A", "the plain colour: nothing here is lit", "plain"),
    ("B", "a fill", "fill"),
    ("C", "a fill, clipped round (overflow hidden)", "round"),
    ("D", "a fill in a layer of its own (will-change)", "layer"),
    ("E", "a fill at opacity .999", "faded"),
    ("F", "a fill under mix-blend-mode", "blend"),
    ("G", "an &lt;img&gt; of the swatch", "img"),
    ("H", "a fill under an SVG mask (a line)", "line"),
    ("I", "a fill under a canvas mask (a word)", "word"),
    ("J", "a background clipped to text", "clip"),
    ("K", "a fill inside position: fixed", "fixed"),
)
cells = []
for letter, what, kind in ROWS:
    cells.append('<div class="what"><b>%s</b> %s</div>' % (letter, what))
    for n, name, colour, boost in SWATCHES:
        cells.append('<div class="cell %s" data-n="%s" data-name="%s%s"><span>%s%s</span></div>' % (kind, n, letter, n, letter, n))
head = '<div class="what"></div>' + "".join('<div class="col"><b>%s</b> %s</div>' % (n, name) for n, name, _, _ in SWATCHES)

page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>HDR test card</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<style>
/* Made by the skill's own generator from scripts/hdr_swatch.py. Read it on the display, never from a capture. */
:root{%(vars)s}
*{box-sizing:border-box}
body{margin:0;padding:28px 32px 60px;background:#111413;color:#E6E9E4;font:14px/1.5 "Segoe UI",system-ui,sans-serif}
h1{font:600 26px/1.2 Georgia,serif;margin:0 0 6px}
p{max-width:78ch;color:#A0A8A1;margin:0 0 10px}
code{font-family:Consolas,ui-monospace,monospace;font-size:.9em;color:#E6E9E4}
#env{font:12px Consolas,ui-monospace,monospace;color:#A0A8A1;margin:14px 0 22px;white-space:pre-wrap}
.grid{display:grid;grid-template-columns:minmax(220px,1.6fr) repeat(5,minmax(96px,1fr));gap:10px 12px;align-items:center;max-width:1180px}
.what{font-size:13px;color:#A0A8A1}.what b,.col b{color:#E6E9E4;font:600 13px Consolas,ui-monospace,monospace;margin-right:6px}
.col{font-size:12px;color:#A0A8A1}
.cell{height:44px;position:relative;display:grid;place-items:center;font:700 22px/1 Georgia,serif}
.cell span{position:relative;z-index:1}
[data-n="1"]{--s:var(--s1);--p:var(--p1)} [data-n="2"]{--s:var(--s2);--p:var(--p2)} [data-n="3"]{--s:var(--s3);--p:var(--p3)}
[data-n="4"]{--s:var(--s4);--p:var(--p4)} [data-n="5"]{--s:var(--s5);--p:var(--p5)}
.plain{background:var(--p);color:#111413}
.fill,.layer,.faded,.blend,.fixed>i{background:var(--s) 0 0/100%% 100%% no-repeat;color:#111413}
.round{color:#111413;overflow:hidden;border-radius:22px}
.round::before{content:"";position:absolute;inset:0;background:var(--s) 0 0/100%% 100%% no-repeat}
.layer{will-change:transform}
.faded{opacity:.999}
.blend{mix-blend-mode:screen}
.img img{position:absolute;inset:0;width:100%%;height:100%%}
.img{color:#111413}
.line i,.word i{position:absolute;inset:0;background:var(--s) 0 0/100%% 100%% no-repeat;-webkit-mask:var(--m) center/100%% 100%% no-repeat;mask:var(--m) center/100%% 100%% no-repeat}
.line span,.word span{visibility:hidden}
.clip span{background:var(--s) 0 0/100%% 100%% no-repeat;-webkit-background-clip:text;background-clip:text;color:transparent}
.fixed>i{position:absolute;inset:0}
.fixed span{color:#111413}
#pin{position:fixed;right:16px;bottom:16px;width:150px;height:44px;display:grid;place-items:center;font:700 16px Georgia,serif;color:#111413;
  background:var(--s1) 0 0/100%% 100%% no-repeat}
</style>
</head>
<body>
<h1>HDR test card</h1>
<p>Each cell tries one way of lighting a thing with one swatch. Row <b>A</b> is the plain colour and is never lit: a
cell that is lit is plainly brighter than the <b>A</b> above it, and the first column should be far brighter than this
page's white text. Report the cells that are lit by name (<code>B1</code>, <code>H4</code> …), and which are no brighter
than row A. A screenshot is in standard range and shows nothing: look at the display.</p>
<p>Row <b>K</b> repeats the fill inside a fixed box, and the box at the bottom right of the window is a fixed fill of its
own: say whether it is lit too.</p>
<div id="env"></div>
<div class="grid">
%(head)s
%(cells)s
</div>
<div id="pin" data-n="1">fixed</div>
<script>
(() => {
  const q = (s) => window.matchMedia && matchMedia(s).matches;
  document.getElementById("env").textContent = [
    navigator.userAgent,
    "dynamic-range: high = " + q("(dynamic-range: high)") + "   video-dynamic-range: high = " + q("(video-dynamic-range: high)"),
    "dynamic-range-limit supported = " + (window.CSS && CSS.supports("dynamic-range-limit", "no-limit")) + "   colour depth = " + screen.colorDepth
      + "   pixel ratio = " + devicePixelRatio + "   prefers dark = " + q("(prefers-color-scheme: dark)"),
  ].join("\\n");
  const url = (n) => getComputedStyle(document.documentElement).getPropertyValue("--s" + n).trim().slice(5, -2);
  for (const c of document.querySelectorAll(".img")) { const i = new Image(); i.src = url(c.dataset.n); i.alt = ""; c.prepend(i); }
  for (const c of document.querySelectorAll(".fixed")) c.prepend(document.createElement("i"));
  for (const c of document.querySelectorAll(".line")) {
    const svg = "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 44' preserveAspectRatio='none'><path d='M2 36C20 4 34 40 50 22S80 6 98 30' fill='none' stroke='#fff' stroke-width='5' vector-effect='non-scaling-stroke'/></svg>";
    const i = document.createElement("i");
    i.style.setProperty("--m", 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")');
    c.prepend(i);
  }
  for (const c of document.querySelectorAll(".word")) {
    const r = c.getBoundingClientRect(), d = devicePixelRatio || 1, canvas = document.createElement("canvas");
    canvas.width = Math.round(r.width * d); canvas.height = Math.round(r.height * d);
    const ctx = canvas.getContext("2d");
    ctx.scale(canvas.width / r.width, canvas.height / r.height);
    ctx.font = "700 22px Georgia, serif"; ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(c.dataset.name, r.width / 2, r.height / 2);
    const i = document.createElement("i");
    i.style.setProperty("--m", 'url("' + canvas.toDataURL() + '")');
    c.prepend(i);
  }
})();
</script>
</body>
</html>
""" % {"vars": css_vars, "head": head, "cells": "\n".join(cells)}
io.open(sys.argv[1], "w", encoding="utf-8", newline="\n").write(page)
print(sys.argv[1], len(page.encode("utf-8")), "bytes")
