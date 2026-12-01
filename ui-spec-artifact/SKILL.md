---
name: ui-spec-artifact
description: Write and keep an interactive interface specification for a native, complex application: one HTML file with mockups in the product's own tokens, every interaction as an item with an outcome, and progress tracked from the tests that name each item and the repository's log. Use this whenever the user asks for a UI spec, an interface or product specification, a design document with mockups, a feature or interaction inventory, a roadmap or progress tracker for an app's interface, or a "spec artifact"; when they are about to build or rebuild a desktop or other native application (egui, Qt, WPF, WinUI, SwiftUI, AppKit, GTK, Tauri, Electron, a game or DAW-style tool) and need to decide its windows, pages, panels, keys and icons first; when they ask where an interface's implementation stands, what is left, or what blocks it; and after any build step on a project that has such a spec, to claim what was built and keep the document true. Not for a one-screen web page, a marketing site, or API documentation.
---

# An interface specification that tracks its own build

The deliverable is **one HTML file in the repository**. It does three jobs that are usually three documents, and
drift apart when they are:

1. **It specifies.** Principles, the window's anatomy, every surface drawn as a mockup with real content, the
   behaviour no one surface owns, how it is to be tested and shaped.
2. **It is data.** Its icons, its keys, its tokens and its list of interactions are read by the product's own build
   and tests, so the document and the program cannot come to disagree.
3. **It tracks.** Every interaction is an item with a state. A state is written once, and everything a reader sees —
   the inventory, the roadmap, the lists under each surface, how a control is drawn in a mockup, the chart of
   progress over time — is computed from it. *Built* is refused unless a test names the item.

The file opens in a browser with no server and no network. Keep it in the repository beside the code: its history
is read from the repository's log, and a copy published elsewhere is outside every check below. Publishing one is
the person's call, never a default.

`assets/template.html` is a complete miniature of such a document, for an invented track editor: open it to see
every mechanism working. `scripts/spec.py` makes a clean one from it and keeps it true:

```text
python scripts/spec.py init docs/APP-spec.html --name "APP" --roots src tests
python scripts/spec.py check docs/APP-spec.html        # the rules: run it before every commit, and in the test suite
python scripts/spec.py sync docs/APP-spec.html         # evidence from the tests, history from the log, then check
python scripts/spec.py claim docs/APP-spec.html edit.trim built
python scripts/spec.py next docs/APP-spec.html         # what can be built now, and what the rest waits for
python scripts/spec.py outline docs/APP-spec.html      # then `section ID` or `show ITEM`: never read the whole file
```

`scripts/` here means this skill's directory. The tool is standard-library Python and reads and writes only the two
JSON blocks at the end of the file.

## Which job is this

- **A new specification** — follow *Writing one* below, start to end.
- **A build step was just finished**, or is about to start, on a project that has one — go to *The loop*.
- **"Where are we?"** — `status`, `next`, and `status --since DATE`; answer from those, and say when the tests were
  last seen passing.
- **An existing specification in another shape** (a Markdown document, a hand-kept HTML one) — `init` a clean file,
  move the prose across section by section, and turn its feature list into items before anything else.
  `references/worked-example.md` is one such document read closely: what to keep from it, and what it cost.

## Writing one

Read `references/anatomy.md` before the first section and `references/mockups.md` before the first mockup.
`references/native.md` is the list of what a native program has to settle that a web page never does; read it
before the cross-cutting section. `references/registry.md` is the data's contract.

### 1. Ground it before drawing anything

A specification drawn from imagination specifies a program nobody can build. Read first:

- **What the engine can answer today.** Every panel should answer a question the code underneath can already
  answer, or say what it waits for. List the engine's public functions and types the interface will stand on.
- **What came before** — the last version, a prototype, the nearest competitor. Its faults are this document's
  rules: each one that reached a person becomes a row in *Lessons* with the test that would have caught it.
- **What its people already have in their hands.** Keys, layouts and words come from the tools they use now.
  Borrow an organising idea whole where one fits (a pipeline of pages, a timeline, a canvas with an inspector),
  and say where this product differs from it.
