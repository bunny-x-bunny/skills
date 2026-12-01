# What a native program's specification has to settle

A web page inherits its window, its text input, its zoom, its back button and its accessibility tree from the
browser. A native program owns all of them, and what its specification leaves out the toolkit decides by default —
differently on each platform. Each heading here is a decision to write down with the test that holds it, and most
are items in the registry (*move a dialog and resize it*, *change a key, never silently*).

## The window

- The smallest window it will be drawn at; the default; what a large screen gains. A pane's default as a share of
  the window between two bounds, not a constant.
- The order regions give way in as it shrinks, as **one pure function** from a size to each region's state and
  rectangle, swept by a test across every width. Below the minimum: scroll, never overlap.
- Scale: every layout test at 1.0 and 2.0 pixels a point, and at 1.5 on the default window. A reader's own zoom.
- What is remembered between runs — size, place, panes, the last document — and what is deliberately not.
- More than one window, or a second monitor, if the product has them: where a dialog opens, what follows focus.

## The platform's own furniture

- **Menus.** The bar and its menus as the platform draws them; every command reachable from one; a disabled row
  that says why. Context menus on what can be right-clicked.
- **Dialogs.** Moved, resized, never outside the window, closed by Esc; the platform's own for opening and saving
  files, which behave as the platform's and not the toolkit's.
- **The title bar**: the document's name, whether it is saved.
- **Drag and drop** from outside: what is taken, what is refused with a reason.
- **The clipboard**: what copy puts on it, in which formats.
- **Files**: associations, recent documents, what a double-click on a file does.

## Input

- **The keyboard reaches everything.** Every important action has a key, the rest are found by name in a command
  palette, and Tab reaches every control in reading order. The keymap is data (the registry's `keys`), dispatched
  in the order of focus.
- **One meaning in any one place.** The same key may mean two things on two surfaces only where they are the same
  idea. Nothing fires while a text field has focus.
- **The platform's keys are the platform's**: save, open, undo, quit, zoom. In a build that runs in a browser, list
  the chords the browser keeps and stop the ones the keymap binds.
- **Keys are the person's**: changed in settings, a clash never resolved silently, kept per person.
- Pointer: what a click, a double-click, a drag and the wheel mean in each view; how far a drag moves before it is
  one; what Esc does to a drag in flight. Touch and pen, where the product has them. Text input and its editor
  (an input method's composition is not a key).
- A target is big enough to hit: 24 by 24 points, or spaced as if it were (WCAG 2.2, 2.5.8).

## Time

Each is a budget and how it is held:

| | budget |
|---|---|
| a frame drawn | under half the display's frame |
| a gesture answered | the next frame, with no debounce |
| work on the frame | a few milliseconds, in units that are themselves bounded |
| long work | off the frame: a thread, a worker, a process — and the interface says which |
| progress | shown before the first unit of work finishes |
| a wait that may not end | bounded, then a reason |
| nothing to do | no frames drawn |

Three rules that budgets alone do not give. **A per-frame budget is not a bound when the unit of work is
unbounded**: the frame that starts a unit finishes it, so bound the unit at the largest configuration the product
offers. **A run in flight is not a mode**: edits are accepted and supersede it, and it can be stopped, which puts
back what was there. **A run reports**: progress is a message the work sends, not a field the interface reads.

Measure at the depth where it binds — the largest document, the most voices, the slowest machine supported — and
quote the configuration beside the figure.

## Documents and state

- What a document is: the recipe, the result, or both — and what a reopened one must reproduce. Where the engine
  has moved on and cannot, the file says which of *exact*, *different*, *unreadable* it is.
- A format with a version, read by every later version or refused with the reason.
- Undo: what a step is; that it survives a run; what is outside it.
- Autosave and recovery, where the product has them.
- Settings: per person or per project, and where kept on each platform. Never a person's preference in a project
  file, never a project's fact in a person's settings.

## Saying what it cannot do

- A refusal names what was asked, what stopped it and what the person can do next, as text a test can read.
- A control that cannot work here is drawn disabled and says why on hover.
- A number comes with its yardstick. A target is shown beside what came back.
- What is not built is drawn and says what it waits for.

## Accessibility

- **Every control has a name**, from the same string as its tooltip, in the platform's accessibility tree (UI
  Automation, AX, AT-SPI). A test that finds a control by name is finding it the way a screen reader does: a
  control a test cannot find is one a person cannot either. Painted views (a canvas, a timeline) put a node over
  each thing that can be acted on.
- Contrast: 4.5 to 1 for text, 3 to 1 for what carries meaning without it (WCAG 1.4.3, 1.4.11), computed from the
  tokens. Colour is never the only signal.
- Text survives 200% (1.4.4). Motion can be reduced. Focus is always visible.
- A high-contrast theme, where the platform has one.

## Edges of the platform

- The clock, threads, the filesystem and the environment each in one module, with a lint that says nothing else
  names them: what compiles on one target and panics on another is found by reading, not by building.
- Where a thing runs (a thread, the frame, a worker) is a value a test can set, never a compile-time branch that
  no test on this machine takes.
- The graphics backend, and what else on the machine can break it.
- Fonts: every character the interface writes has a glyph, held by a test — a missing glyph is drawn as a box and
  reported as nothing.

## Testing, natively

- **Drive it by name**: the toolkit's own harness over the accessibility tree where there is one (egui_kittest,
  Qt Test, XCUITest), the platform's automation where not (UI Automation, AT-SPI). Coordinates test the layout the
  test was written against.
- **Enter at the gesture, assert at the outcome**: in the document, in the sound, in the file.
- **Renders are for looks**: a kept image a surface at the default window, masked where things move, reviewed in
  the commit that changes it. A render says that something changed, never that it is right.
- **Never drive the real desktop from a test**: no system ports, no keys sent to whatever window is in front.

## Shipping, where it is in scope

Installing and updating, signing, the first run with nothing configured, what is sent anywhere and what is not,
and what the program does with no network. Each is a surface with states, and gets a section like any other.
