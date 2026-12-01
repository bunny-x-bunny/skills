# Drawing the product

A mockup here is HTML and CSS inside the document: the product's window drawn from the product's own tokens, with
real content, one state at a time. Not an image — an image cannot be bound to an item, cannot be searched, and
cannot be diffed — and not a prototype.

## What a mockup is for

- **To find what does not fit** before code: the longest real label in the narrowest column, the figure with its
  unit, six panes at the smallest window.
- **To fix a vocabulary**: which icon, which word, which key, the same everywhere.
- **To show state honestly**: what is built, what is drawn and waiting.

## The rules

**The product's tokens, and only those.** Everything inside `.app` takes its colour and its face from the
`product-tokens` block. The page around it has tokens of its own and follows the reader's theme; the mockup does
not — a dark tool stays dark on a light page. A product with two themes gives each a rule (`.app`, `.app.light`)
and shows the one that is harder to get right.

**Real content.** Real names, real numbers, real sentences from the engine: the refusal as it is actually worded,
the file as it is actually called. Where the content is a measurement, quote it with its yardstick. Placeholder
text hides exactly the faults a mockup exists to find.

**One state a figure, and the caption says which.** *Edit, while a simplify runs.* Draw the states that change
the layout or the meaning: empty, working, refused, the smallest window. Do not draw every hover.

**It does not behave.** No dragging, no opening menus, no state machine. A gesture is an item in the registry with
an outcome; the mockup shows the moment before or the moment after. The only things a mockup does are for reading:
it names what is under the pointer, and it opens an item's card.

**Shared chrome is written once.** A `<template>` for the title bar, the menu and toolbar, the page rail, the
status bar; each mockup takes it:

```html
<template id="t-top">
  <div class="toolbar">
    <span class="tb" data-part="library" data-act="view.library"><svg><use href="#i-library"/></svg>Library</span>
    <span class="tb" data-part="edit" data-act="view.edit"><svg><use href="#i-edit"/></svg>Edit</span>
    <span class="title" data-slot="doc"></span>
  </div>
</template>
…
<div data-use="t-top" data-on="edit" data-set-doc="Col du Galibier"></div>
```

`data-on` lights the parts it names, `data-off` dims them, `data-set-NAME` fills a slot.

**Every control that does something is bound.**

| attribute | gives the control |
|---|---|
| `data-act="edit.split"` | its tooltip and its key from the key table, and its item where the action names one |
| `data-item="edit.snap"` | its item's state: dimmed where not built, a second line in the tooltip, a card on click |
| `data-tip="Nothing to trim yet"` | words of its own, where this one state adds something |

Never write a key, a state or the canonical name of a control into the markup: each has one home.

**Unbuilt is drawn, never hidden.** The binding does it. The reader's switch in the rail rings every bound control
in its state's colour, which is the quickest way to see what a surface still lacks.

**Callouts live inside what they point at.** `<span class="cl">1</span>` in the region's own head, and a
`<ul class="clkey">` under the figure. A callout positioned over the figure drifts the moment the figure reflows.

**It reflows.** Columns are a grid with `minmax(0, 1fr)`, collapsing to one under a narrow window; anything wide
scrolls inside its own frame. The window itself has no `overflow:hidden`, or it clips every tooltip that reaches
past it.

## The kit

The template's stylesheet has the furniture every desktop program shares, all drawn from `--c-` tokens:

| class | is |
|---|---|
| `.app` | the window |
| `.titlebar`, `.menubar`, `.toolbar`, `.statusbar` | the bars; `.tb` a toolbar button, `.sep` a divider, `.grow` a spring |
| `.cols` (`.two`) | the columns under the bars; `.pane`, `.pane.r`, `.panehead`, `.panebody` |
| `.viewer`, `.vbody` | the main view, sunk |
| `.list` | rows, one `.on`, a figure in `.n` |
| `.insec` > `.h` + `.c` | an inspector's section, its head and its content |
| `.row` (label + `.val`), `.trk`, `.cb`, `.seg`, `.btn`, `.hint` | a field, a slider, a checkbox, a segmented choice, a button, a line of help |
| `.flyout` | a menu, positioned in the window: rows, `.on`, `.off`, a key in `.k`, `<hr>` |
| `.dialog` > `.dh` `.db` `.df` | a dialog: head, body, foot |
| `.meterbar` | progress |
| `.cl`, `.clkey` | a callout and its key |