- **The platform's own conventions**: its menus, dialogs, title bar, keys for files and undo.

Then ask the person what only they can say, in one round, and do not guess any of it: who it is for; which
platforms and which toolkit; the tool it should feel like; where the first release's line is; what the product must
never do. An answer already in the request is an answer.

### 2. The skeleton, and the scope as items

`init` the file. Write the lede, four to seven principles, and the anatomy of the window. Then, **before any
mockup**, write the registry: the areas, and every interaction as an item with an id, a title and an outcome.

An item is **one gesture a person makes, and what they would notice afterwards**:

```json
{"id": "edit.trim", "area": "edit", "title": "Trim a track by dragging its ends", "changes": "`Track::trim`",
 "outcome": "the track begins and ends where the ends were let go of, and its distance is what the figure said while dragging",
 "state": "ready"}
```

- The **title** is the gesture in the person's words, verb first. If it needs *and* twice, it is two items.
- **changes** names the field, file or state it edits — the join between the interface and the engine.
- The **outcome** is in the product, not in the control: *the entry sounds in the other voice*, never *the block
  moves*. It is what the item's test will assert, so write it so that it could fail. A control that has stopped
  working looks exactly like one that works; only the outcome tells them apart.
- The **id** is `area.slug`, and it is never renamed or reused: tests carry it.

A complex program has a hundred to two hundred of these. The list is the scope; the mockups illustrate it, and a
control that turns up in a mockup with no item behind it is scope nobody agreed to.

What an item waits for outside the interface — engine work, a dependency, a decision, a measurement — is a
**work** entry with a kind, and the item names it in `waits`. That is what makes the roadmap computable: what is
ready, and what each piece of work elsewhere would unblock.

### 3. The vocabularies, each written once

- **Tokens** — the product's own colours and faces, in the `product-tokens` block. Take them from the product's
  theme if it exists; otherwise this block *is* the theme, and the product's is made from it.
- **Icons** — one `<symbol>` each, with a `<title>`.
- **Keys** — the registry's `keys`: every action with its label, key, place and the item it belongs to. A mockup's
  control names its action (`data-act`) and takes its tooltip and its key from here, so no key is written twice.

### 4. The surfaces, one section each

For each page, mode, workspace or dialog with a life of its own: a thesis, the whole window in its most telling
state, the area's items (`data-items-of`, computed — never a typed list), and a sub-section for whatever needs more
than its row: a control's table, the states that matter, the rule for the hard case.

Bind every control that does something to its action or its item. The page then draws what is not built dimmed
and says what it waits for, and nobody types *not built yet* into a caption — which is the sentence that goes stale.

### 5. What no surface owns, and one whole job

The cross-cutting section: work in flight, undo, documents, settings, refusals, sizes, the keyboard,
accessibility. Then the walkthrough: one real job from nothing to the exported result, as a numbered table of
gestures. It is the proof the surfaces are enough, it finds the control nobody drew, and it becomes one long test.

### 6. How it is built and held

The section that makes the rest checkable: the chain a gesture travels and where a test enters it; what a scenario
asserts; the code's shape as *module, owns, never*; budgets in time and rules in space, each with the test that
holds it. A rule with no test named beside it is a rule the next change breaks quietly.

### 7. Wire it to the code

- The product's tests name the item they hold, in a comment above the test: `/// spec: edit.trim`.
- One test in the product's suite runs `spec.py check` (or reads the JSON blocks itself) and fails when it fails.
- Tests of the product's own hold the vocabularies equal both ways: every icon the spec defines is one the program
  has and the reverse; the default keymap is the key table; the theme's tokens are the token block.
  `spec.py export tokens|keys|icons` writes each as files for a build to read.

