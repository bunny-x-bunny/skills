# A worked example, read closely

This method was taken from one document and from what that document cost to keep: `docs/ui-spec-v2.html` in the
repository this skill was written in, the specification of a counterpoint workbench built against it over three
months. Where that file is to hand, read it for what a finished surface looks like; `spec.py` does not read it, and
its own tests still do. The figures below were measured on it at 790 908 bytes and 94 commits.

## What it is

One self-contained HTML file: a stylesheet, a subset of the product's music font inlined, 46 icons as symbols, and
two short scripts for tooltips and folds. A rail of five groups beside the text.

| group | sections | what they do |
|---|---|---|
| Front matter | principles, anatomy, the page rail, the strip, transport | the product's invariants |
| Pages | eight, one a page | thesis, full-window mockup, interactions, controls' tables |
| Cross-cutting | the rulebook, the instrument, while it is working, projects, settings | what no page owns |
| Building it | testing end to end, the code's architecture, a responsive interface, lessons from v1 | how it is held |
| Reference | a whole piece authored from scratch, icons, keys, the interaction inventory, the roadmap | vocabularies and tracking |

## What it got right, and this method keeps

- **The palette is the product's.** The stylesheet's tokens are the theme's own values, and the theme says so.
- **Mockups in HTML with real content**: real subjects, real figures, the engine's real sentences. A degree name
  that does not fit a chip was found on paper.
- **Parts of the document are data, and tests read them.** The program's icon files are made from the document's
  symbols and a test holds them equal, count and all. The keymap is compared with the key tables both ways.
- **The inventory is a coverage list.** A row says *built* only when a test names it, and a test that names a row
  names one that exists.
- **A status says what stands in the way**: built, partly, the interface's own work, small work in the library,
  substantial work, research. Not a percentage.
- **Unbuilt controls are drawn**, dimmed, with the reason.
- **A whole job as a table of gestures**, which proved the pages sufficient and became a scenario.
- **Every rule with its test**, and the faults of the version before as rules.
- **Long prose folded**, with its first sentence and its length.

## What it cost, measured

| measured | what it means |
|---|---|
| state is stated in five sections: 144 inventory rows, 41 badges in the roadmap's tables, 14 more in two others, and in prose | no single place to change, and no way to compute anything |
| of those, a test reads the inventory's *built* and nothing else; 24 built or partly badges are read by nothing | most of the tracking is unchecked |
| one control table's head says *4 of 6 built* and dims a row, over a caption saying all six are built | a state typed in a mockup goes stale, and did |
| the badge classes are also used for an unrelated scale in one table (*strong*, *moderate*, *reaches the band*) | a vocabulary with two meanings cannot be counted |
| no row has an id or a link; a test names a row by its exact words | rewording a row breaks its tests; nothing can point at a row |
| the eight pages' *Interactions* lists hold 70 bullets against 118 rows for the same pages, 18 in the same words | two lists of one thing |
| nothing computes 120 of 144, by page or at all | the reader counts badges |
| the build log is 65 steps and 108 findings, 28 500 of the body's 68 500 words, with no date and no commit in it | 42% of the document is history, and it cannot say when anything happened |
| a *built* row's status cell runs to 110 words, 26 on average | the state column became a third description of the feature |
| the page rail is written out 12 times and the menu bar 13; 570 tooltips in 338 wordings, one icon under 9 names | chrome and names kept equal by care |
| 271 keys in mockups agree with the key tables, and no test reads them; menus write keys a third way | right today, held by nothing |
| tests parse table markup by its exact tags | a reformat breaks them, or drops rows silently |

None of this is carelessness: the file was kept true by hand for three months, and the table is the price.

## What this method changes

| there | here |
|---|---|
| a state typed wherever it is shown | one registry; every view computed from it |
| a row known by its words | an id, carried by tests, linked from mockups and prose |
| *built* checked for the existence of some test | the tests listed on the item, read from the code at every check |
| a log written into the document | history read from the repository's log: date, commit, subject, what moved |
| counts by eye | figures, bars by area, a chart over time, filters |
| chrome copied into each mockup | a template, taken where it is used |
| a key written in tables, tooltips and menus | a key table; tooltips and tables drawn from it |
| a control's built look set by hand | bound to its item |
| a typed list of interactions on each page | the area's items, drawn there |
| blockers as a word in a cell | work entries, with what each would unblock |
| tests reading markup | tests reading JSON |
| the whole file read to change a page | `outline`, `section`, `show` |

What it does not change is the writing. The principles, the theses, the rules with their tests and the lessons
are the document; the registry only stops the tracking from needing a second author.

## The same data, as a registry

Moving that inventory into a registry — a throwaway script, its rows as items, its `/// inventory:` lines as
evidence, each commit of the old file as a revision — gives 144 items in ten areas, 120 built, 121 held by tests,
and 49 revisions from 2026-08-29 to 2026-11-23: scope from 59 to 144 and built from 1 to 120, most of it in three
days in October. The page redraws the 144 rows in 5 ms. That is the size the template was looked at before this
skill was written down, and a specification past a few hundred items has not been tried.
