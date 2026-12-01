# The registry, the history and the tool

The document's facts are two JSON blocks at the end of the file. Everything a reader sees about state is computed
from them by the page's own script, and `scripts/spec.py` is the only thing besides a person's edit that writes
them. An entry is a line, so a change is a one-line diff and a merge conflict is one line wide.

## Contents

- [The registry](#the-registry)
- [States, and who writes what](#states-and-who-writes-what)
- [Evidence: how a test names an item](#evidence-how-a-test-names-an-item)
- [The history](#the-history)
- [What the page computes](#what-the-page-computes)
- [The commands](#the-commands)
- [In the product's own test suite](#in-the-products-own-test-suite)

## The registry

`<script type="application/json" id="spec-registry">`, with five keys.

**meta** — `name`; `schema` (1); `evidence`: `{"roots": ["src", "tests"], "marker": "spec:"}`, the directories
read for annotations, from the repository's root, and optionally `"exts"`, the file endings to read; `root`, only
where the project's root is not the repository's top (a path from the file's own directory). `scanned` and
`verified` are written by the tool.

**areas** — `{"id", "name", "section"}`. What items are grouped by: a surface, the frame, the program as a whole.
`section` is the id of the section that specifies it, and the page links there.

**work** — `{"id", "kind", "title", "needs", "state", "ref"}`. What items wait for *outside* the interface.

| kind | means | the roadmap calls it |
|---|---|---|
| `small` | additive and well defined: a field, a writer, a table | waits for small work |
| `substantial` | real engineering, with a design of its own | waits for substantial work |
| `external` | a dependency, a vendor, a platform release | waits for something outside the project |
| `decision` | a person has to choose before anything can be built | waits for a decision |
| `research` | a measurement or an experiment has to come first | research |

`needs` says what it takes, in two sentences, and for research what the question is and how it could be answered.
`state` is `open` or `done`. `ref` is a link or a ticket, where there is one. An item whose work is all done is
shown as ready, and `check` asks for its state to be changed.

**keys** — `{"action", "label", "key", "where", "group", "item"}`. Every action that has a key, and every one
worth a name in a command palette. `label` is the tooltip's words, `where` the place the key means that, `group`
the table it is listed in, `item` the item the action performs. A key table with no keys yet (a touch-first
product) still earns its place for the labels.

**items** — the unit of tracking.

| field | holds |
|---|---|
| `id` | `area.slug`: lowercase letters, digits, hyphens. Never renamed, never reused. |
| `area` | an area's id |
| `title` | the gesture, as its person would say it, verb first |
| `changes` | the field, file or state it edits; `` `code` `` between backticks is set as code |
| `outcome` | what a person would notice afterwards, in the product. Required once the item is built or partial. |
| `state` | `built`, `partial`, `ready`, `waiting` or `cut` |
| `missing` | for `partial`: what is not there, in a sentence |
| `waits` | for `waiting` (and for the missing half of a `partial`): ids of work |
| `note` | anything else worth a line; for `cut`, why |
| `evidence` | written by `sync`: `[{"file", "test"}]`. Never typed. |

Empty fields are left out. Fields the tool does not know are kept as they are.

## States, and who writes what

| state | means | `check` requires |
|---|---|---|
| `built` | all of it exists, and a test holds its outcome | a test naming it; no `missing`; no open work in `waits` |
| `partial` | part exists and is held | a test naming it; `missing` |
| `ready` | not built; nothing stands in the way but the work | no open work in `waits` |
| `waiting` | not built; something elsewhere has to happen first | `waits`, naming work that exists |
| `cut` | taken out of scope | `note`, saying why |

**The claim is a person's, or the builder's; the proof is the code's.** A state is typed (or set with `claim`), and
never derived from the presence of a test, because a test can hold half of an item: the tool would then call the
whole of it built. What the tool does is refuse a claim it cannot find proof for, and warn where proof exists for
something not yet claimed.

A status says *what stands between the item and existing*, not how far along somebody feels it is. There is no
*in progress*: an item being built today is `ready` until its test passes, and then it is `built`.

## Evidence: how a test names an item

A comment of its own, above the test, holding the marker and one or more ids:

```text
/// spec: edit.trim                      Rust
# spec: edit.trim, edit.split            Python, Ruby
// spec: edit.trim                       C#, Swift, Kotlin, C++, TypeScript
```

The line may hold nothing before the marker but comment punctuation, so prose that happens to contain the marker
is not read as an annotation. The name recorded is the declaration under it: `fn`, `def`, `func`, `fun`, a
`test("…")` or `it("…")`, a `TEST(Suite, Name)`, a Gherkin `Scenario:`. Lines are not recorded, so moving a test
changes nothing in the document.

A test is worth naming an item when it would fail if the item's **outcome** stopped being true. A test of the
function under the control is a good test and is not evidence for the gesture: say so by leaving it unnamed, or the
inventory will call something built that no test reaches from the screen.

## The history

`<script type="application/json" id="spec-history">`: `through`, the last commit read, and `revisions`, oldest
first, each `{"date", "commit", "subject", "changes": [[item, from, to]]}`. `from` is `null` where an item is
added; `to` is `removed` where one is deleted outright.

`sync` reads it from the repository: every commit that touched the file, the registry as it stood in each, and
what moved between one and the next. The date is the commit's author date and the subject its message's first
line, so the commit messages are the build log and nobody keeps a second one. Changes not yet committed are a last
revision with no commit, dated today and replaced at the next `sync`. The walk resumes from `through`, and starts
again from the beginning where the log has been rewritten.

Where there is no repository, `sync` keeps what is recorded and appends a dated revision for whatever changed.

Two things follow. **Commit the claim with the code that earns it**, or the chart shows the work a commit late.
**Cut, do not delete**: a deleted item is `removed` in the history with no reason, and the scope line falls.

## What the page computes

| in the markup | becomes |
|---|---|
| `<div data-items-of="AREA">` | that area's items, each with its state and what stands in its way |
| `<span data-badge="ITEM">` | the item's state as a badge, in a sentence |
| `<span data-count="built@AREA">` | a figure: `built`, `partial`, `ready`, `waiting`, `cut` or `scope`, for an area or for everything |
| `data-item="ITEM"` on a control in a mockup | its look (dimmed where not built), its tooltip's second line, a card on click |
| `data-act="ACTION"` on a control | its tooltip and its key from the key table, and its item where the action has one |
| `data-tip="…"` | words of its own, where one state adds something |
| `<div data-use="TEMPLATE" data-on="PART" data-set-NAME="…">` | a `<template>`'s content, with `data-part="PART"` lit and `data-slot="NAME"` filled |
| `<div data-keys>` / `<div data-keys="GROUP">` | the key tables |
| `<div data-icons>` | every product icon with its title |
| `<figure class="mock" data-actual="shots/x.png" data-actual-at="2026-03-02">` | a switch that shows the build's own render under the mockup |
| `class="hdr"`, `class="hdr-text"`, `data-hdr="good"` | a fill, a line of an SVG or a word lit past white on an HDR display, and nowhere else: `references/mockups.md` |
| `<details class="fold"><summary>the first sentence</summary>…` | a fold that says how long it is, opens for a link into it and for printing |
| `<section id data-group data-title data-icon data-area>` | an entry in the rail, with `built/scope` beside a surface |

A link to `#item-ID` opens that item's row in the inventory; `#work-ID` is a piece of work in the roadmap.

## The commands

All take the file first. `check` and `sync` take `--strict`, under which a warning fails too.

| command | does |
|---|---|
| `init OUT --name NAME [--roots DIR…]` | a clean artifact from `assets/template.html`: the example taken out, the guides kept |
| `check FILE` | every rule, against the registry, the page and a fresh reading of the tests; exit 1 on an error |
| `sync FILE` | writes evidence and history, then checks. Running it twice writes nothing the second time. |
| `claim FILE ID STATE [--missing … --waits a,b --note …]` | sets a state, refused where its rule is not met; then syncs |
| `status FILE [--since COMMIT-OR-DATE]` | the figures by area, the two stamps, and what moved since |
| `next FILE` | ready items with their outcomes; partial ones with what they lack; each open piece of work with what it unblocks |
| `show FILE ID` | an item or a piece of work: fields, tests, history, the lines it is drawn at |
| `outline FILE` | sections with words, mockups and items |
| `section FILE ID [--html]` | one section as text, its area's items written in |
| `export FILE tokens\|keys\|icons\|items --out DIR [--color '#FFFFFF']` | `tokens.json`, `keys.json`, one `.svg` an icon, `items.json` |
| `verify FILE -- COMMAND…` | runs the command at the project's root and, if it passes, stamps `meta.verified` |

## In the product's own test suite

The document is held by the suite that holds the product, or it is held by nobody. Three tests, in whatever the
product is written in:

1. **The registry's rules.** Run `python …/spec.py check FILE` and assert it exits with nought — or parse the
   registry block and assert the two that matter most natively: every `built` item is named by a test, and every
   name a test uses is an item.
2. **The vocabularies, both ways.** The icons the program draws are the spec's symbols, converted the one way, and
   their count is equal. The default keymap is the key table: nothing bound that is not listed, nothing listed that
   is not bound. The theme's values are the token block's.
3. **A guard on each.** Assert the reader read something — more than some floor of items, of keys, of icons —
   before asserting they agree. Two empty lists are equal.

Where the product's tests cannot run Python, vendor `spec.py` into the repository's tools and run `check` as a
step of its own beside the suite.