Add to it for the product's own furniture, in the same way: a class, the product's tokens, nothing hard-coded.
Draw the platform's chrome the way the platform does — a Windows 11 menu is rounded, lit by a rounded fill, its
key at the right; a macOS sheet is not a Windows dialog — because the mockup is what the builder will copy.

## What is the product's own

The timeline, the canvas, the score, the node graph, the waveform: inline SVG beside the kit.

- For anything that shares an axis with HTML around it (a curve over a row of blocks), give the SVG
  `viewBox="0 0 100 H"` and `preserveAspectRatio="none"`, so an x of 55.6 and `left:55.6%` land on one pixel at
  every width. Strokes then need `vector-effect="non-scaling-stroke"`, and text cannot go inside it — labels are
  HTML positioned over it.
- A lane whose children are all absolutely positioned needs a height of its own, or it collapses to nothing.
- For notation, glyphs or anything with a reference font: subset the font the product ships and inline it as a
  data URI, so the shape in the document is the shape the program draws. Check the licence's naming rules for a
  subset.
- Draw from the product's real data where it is cheap: a real track's outline, a real plan's blocks. A drawing
  made by a script is fine; keep the script in the repository beside the document.

## Brighter than white

On a display in HDR, in a browser that reads gain maps (Chrome 137 and Safari 26 were the first), the page can
light a few things past its own white. Everywhere else the same markup draws as it always did: the rules sit
behind a class the script sets only where `(dynamic-range: high)` matches — the answer follows the window from one
display to another — and only **in the dark theme**: on light paper a thing brighter than the page is harder to
read, not easier, so the light theme has none and the switch says so. The reader's switch under the theme's has
three settings and is remembered: *full*; *soft*, which is the browser's own `dynamic-range-limit: constrained`
over the same swatches; and *off*.

| in the markup | lights |
|---|---|
| `class="hdr"` on an element | its fill |
| `class="hdr"` on a `path`, `line` or `circle` inside an `<svg>` | that stroke or fill: the script lays a layer over the drawing, masked to the shape |
| `class="hdr-text"` | a word on one line, white-hot: the script lays a fill over it, masked to the word as a canvas draws it in the word's own face |
| `data-hdr="good"`, `"warn"`, `"white"` on it or around it | another swatch than the accent |

Inside a mockup the light is the product's own, `--c-hdr`. The page's own views are lit without being asked:

- **every H1 and H2**, pure white at ten times, when each fits on one line — a canvas does not wrap, so a headline
  that wraps at the window's width stays plain until it fits again;
- **every badge** except *built*, dot and words, in its state's colour at ten times; *built* at two and a half, so
  that what is done still recedes, and *cut* not at all;
- **every meter bar's segments**, in the same colours at six times, so that a badge outshines the bar beside it;
- **every icon in the Icons section**, pure white at ten times: a fill over each, masked to the icon's own symbol;
- **every icon in the rail** — the links' and the switches' — pure white at four times, the same way;
- the headline figure in pure white at four times, and the chart's built line.

**What to light.** What should draw the eye first, and what the product itself would make brightest: the playhead,
the line being edited, a meter that is running, the one figure a section is about. Two or three things a surface.
Lit text is for a figure, never for a paragraph, and nothing that carries meaning may depend on it: most readers
will never see it.

**A swatch is made, not written.** Each is a 16-pixel JPEG of one colour with a gain map, as a data URI in a
custom property:

```text
python scripts/hdr_swatch.py '#4FA3B1' --boost 6      # prints url("data:image/jpeg;base64,…")
```