Then run `check`, open the file, and look at it — in both themes, and at a narrow window. The rail's switches
are the reader's: the theme, the marks of what is built, and on a display in HDR, in the dark theme, whether the
bars, the badges, the chart and the few things given `class="hdr"` are lit past white (`scripts/hdr_swatch.py` makes the product's own light; `references/mockups.md`).

## The loop, at every build step

This is what keeps the document from becoming a record of intentions.

1. **Choose** — `spec.py next`. Take ready items; build the frame first, then one job end to end along the
   walkthrough, before widening.
2. **Write the outcome test first**, with `spec: ITEM` above it. It fails, because the control is not there.
3. **Build.**
4. **Claim** — `spec.py claim FILE ITEM built`, or `partial --missing "what is not there"`. A claim with no test
   naming the item is refused, and says what to write.
5. **Rewrite what turned out different.** Building changes the design. The section says what the product *is*:
   rewrite it in place, and put the reason in the commit message. No *previously* boxes, no build log in the
   document — the history view is the log, read from the commits.
6. **`sync`, `check`, and commit the code, the tests and the document together.** The history is derived from
   exactly those commits: their dates, their subjects, which items moved.
7. When the whole suite has passed, `spec.py verify FILE -- <the test command>` stamps the page with the date and
   the commit, so a reader knows how old "built" is.

A fault found on the way belongs in the commit that mends it. One that yields a rule — *a control's side effects
live in a method a test can call* — goes into *How it is built and held* with its test, or into *Lessons*.

Scope moves, and the history should show it: a new idea is a new item, and one that is dropped is `claim … cut
--note "why"`, never a deleted line. A falling denominator with no reason reads as progress.

## What the rules refuse, and why

`check` fails on each of these, because each is a way a tracker lies:

| refused | because |
|---|---|
| *built* with no test naming the item | the claim is the builder's, the proof is the code's |
| *partial* that does not say what is missing | half of something is not a state until the other half is named |
| *waiting* that names nothing | "blocked" with no blocker never unblocks |
| a test naming an item that does not exist | the test holds something the document does not promise |
| evidence in the file that differs from the code | a test was renamed or removed after the claim |
| a control, badge or list bound to an unknown item, action, area or icon | the page would draw something the registry cannot stand behind |
| a history behind the registry | the chart would be wrong by one step |

It warns where an item has tests and is not claimed, where an item waits only for finished work, where work is
open and nothing waits for it, and where an item appears in no mockup and under no list. It notes prose that types
a state (*not built*, *4 of 6 built*): write `<span data-badge="ITEM">` or `<span data-count="built@AREA">`
instead, and the sentence stays true.

## Reading a large one

A grown specification is hundreds of kilobytes, and nobody — a person or an agent — should read it whole to
change one page. `outline` lists the sections with their sizes; `section ID` prints one as text, with its area's
items and their states written in; `show ITEM` prints an item with the tests that hold it, its history and the
lines it is drawn at. Edit the section's own markup, and the registry's own lines: an entry is a line, so a
change is a one-line diff.

## Traps

- **A state typed anywhere but the registry.** In a caption, a mockup's label, a roadmap table kept by hand. It
  will be right on the day it is written.
- **A mockup with invented content.** The longest real name, the real figure with its unit, the real refusal's
  sentence: a label that does not fit is found on paper only with real labels in it.
- **A mockup that behaves.** It is a drawing of one state. A drag is an item with an outcome, not a script in the
  page; a prototype's behaviour diverges from the product's and nothing tests it.
- **Chrome written out in every mockup.** The title bar, the menu, the page rail: one `<template>`, taken with
  `data-use`. Twelve copies are twelve places to forget.
- **An item sized as a feature.** "The plan strip" is not an item; "drag a block to another voice" is. If one
  test cannot hold it, split it.
- **An outcome that restates the title.** *The track is trimmed* cannot fail. Say where it now begins and ends.
- **Renaming an id.** Tests name it, the history is keyed on it, and a renamed item reads as one removed and one
  added. Reword the title; leave the id.
- **Editing the history block or an item's evidence by hand.** Both are written by `sync`, from the log and from
  the tests, and a hand edit is overwritten or refused.
- **Claiming at the end of a week.** The history's dates are the commits'. Claim in the commit that builds.
