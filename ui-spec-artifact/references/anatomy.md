# The sections, and what each has to contain

The template's sections are in the order a builder needs them: where it stands, what the product is, each
surface, what they share, how it is held, the vocabularies, and the tracking views. A section is a top-level
`<section id data-group data-title data-icon>`; the rail is made from those attributes. Each carries a guide
comment in a clean artifact. This file is the longer version.

## Where it stands (computed)

The product's name, a lede of one or two sentences — what it is, for whom, and the one thing it must never fail to
do — and under it the figures: built of scope, the bar, each area's share, when the tests were last read and last
seen passing. Write the lede and nothing else.

## Principles

Four to seven, a card each. A principle is a sentence that could be false of another product and that settles an
argument later: *work in flight is not a mode*; *a target is a request, and the panel says what came back*;
*nothing is hidden for being unbuilt*. Under it, why — from evidence: a measurement, a fault the last version
shipped, what its people already use.

Test each one: could a reasonable team decide the opposite? If not, it is a wish, and it goes.

## Anatomy of the window

The frame, drawn once, whole, on its most characteristic surface, with numbered callouts inside the regions they
name. Say:

- the regions, and which never move from surface to surface;
- how a person gets between surfaces, and what tells them where they are;
- the smallest window, and **the order in which regions give way** as it shrinks — which goes to a drawer first,
  what never goes;
- the platform's chrome as this product draws it: the menu bar, a dialog, a context menu.

## A surface

One section for each page, mode, workspace, or dialog large enough to have states. In this order:

1. **The thesis.** What a person comes here to do, and what this surface knows that no other does. If two
   surfaces have the same thesis they are one surface.
2. **The mockup**: the whole window, in the state that shows the most, with real content.
3. **What a person can do here**: `<div data-items-of="AREA">`. The registry's items, never a second list.
4. **A sub-section for whatever needs more than its row.**
   - *A control's table*: control, widget, range, default, what it changes. The table is the specification and the
     mockup beside it is the thing itself.
   - *The states that matter*: empty, the first run, working, refused, disabled and saying why, the smallest
     window, the largest configuration the product offers. Draw the ones that change the layout.
   - *The hard case and its rule*: what happens when two things a person asked for cannot both be had.
5. **What it costs downstream**, where surfaces depend on each other: what a change here makes another surface
   redo, and how the person is told before they have walked away.

Ask of each control: what does the engine do with this value, and how will a person know it did? A control whose
second answer is "the control shows it" is not specified yet.

## What every surface shares

An `<h3>` each, and each ends in a rule a test can hold. `references/native.md` is the full list; the ones no
specification can skip:

- **While it is working.** What runs off the frame, what reports, what can be stopped, whether an edit made
  meanwhile is taken, and what "stopped" puts back.
- **Undo.** What a step is, and what is not undoable and says so.
- **Documents.** What is saved, what a reopened file must reproduce, and what is said when it cannot.
- **Settings.** Per person or per project, and where kept.
- **Refusals.** The sentence, and what the person can do next.
- **Sizes, scale, the keyboard, accessibility.**

## A whole job, from nothing

One real task, as a numbered table: surface, gesture, what it sets, the value in the real example. Choose a job
somebody did the hard way — in code, in another tool, by hand. Its order is the product's order, so it also shows
which surface depends on which.

It is the cheapest test the document can be given before any code: walk it, and every gesture with no control
drawn for it is a hole. Later it is one scenario test, run once at the end, asserting the result.

## How it is built and held

What turns the rest from a description into something checked.

- **The chain a gesture travels**, from the screen to what a person notices, as numbered steps, with the seam in
  the code at each where a test can enter or look. Faults live in the joins between steps that each have tests of
  their own; say so, and say which join each known fault lived in.
- **The instruments, cheapest first**: a function; a headless frame; a scenario that finds controls by their
  accessible name; a sweep; a probe that prints and does not assert; a lint over the source; a render compared with
  a kept image; a person in a chair. For each, what it sees and what it cannot.
- **What a scenario asserts.** The outcome in the product, against a fresh computation of what the settings on
  screen should give. What would be heard, saved or exported. What was said, as text. And **a guard first**: that
  the test can fail at all — the edit changed something, the fixture has what its name claims.
- **The code's shape.** A table of *module, owns, never*, with the *never* column held by a lint over imports.
  Principles under it: a gesture is a value; paint code decides nothing; each outcome has one path; one list per
  view; a field means one thing.
- **Budgets in time**, each with how it is held: a frame drawn, a gesture answered, work on the frame, progress
  shown, a wait that may not end, nothing to do.
- **Rules in space**: the regions' arrangement as one pure function of the window's size, swept by a test across
  every width.
- **Each rule of friendliness with its test**: a number comes with its yardstick; a control that cannot work here
  says why; every icon is named once; nothing moves under the pointer; colour is never the only signal.
- **The order of work for one item**: a question the engine can answer; the mockup, with real content; the outcome
  test first; the method, then the widget that calls it; a person, at the depth where it binds; what was found.

## Lessons

What the last version got wrong and still has, a row each: what reached a person, why nothing caught it, the rule
it becomes here and the section that states the rule. Three kinds are worth separating: what its tests could not
see, what its code gets wrong, what its documents claimed. Leave the section out where there is nothing behind the
product to learn from.

## Icons, and keys (computed, with their rules written)

Above the gallery: the grid, the stroke, and what an icon never does (carry a measurement). Above the key tables:
where the keys come from, what is left alone on purpose and why, and the rules they keep — one meaning in any one
place; nothing fires while a text field has focus; a platform's own keys are the platform's.

## Inventory, roadmap, history (computed)

Nothing to write but a sentence above each. They are the registry, three ways: every item with its filters; what is
ready and what each piece of work elsewhere would unblock; scope and built over time with what each revision moved.

## Long prose

A section that is prose only and runs past a screen goes in `<details class="fold">` with its first sentence as
the summary. The page says how long it is, and opens it for a link into it, for the browser's find and for
printing. Never fold a mockup or a table a reader comes for.