The colour is what a screen without HDR shows; the boost is how many times brighter one with the headroom shows
it, in linear light, and a display gives no more than the headroom it has. What a boost comes to was read off the
test card by a person, on a 1000-nit display whose white stood at 200:

| swatch | read |
|---|---|
| the plain colours, white among them | about 200 nits |
| white at 2 times | about 300 |
| white at 4 times | 1000, the display's peak |
| a green at 2.6 times, a teal at 3 | about 300 |
| the teal at 6 times | about 400 |

So white reaches the peak at four times, and a saturated colour, which has less light to multiply, wants six to
come to twice the page's white. The template's swatches are those — white at four, every colour at six, *built* at
two and a half — and, past what that display can show, ten for the headlines and the badges: the display clips to
its peak, and a brighter one shows more of the difference. One display's reading: where the product's people work on another, read the card there. Make
the product's swatch again whenever its accent changes — `--c-hdr` sits beside the product's tokens, not among
them, because the product does not read it.

**Two ways a lit fill silently comes out plain.** Found when a badge's colours did not all glow alike although every
state carried the same ten-times swatch (checked in the page), and found by sampling a capture, where lit comes out
pale and plain stays the colour. Each is deterministic, and neither warns:

- **A fractional width with `background-size: cover`.** A fill whose width has a fraction under a half is drawn
  plain: 50.1 to 50.4 pixels wide failed, 50.5 and 50.0 were lit. A badge is as wide as its word, so which badges
  glowed depended on their words, and on where in the page they stood. Size the swatch exactly:
  `background: var(--swatch) 0 0/100% 100% no-repeat`. `4096px` and `calc(100% + 2px)` were lit too; `cover` and a
  16-pixel repeating tile were not. A fraction in the position or the height did no harm.
- **A `border-radius` on the element that has the fill.** Square corners were lit and the same swatch with a radius
  was plain, whether on an element or a `::before`. Round the parent instead, with `overflow: hidden`, and give it a
  square child to carry the fill: that is how the badge's dot is lit. A pill filled in its own colour was tried and
  read no brighter, and has the same radius.

The test cards for this are one swatch against geometry and against sizing: they are the way to check a new shape
before it is relied on. A strip of one colour at fourteen boosts had four of them plain, in both orders, which looked
like a boost-dependent failure and was the position of those cells.

**Two limits of the layer over an SVG.** The drawing has to fill its parent (the layer is laid over the parent's
whole box), and a lit shape must not sit inside a transformed group: the mask copies the shape with its own
attributes and nothing above it.

**A fill, or a fill under a mask — never a background clipped to text.** On that display (Chromium 156) ten of
the card's eleven ways came out alike, swatch for swatch: a fill; one clipped round, in a layer of its own, faded,
blended or fixed; an image; a fill under an SVG mask and under a canvas one. `background-clip: text`, the obvious
way to light a word, was lit in two of its five cells and plain in three, and in the page it had left a figure
unlit and a badge's words darker than before. So a word is lit as a line is.

**It cannot be seen in a screenshot.** A capture is in standard range, so a render kept by a test shows the plain
colour. Look at it on the display itself, with HDR turned on in the system's settings — and before deciding what
to light, open `assets/hdr-test.html` there: eleven ways of lighting a thing against five swatches, each cell with
a name, and the browser's own answers at the top. What a person reports from it is the measurement;
`scripts/hdr_test_card.py OUT.html` makes it again.

## Beside the build

Once the product renders, keep a render of each surface from its own tests (a snapshot test's image, a headless
screenshot) and name it on the figure: `data-actual="shots/edit.png" data-actual-at="2026-03-02"`. The page then
offers the build under the mockup. Where they differ on purpose, the mockup is redrawn; where by accident, it is
a fault with a picture.

The images are files beside the document, not inlined: they change with every build, and the document should not.

## Looking at it

Open the file, every time, in both themes and at a narrow window, and hover the controls: a tooltip that names
*no action …* or *no item …* is a binding `check` also refuses. Read each mockup against its section's items: a
control with no item is scope nobody agreed to, and an item drawn nowhere is something the builder will have to
invent.
