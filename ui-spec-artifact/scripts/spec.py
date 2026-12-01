#!/usr/bin/env python3
"""spec.py - keep an interface specification true to the code it specifies.

The specification is one HTML file. Two JSON blocks inside it are its facts: the registry (areas, work,
keys, items) and the history. This tool reads and writes those two blocks and nothing else in the file.

    spec.py init OUT.html --name NAME      a clean artifact from the template
    spec.py check FILE [--strict]          hold the registry to its rules, to the page and to the code
    spec.py sync FILE                      read the tests for evidence and the repository for history, then check
    spec.py claim FILE ID STATE [...]      change an item's state; refused where the state cannot be shown
    spec.py status FILE [--since REV]      where it stands, area by area
    spec.py next FILE                      what can be built now, and what the rest waits for
    spec.py show FILE ID                   one item, or one piece of work, in full
    spec.py outline FILE                   the sections and their sizes
    spec.py section FILE ID [--html]       one section, as text
    spec.py export FILE WHAT --out DIR     tokens | keys | icons | items, as files a product's tests can read
    spec.py verify FILE -- COMMAND ...     run the product's tests, and stamp the artifact if they pass

A test says which item it holds in a comment of its own, above the test:

    /// spec: edit.trim              (or  # spec: edit.trim   or  // spec: edit.trim, edit.split)

Standard library only; Python 3.8 or later.
"""
import argparse
import datetime
import html
import io
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from html.parser import HTMLParser

REG, HIST = "spec-registry", "spec-history"
BLOCK = r'(<script type="application/json" id="%s">)(.*?)(</script>)'
SCHEMA = 1
STATES = ("built", "partial", "ready", "waiting", "cut")
KINDS = ("small", "substantial", "external", "decision", "research")
ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*(?:\.[a-z0-9]+(?:-[a-z0-9]+)*)+$")
AREA_KEYS = ("id", "name", "section")
WORK_KEYS = ("id", "kind", "title", "needs", "state", "ref")
KEY_KEYS = ("action", "label", "key", "where", "group", "item")
ITEM_KEYS = ("id", "area", "title", "changes", "outcome", "state", "missing", "waits", "note", "section", "evidence")
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "target", "build", "dist", "out", "obj", ".venv", "venv",
             "__pycache__", ".idea", ".vs", ".gradle", "Pods", "DerivedData", ".next", ".dart_tool"}
SOURCE = {".rs", ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cs", ".fs", ".vb", ".java", ".kt", ".kts", ".swift",
          ".m", ".mm", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".go", ".dart", ".rb", ".php", ".lua", ".scala",
          ".ex", ".exs", ".zig", ".nim", ".pas", ".qml", ".feature", ".robot", ".gd"}
# What a test is called, in the languages a native program is likely to be tested in.
DECL = [re.compile(p) for p in (
    r"^\s*Scenario(?: Outline)?:\s*(.+?)\s*$",
    r"\bfn\s+([A-Za-z_]\w*)",
    r"\bdef\s+([A-Za-z_]\w*)",
    r"\bfunc\s+([A-Za-z_]\w*)",
    r"\bfun\s+`([^`]+)`",
    r"\bfun\s+([A-Za-z_]\w*)",
    r"\b(?:it|test|describe|scenario)\s*(?:\.\w+)?\s*\(\s*[\"'`](.+?)[\"'`]",
    r"\bTEST(?:_F|_P)?\s*\(\s*\w+\s*,\s*(\w+)",
    r"\bfunction\s+([A-Za-z_]\w*)",
    r"\b(?:void|Task|bool|int|auto|async)\s+([A-Za-z_]\w*)\s*\(",
)]
STATUS_PROSE = re.compile(r"\b(?:not (?:yet )?built|all \w+ are (?:now )?built|\d+ of \d+ (?:are |is )?built|"
                          r"not (?:yet )?implemented|still to come|coming soon)\b", re.I)


class Problem(Exception):
    """Something that stops the tool: said in a sentence, with no trace."""


def today():
    return datetime.date.today().isoformat()


def git(cwd, *args):
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return None


# ---- the file --------------------------------------------------------------------------------------------


def ordered(row, keys):
    out = OrderedDict((k, row[k]) for k in keys if k in row and row[k] not in ("", [], None))
    out.update((k, v) for k, v in row.items() if k not in keys and v not in ("", [], None))
    return out


def one_line(value):
    # "<" is written as an escape so that nothing in a string can end the script element early
    return json.dumps(value, ensure_ascii=False, separators=(", ", ": ")).replace("<", "\\u003c")


def dump_registry(reg):
    lists = (("areas", AREA_KEYS), ("work", WORK_KEYS), ("keys", KEY_KEYS), ("items", ITEM_KEYS))
    extra = [k for k in reg if k != "meta" and k not in dict(lists)]
    out = ["{", '"meta": ' + one_line(reg.get("meta", {})) + ","]
    for n, (name, keys) in enumerate(lists):
        rows = [one_line(ordered(r, keys)) for r in reg.get(name, [])]
        out.append('"%s": [' % name)
        out.extend(r + ("," if i < len(rows) - 1 else "") for i, r in enumerate(rows))
        out.append("]" + ("," if n < len(lists) - 1 or extra else ""))
    out.extend('"%s": %s%s' % (k, one_line(reg[k]), "," if i < len(extra) - 1 else "") for i, k in enumerate(extra))
    out.append("}")
    return "\n".join(out)


def dump_history(hist):
    # a commit of null is a value here: a revision not yet committed
    revs = [OrderedDict((("date", r.get("date")), ("commit", r.get("commit")), ("subject", r.get("subject", "")),
                         ("changes", r.get("changes", [])))) for r in hist.get("revisions", [])]
    out = ["{", '"through": %s,' % json.dumps(hist.get("through")), '"revisions": [']
    out.extend(one_line(r) + ("," if i < len(revs) - 1 else "") for i, r in enumerate(revs))
    out.extend(["]", "}"])
    return "\n".join(out)


class Doc:
    def __init__(self, path):
        if not os.path.isfile(path):
            raise Problem("no file %s" % path)
        self.path = path
        self.text = io.open(path, encoding="utf-8", newline="").read()
        self.nl = "\r\n" if "\r\n" in self.text else "\n"
        self.reg = self.block(REG)
        self.hist = self.block(HIST)
        for name in ("areas", "work", "keys", "items"):
            self.reg.setdefault(name, [])
        self.reg.setdefault("meta", {})
        self.hist.setdefault("revisions", [])
        self.hist.setdefault("through", None)
        if self.reg["meta"].get("schema", SCHEMA) > SCHEMA:
            raise Problem("%s is written to schema %s, and this spec.py reads %d" % (path, self.reg["meta"]["schema"], SCHEMA))
        here = os.path.dirname(os.path.abspath(path))
        if self.reg["meta"].get("root"):
            self.root = os.path.normpath(os.path.join(here, self.reg["meta"]["root"]))
            self.in_git = bool(git(self.root, "rev-parse", "--git-dir") and git(self.root, "rev-parse", "--git-dir").returncode == 0)
        else:
            top = git(here, "rev-parse", "--show-toplevel")
            self.in_git = bool(top and top.returncode == 0 and top.stdout.strip())
            self.root = os.path.normpath(top.stdout.strip()) if self.in_git else here
        self.rel = os.path.relpath(os.path.abspath(path), self.root).replace("\\", "/")

    def block(self, ident):
        m = re.search(BLOCK % ident, self.text, flags=re.S)
        if not m:
            raise Problem('%s has no <script type="application/json" id="%s"> block' % (self.path, ident))
        try:
            return json.loads(m.group(2))
        except json.JSONDecodeError as e:
            line = self.text[:m.start(2)].count("\n") + e.lineno
            raise Problem("%s:%d: the %s block is not JSON: %s" % (self.path, line, ident, e.msg))

    def save(self):
        text = self.text
        for ident, body in ((REG, dump_registry(self.reg)), (HIST, dump_history(self.hist))):
            body = ("\n" + body + "\n").replace("\n", self.nl)
            text = re.sub(BLOCK % ident, lambda m, b=body: m.group(1) + b + m.group(3), text, count=1, flags=re.S)
        changed = text != self.text
        if changed:
            io.open(self.path, "w", encoding="utf-8", newline="").write(text)
            self.text = text
        return changed

    def head(self):
        if not self.in_git:
            return None
        r = git(self.root, "rev-parse", "--short=10", "HEAD")
        return r.stdout.strip() if r and r.returncode == 0 else None

    def items(self):
        return OrderedDict((it.get("id"), it) for it in self.reg["items"])

    def work(self):
        return OrderedDict((w.get("id"), w) for w in self.reg["work"])


# ---- what the page says ------------------------------------------------------------------------------------


class Page(HTMLParser):
    """Everything the checks need from the markup, in one pass."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.links, self.items, self.acts, self.uses = [], [], [], []
        self.badges, self.lists, self.counts, self.keysets = [], [], [], []
        self.symbols, self.drawn, self.templates = [], [], []
        self.sections = []  # [id, group, title, area, line]
        self.mockups = 0
        self.examples = text.count("<!-- example:begin -->")
        self.prose = []  # (section, phrase, line)
        self._section, self._depth, self._quiet, self.nested = None, 0, 0, []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a, line = dict(attrs), self.getpos()[0]
        if a.get("id"):
            self.ids[a["id"]] += 1
        if tag == "a" and (a.get("href") or "").startswith("#"):
            self.links.append((a["href"][1:], line))
        for attr, into in (("data-item", self.items), ("data-act", self.acts), ("data-use", self.uses), ("data-badge", self.badges),
                           ("data-items-of", self.lists), ("data-count", self.counts)):
            if a.get(attr):
                into.append((a[attr], line))
        if a.get("data-keys"):
            self.keysets.append((a["data-keys"], line))
        if tag == "symbol" and a.get("id"):
            self.symbols.append(a["id"])
        if tag == "use":
            ref = a.get("href") or a.get("xlink:href") or ""
            if ref.startswith("#"):
                self.drawn.append((ref[1:], line))
        if a.get("data-icon"):
            self.drawn.append((a["data-icon"], line))
        if tag == "template" and a.get("id"):
            self.templates.append(a["id"])
        if tag == "figure" and "mock" in (a.get("class") or "").split():
            self.mockups += 1
        if tag == "section":
            if self._depth:
                self.nested.append((a.get("id", "?"), line))
            else:
                self._section = a.get("id")
                self.sections.append([a.get("id"), a.get("data-group", ""), a.get("data-title", ""), a.get("data-area", ""), line])
            self._depth += 1
        if tag in ("script", "style", "template") or "data-count" in a or "data-badge" in a:
            self._quiet += 1 if tag in ("script", "style", "template") else 0

    def handle_endtag(self, tag):
        if tag == "section" and self._depth:
            self._depth -= 1
            if not self._depth:
                self._section = None
        if tag in ("script", "style", "template") and self._quiet:
            self._quiet -= 1

    def handle_data(self, data):
        if self._section and not self._quiet:
            for m in STATUS_PROSE.finditer(data):
                self.prose.append((self._section, m.group(0), self.getpos()[0]))


# ---- what the code says ------------------------------------------------------------------------------------


def evidence_roots(doc):
    conf = doc.reg["meta"].get("evidence") or {}
    roots = [os.path.join(doc.root, r) for r in conf.get("roots", [])]
    return conf, [r for r in roots if os.path.isdir(r)]


def scan_evidence(doc):
    """The tests that name an item: {id: [{"file", "test"}]}, how many lines named one, and how many files were read.
    None where none of the roots the artifact names is there to read."""
    conf, roots = evidence_roots(doc)
    if not roots:
        return None
    marker = conf.get("marker", "spec:")
    exts = set(conf.get("exts", [])) or SOURCE
    lead = re.compile(r"^[\s/*#;%!<'\"-]*$")
    found, lines_named, files_read = OrderedDict(), 0, 0
    for root in roots:
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            for name in sorted(files):
                if os.path.splitext(name)[1] not in exts:
                    continue
                path = os.path.join(dirpath, name)
                try:
                    lines = io.open(path, encoding="utf-8", errors="replace").read().splitlines()
                except OSError:
                    continue
                files_read += 1
                rel = os.path.relpath(path, doc.root).replace("\\", "/")
                for n, line in enumerate(lines):
                    at = line.find(marker)
                    if at < 0 or not lead.match(line[:at]):
                        continue
                    ids = []
                    for token in re.split(r"[,\s]+", line[at + len(marker):].strip()):
                        token = token.strip("*/->")
                        if not ID.match(token):
                            break
                        ids.append(token)
                    if not ids:
                        continue
                    lines_named += 1
                    test = declared(lines, n + 1)
                    for i in ids:
                        entry = OrderedDict((("file", rel), ("test", test)))
                        if entry not in found.setdefault(i, []):
                            found[i].append(entry)
    for i in found:
        found[i].sort(key=lambda e: (e["file"], e["test"]))
    return found, lines_named, files_read


def declared(lines, start):
    """The name of what is declared under an annotation: the first line that is neither a comment nor an attribute."""
    for line in lines[start:start + 14]:
        s = line.strip()
        if not s or s.startswith(("//", "#[", "#!", "@", "[", "*", "/*", "--", '"""', "'''")) or (s.startswith("#") and "def " not in s):
            continue
        for pattern in DECL:
            m = pattern.search(line)
            if m:
                return m.group(1).strip()
        return s[:80]
    return ""


# ---- the history -------------------------------------------------------------------------------------------


def fold(revisions):
    state = OrderedDict()
    for r in revisions:
        for item, _, to in r.get("changes", []):
            if to == "removed":
                state.pop(item, None)
            else:
                state[item] = to
    return state


def difference(before, now):
    changes = [[i, before.get(i), s] for i, s in now.items() if before.get(i) != s]
    changes.extend([i, s, "removed"] for i, s in before.items() if i not in now)
    return changes


def states_in(text):
    m = re.search(BLOCK % REG, text, flags=re.S)
    if not m:
        return None
    try:
        reg = json.loads(m.group(2))
    except ValueError:
        return None
    return OrderedDict((it.get("id"), it.get("state")) for it in reg.get("items", []) if it.get("id"))


def rebuild_history(doc):
    """The revisions of this file in which an item was added, moved or removed, read from the repository's log;
    and after them whatever the working copy changes. Without a repository, what is there is kept and added to."""
    now = OrderedDict((it.get("id"), it.get("state")) for it in doc.reg["items"] if it.get("id"))
    old = doc.hist.get("revisions", [])
    if not doc.in_git:
        kept = list(old)
        if kept and kept[-1].get("commit") is None and kept[-1].get("date") == today():
            kept.pop()  # today's own entry is written again, so two runs in a day leave one
        changes = difference(fold(kept), now)
        if changes:
            kept.append({"date": today(), "commit": None, "subject": "", "changes": changes})
        doc.hist = {"through": None, "revisions": kept}
        return
    log = git(doc.root, "log", "--follow", "--format=%x01%H%x09%as%x09%s", "--name-only", "--", doc.rel)
    commits = []
    for chunk in (log.stdout if log and log.returncode == 0 else "").split("\x01")[1:]:
        lines = chunk.split("\n")
        parts = lines[0].split("\t", 2)
        if len(parts) < 3:
            continue
        names = [l.strip() for l in lines[1:] if l.strip()]
        commits.append((parts[0], parts[1], parts[2], names[0] if names else doc.rel))
    commits.reverse()
    hashes = [c[0] for c in commits]
    kept = [r for r in old if r.get("commit")]
    through = doc.hist.get("through")
    resumable = through in hashes and all(any(h.startswith(str(r["commit"])) for h in hashes[:hashes.index(through) + 1]) for r in kept)
    if not resumable:
        kept, start = [], 0
    else:
        start = hashes.index(through) + 1
    state = fold(kept)
    for full, date, subject, name in commits[start:]:
        shown = git(doc.root, "show", "%s:%s" % (full, name))
        seen = states_in(shown.stdout) if shown and shown.returncode == 0 else None
        if seen is None:
            continue  # a revision from before the registry, or one whose registry does not read
        changes = difference(state, seen)
        if changes:
            kept.append({"date": date, "commit": full[:10], "subject": subject, "changes": changes})
            state = seen
    pending = difference(state, now)
    if pending:
        kept.append({"date": today(), "commit": None, "subject": "", "changes": pending})
    doc.hist = {"through": hashes[-1] if hashes else None, "revisions": kept}


# ---- the rules ---------------------------------------------------------------------------------------------


def item_faults(it, work, evidence):
    """What is wrong with one item's state, as sentences. `evidence` is the list of tests that name it."""
    faults, i, state = [], it.get("id", "?"), it.get("state")
    waits = it.get("waits") or []
    unknown = [w for w in waits if w not in work]
    if unknown:
        faults.append("item %s waits for %s, which is no work in the registry" % (i, ", ".join(unknown)))
    open_waits = [w for w in waits if w in work and work[w].get("state") != "done"]
    if state not in STATES:
        faults.append("item %s has the state %r; the states are %s" % (i, state, ", ".join(STATES)))
    elif state == "built":
        if not evidence:
            faults.append("item %s is built, and no test names it" % i)
        if it.get("missing"):
            faults.append("item %s is built and says something is missing: it is partial, or the sentence goes" % i)
        if open_waits:
            faults.append("item %s is built and still waits for %s" % (i, ", ".join(open_waits)))
    elif state == "partial":
        if not evidence:
            faults.append("item %s is partial, and no test names the part that exists" % i)
        if not it.get("missing"):
            faults.append("item %s is partial and does not say what is missing" % i)
    elif state == "ready":
        if open_waits:
            faults.append("item %s is ready and waits for %s: it is waiting" % (i, ", ".join(open_waits)))
    elif state == "waiting":
        if not waits:
            faults.append("item %s is waiting and names nothing it waits for" % i)
    elif state == "cut":
        if not it.get("note"):
            faults.append("item %s is cut and does not say why" % i)
    if state in ("built", "partial") and not it.get("outcome"):
        faults.append("item %s is %s and has no outcome: what would a person notice?" % (i, state))
    return faults


class Report:
    def __init__(self):
        self.errors, self.warns, self.notes, self.facts = [], [], [], []

    def show(self, name, strict=False):
        print("check %s" % name)
        if self.facts:
            print("  " + " · ".join(self.facts))
        for kind, lines in (("error", self.errors), ("warn ", self.warns), ("note ", self.notes)):
            for line in lines:
                print("  %s  %s" % (kind, line))
        bad = len(self.errors) + (len(self.warns) if strict else 0)
        print("FAILED: %d error%s, %d warning%s" % (len(self.errors), "" if len(self.errors) == 1 else "s", len(self.warns),
              "" if len(self.warns) == 1 else "s") if bad else "ok" + (", %d warning%s" % (len(self.warns), "" if len(self.warns) == 1 else "s") if self.warns else ""))
        return 1 if bad else 0


def hold(doc, rep, scanned="unset"):
    """Every rule, against the registry, the page and the code. `scanned` is a result of scan_evidence to reuse."""
    reg, page = doc.reg, Page(doc.text)
    areas, work, items = OrderedDict(), doc.work(), doc.items()

    # the registry's own shape
    for a in reg["areas"]:
        if not a.get("id"):
            rep.errors.append("an area has no id")
            continue
        if a["id"] in areas:
            rep.errors.append("area %s is listed twice" % a["id"])
        areas[a["id"]] = a
        if a.get("section") and a["section"] not in page.ids:
            rep.errors.append("area %s names the section #%s, which the page does not have" % (a["id"], a["section"]))
    for name, rows, key in (("work", reg["work"], "id"), ("item", reg["items"], "id"), ("key", reg["keys"], "action")):
        for value, n in Counter(r.get(key) for r in rows).items():
            if value is None:
                rep.errors.append("%d %s entr%s no %s" % (n, name, "y has" if n == 1 else "ies have", key))
            elif n > 1:
                rep.errors.append("%s %s is listed %d times" % (name, value, n))
    for w in reg["work"]:
        if w.get("kind") not in KINDS:
            rep.errors.append("work %s has the kind %r; the kinds are %s" % (w.get("id"), w.get("kind"), ", ".join(KINDS)))
        if w.get("state", "open") not in ("open", "done"):
            rep.errors.append("work %s has the state %r; it is open or done" % (w.get("id"), w.get("state")))
        if not w.get("title"):
            rep.errors.append("work %s has no title" % w.get("id"))

    # what the code says
    if scanned == "unset":
        scanned = scan_evidence(doc)
    if scanned is None:
        found = OrderedDict((i, it.get("evidence") or []) for i, it in items.items() if it.get("evidence"))
        if (reg["meta"].get("evidence") or {}).get("roots"):
            rep.notes.append("none of the evidence roots is here to read: states are held to the evidence the artifact records")
        else:
            rep.notes.append('no evidence roots are named: meta.evidence.roots says where the tests are')
    else:
        found, named, read = scanned
        rep.facts.append("%d annotation%s in %d files read" % (named, "" if named == 1 else "s", read))
        for i in found:
            if i not in items:
                rep.errors.append("a test names %s, which is no item: %s" % (i, "; ".join(sorted({e["file"] for e in found[i]}))))
        behind = [i for i, it in items.items() if [dict(e) for e in (it.get("evidence") or [])] != [dict(e) for e in found.get(i, [])]]
        if behind:
            rep.errors.append("the evidence recorded for %d item%s is behind the code (%s%s): run sync" % (
                len(behind), "" if len(behind) == 1 else "s", ", ".join(behind[:4]), "…" if len(behind) > 4 else ""))

    for i, it in items.items():
        if i is None:
            continue
        if not ID.match(i):
            rep.errors.append("item id %r is not area.slug in lowercase letters, digits and hyphens" % i)
        if it.get("area") not in areas:
            rep.errors.append("item %s is in the area %r, which is not listed" % (i, it.get("area")))
        if not it.get("title"):
            rep.errors.append("item %s has no title" % i)
        rep.errors.extend(item_faults(it, work, found.get(i, [])))
        if it.get("state") in ("ready", "waiting") and not it.get("outcome"):
            rep.warns.append("item %s has no outcome yet: what would a person notice?" % i)
        if it.get("state") == "waiting" and it.get("waits") and all(work.get(w, {}).get("state") == "done" for w in it["waits"]):
            rep.warns.append("item %s waits only for work that is done: it is ready" % i)
        if it.get("state") not in ("built", "partial") and found.get(i):
            rep.warns.append("item %s is %s and %d test%s it: claim it built, or partial with what is missing" % (
                i, it.get("state"), len(found[i]), " names" if len(found[i]) == 1 else "s name"))
    for w in reg["work"]:
        if w.get("state", "open") != "done" and not any(w.get("id") in (it.get("waits") or []) for it in reg["items"]):
            rep.warns.append("work %s is open and nothing waits for it" % w.get("id"))

    # the keys
    actions = OrderedDict((k.get("action"), k) for k in reg["keys"])
    for k in reg["keys"]:
        if k.get("item") and k["item"] not in items:
            rep.errors.append("action %s names the item %s, which the registry does not have" % (k.get("action"), k["item"]))
        if not k.get("label"):
            rep.errors.append("action %s has no label" % k.get("action"))
    for (key, where), n in Counter((k.get("key"), k.get("where", "")) for k in reg["keys"] if k.get("key")).items():
        if n > 1:
            rep.warns.append("the key %s is bound %d times %s" % (key, n, "in " + where if where else "with no place said"))

    # the page against the registry
    for i, n in page.ids.items():
        if n > 1:
            rep.errors.append("the id %s is on %d elements" % (i, n))
    for sec, line in page.nested:
        rep.errors.append("line %d: section %s is inside another section; outline and section read the outer one only" % (line, sec))
    for target, line in page.links:
        ok = target in page.ids or (target.startswith("item-") and target[5:] in items) or (target.startswith("work-") and target[5:] in work)
        if not ok:
            rep.errors.append("line %d: a link to #%s, which is nowhere" % (line, target))
    for name, uses, known, what in (("data-item", page.items, items, "item"), ("data-badge", page.badges, items, "item"),
                                    ("data-act", page.acts, actions, "action in the key table"), ("data-items-of", page.lists, areas, "area"),
                                    ("data-use", page.uses, set(page.templates), "template")):
        for value, line in uses:
            if value not in known:
                rep.errors.append("line %d: %s=\"%s\" names no %s" % (line, name, value, what))
    for value, line in page.counts:
        what, _, area = value.partition("@")
        if what not in STATES + ("scope",) or (area and area not in areas):
            rep.errors.append("line %d: data-count=\"%s\" is not a state, or scope, with an area after @" % (line, value))
    groups = {k.get("group", "") for k in reg["keys"]}
    for value, line in page.keysets:
        if value not in groups:
            rep.errors.append("line %d: data-keys=\"%s\" names no group of the key table" % (line, value))
    symbols = set(page.symbols)
    for name, line in page.drawn:
        if name not in symbols:
            rep.errors.append("line %d: an icon #%s is drawn and not defined" % (line, name))
    unused = sorted(s for s in symbols - {n for n, _ in page.drawn} if s.startswith("i-"))
    if unused:
        rep.warns.append("%d icon%s defined and drawn nowhere: %s" % (len(unused), " is" if len(unused) == 1 else "s are", ", ".join(unused[:8])))
    for sec in page.sections:
        if sec[3] and sec[3] not in areas:
            rep.errors.append("line %d: section %s is for the area %s, which is not listed" % (sec[4], sec[0], sec[3]))

    # where each item can be seen
    drawn = {v for v, _ in page.items} | {actions[a].get("item") for a, _ in page.acts if a in actions and actions[a].get("item")}
    listed = {v for v, _ in page.lists}
    lost = [i for i, it in items.items() if i not in drawn and it.get("area") not in listed and it.get("state") != "cut"]
    if lost:
        rep.warns.append("%d item%s in no mockup and under no section's list: %s" % (
            len(lost), " is" if len(lost) == 1 else "s are", ", ".join(lost[:6]) + ("…" if len(lost) > 6 else "")))

    # the history
    now = OrderedDict((i, it.get("state")) for i, it in items.items() if i)
    if dict(fold(doc.hist["revisions"])) != dict(now):
        rep.errors.append("the history is behind the registry: run sync")

    live = [it for it in reg["items"] if it.get("state") != "cut"]
    rep.facts[:0] = ["%d items in %d area%s" % (len(reg["items"]), len(areas), "" if len(areas) == 1 else "s"), "%d built of %d in scope" % (
        sum(1 for it in live if it.get("state") == "built"), len(live)), "%d work" % len(reg["work"]), "%d keys" % len(reg["keys"]),
        "%d icons" % sum(1 for s in symbols if s.startswith("i-")), "%d mockups, %d of %d items drawn in one" % (page.mockups, len(drawn & set(items)), len(items))]
    if page.prose:
        rep.notes.append("%d place%s in the prose a state is typed, which nothing keeps true (data-badge and data-count are computed): %s" % (
            len(page.prose), "" if len(page.prose) == 1 else "s", "; ".join("line %d %r" % (l, p) for _, p, l in page.prose[:5])))
    if page.examples:
        rep.notes.append("%d region%s of the template's example remain%s" % (page.examples, "" if page.examples == 1 else "s", "s" if page.examples == 1 else ""))
    return page


# ---- the commands ------------------------------------------------------------------------------------------


def cmd_check(args):
    doc, rep = Doc(args.file), Report()
    hold(doc, rep)
    return rep.show(args.file, args.strict)


def sync(doc):
    scanned = scan_evidence(doc)
    before = (dump_registry(doc.reg), dump_history(doc.hist))
    if scanned is not None:
        found = scanned[0]
        for it in doc.reg["items"]:
            if found.get(it.get("id")):
                it["evidence"] = [dict(e) for e in found[it["id"]]]
            else:
                it.pop("evidence", None)
    rebuild_history(doc)
    if (dump_registry(doc.reg), dump_history(doc.hist)) != before or (scanned is not None and "scanned" not in doc.reg["meta"]):
        if scanned is not None:
            doc.reg["meta"]["scanned"] = ordered({"date": today(), "commit": doc.head()}, ("date", "commit"))
    return scanned


def cmd_sync(args):
    doc, rep = Doc(args.file), Report()
    scanned = sync(doc)
    wrote = doc.save()
    hold(doc, rep, scanned)
    print("sync  %s: %s" % (args.file, "written" if wrote else "nothing to write"))
    return rep.show(args.file, args.strict)


def cmd_claim(args):
    doc = Doc(args.file)
    items, work = doc.items(), doc.work()
    if args.id not in items:
        raise Problem("no item %s" % args.id)
    it = items[args.id]
    was = it.get("state")
    it["state"] = args.state
    if args.missing is not None:
        it["missing"] = args.missing
    if args.waits is not None:
        it["waits"] = [w for w in re.split(r"[,\s]+", args.waits) if w]
    if args.note is not None:
        it["note"] = args.note
    if args.state == "built":
        it.pop("missing", None)
        it["waits"] = [w for w in it.get("waits") or [] if work.get(w, {}).get("state") != "done" and w in work]
    if args.state == "ready":
        it.pop("waits", None)
    scanned = scan_evidence(doc)
    evidence = (scanned[0].get(args.id, []) if scanned is not None else it.get("evidence") or [])
    faults = item_faults(it, work, evidence)
    if faults:
        for f in faults:
            print("refused  " + f)
        if args.state in ("built", "partial") and not evidence:
            marker = (doc.reg["meta"].get("evidence") or {}).get("marker", "spec:")
            print("         a test holds an item by naming it in a comment above itself:  %s %s" % (marker, args.id))
        return 1
    sync(doc)
    doc.save()
    print("claim %s: %s -> %s" % (args.id, was, args.state))
    rep = Report()
    hold(doc, rep)
    return rep.show(args.file)


def shown_state(it, work):
    """An item's state as a reader is shown it: a waiting item by the heaviest thing it waits for."""
    if it.get("state") != "waiting":
        return it.get("state")
    kinds = [KINDS.index(work[w]["kind"]) for w in it.get("waits") or [] if w in work and work[w].get("state") != "done" and work[w].get("kind") in KINDS]
    return "waits, " + KINDS[max(kinds)] if kinds else "ready"


def cmd_status(args):
    doc = Doc(args.file)
    reg, work = doc.reg, doc.work()

    def count(rows):
        c = Counter(it.get("state") for it in rows)
        return c, sum(n for s, n in c.items() if s != "cut")

    c, scope = count(reg["items"])
    name = reg["meta"].get("name") or os.path.basename(args.file)
    print("%s: %d of %d built (%d%%)" % (name, c["built"], scope, round(100 * c["built"] / scope) if scope else 0)
          + "".join(" · %d %s" % (c[s], s) for s in ("partial", "ready", "waiting", "cut") if c[s]))
    width = max([len(a.get("name", a["id"])) for a in reg["areas"]] + [4])
    for a in reg["areas"]:
        ac, n = count([it for it in reg["items"] if it.get("area") == a["id"]])
        if not n and not ac["cut"]:
            continue
        cells = round(20 * ac["built"] / n) if n else 0
        print("  %-*s  %3d/%-3d  %s%s" % (width, a.get("name", a["id"]), ac["built"], n, "#" * cells, "." * (20 - cells)))
    m = reg["meta"]
    if m.get("scanned"):
        print("  tests read for evidence %s%s" % (m["scanned"].get("date"), " at " + m["scanned"]["commit"] if m["scanned"].get("commit") else ""))
    print("  tests last seen passing %s%s" % (m["verified"].get("date"), " at " + m["verified"]["commit"] if m["verified"].get("commit") else "")
          if m.get("verified") else "  the tests have not been run through verify")
    if args.since:
        revs = doc.hist["revisions"]
        at = next((n for n, r in enumerate(revs) if r.get("commit") and str(r["commit"]).startswith(args.since)), None)
        later = revs[at + 1:] if at is not None else [r for r in revs if r.get("date", "") >= args.since]
        print("since %s:" % args.since)
        items = doc.items()
        for r in later:
            print("  %s %s %s" % (r.get("date"), r.get("commit") or "(not committed)", r.get("subject", "")))
            for item, was, to in r["changes"]:
                print("      %-28s %s  %s" % (item, "added, " + to if was is None else "%s -> %s" % (was, to), items.get(item, {}).get("title", "")))
        if not later:
            print("  nothing")
    return 0


def cmd_next(args):
    doc = Doc(args.file)
    reg, work = doc.reg, doc.work()
    names = {a["id"]: a.get("name", a["id"]) for a in reg["areas"]}
    ready = [it for it in reg["items"] if shown_state(it, work) == "ready"]
    print("ready: nothing blocks these (%d)" % len(ready))
    for it in ready:
        print("  %-28s %s  [%s]" % (it["id"], it.get("title", ""), names.get(it.get("area"), it.get("area"))))
        if it.get("outcome"):
            print("  %-28s   outcome: %s" % ("", it["outcome"]))
    partial = [it for it in reg["items"] if it.get("state") == "partial"]
    if partial:
        print("partly built: what each lacks (%d)" % len(partial))
        for it in partial:
            print("  %-28s %s" % (it["id"], it.get("missing", "")))
    for kind in KINDS:
        for w in reg["work"]:
            if w.get("kind") != kind or w.get("state") == "done":
                continue
            unblocks = [it["id"] for it in reg["items"] if w["id"] in (it.get("waits") or []) and it.get("state") not in ("built", "cut")]
            print("waits, %s: %s  %s" % (kind, w["id"], w.get("title", "")))
            print("  unblocks %d: %s" % (len(unblocks), ", ".join(unblocks) or "nothing"))
    return 0


def cmd_show(args):
    doc = Doc(args.file)
    items, work = doc.items(), doc.work()
    if args.id in work:
        w = work[args.id]
        for k in WORK_KEYS:
            if w.get(k):
                print("%-9s %s" % (k, w[k]))
        print("%-9s %s" % ("unblocks", ", ".join(it["id"] for it in doc.reg["items"] if args.id in (it.get("waits") or [])) or "nothing"))
        return 0
    if args.id not in items:
        close = [i for i in items if i and args.id in i]
        raise Problem("no item or work %s%s" % (args.id, "; did you mean " + ", ".join(close[:6]) if close else ""))
    it = items[args.id]
    for k in ITEM_KEYS[:-1]:
        if it.get(k):
            print("%-9s %s" % (k, ", ".join(it[k]) if isinstance(it[k], list) else it[k]))
    print("%-9s %s" % ("shown as", shown_state(it, work)))
    for e in it.get("evidence") or []:
        print("%-9s %s  %s" % ("held by", e.get("test") or "(a test)", e.get("file", "")))
    for r in doc.hist["revisions"]:
        for item, was, to in r["changes"]:
            if item == args.id:
                print("%-9s %s  %s  %s" % ("history", r.get("date"), "added, " + to if was is None else "%s -> %s" % (was, to), r.get("commit") or "(not committed)"))
    page = Page(doc.text)
    acts = {k.get("action"): k for k in doc.reg["keys"]}
    lines = sorted({l for v, l in page.items if v == args.id} | {l for a, l in page.acts if acts.get(a, {}).get("item") == args.id})
    print("%-9s %s" % ("drawn at", ", ".join("line %d" % l for l in lines) or "in no mockup"))
    return 0


def sections_of(text):
    """Each top-level <section id>: (id, attributes, start, end of its content)."""
    out, depth, open_at = [], 0, None
    text = re.sub(r"<!--.*?-->", lambda c: " " * len(c.group(0)), text, flags=re.S)  # a guide's example is no section
    for m in re.finditer(r"<(/?)section\b([^>]*)>", text):
        if not m.group(1):
            if depth == 0:
                open_at = m
            depth += 1
        elif depth:
            depth -= 1
            if depth == 0:
                attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', open_at.group(2)))
                out.append((attrs.get("id", ""), attrs, open_at.end(), m.start()))
    return out


def as_text(fragment, doc):
    work = doc.work()

    def listed(m):
        rows = [it for it in doc.reg["items"] if it.get("area") == m.group(1)]
        return "\n" + "\n".join("- [%s] %s: %s" % (shown_state(it, work), it["id"], it.get("title", "")) for it in rows) + "\n"

    t = re.sub(r"<(script|style|template)\b.*?</\1>", "", fragment, flags=re.S)
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r'<div[^>]*data-items-of="([^"]+)"[^>]*>\s*</div>', listed, t)
    t = re.sub(r"<li\b[^>]*>", "\n- ", t)
    t = re.sub(r"</t[dh]>\s*<t[dh]\b[^>]*>", " | ", t)
    t = re.sub(r"<h([1-6])\b[^>]*>", lambda m: "\n\n" + "#" * int(m.group(1)) + " ", t)
    t = re.sub(r"</?(?:p|div|section|figure|figcaption|tr|table|thead|tbody|ul|ol|h[1-6]|blockquote|details|summary|pre|br)\b[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [re.sub(r"[ \t\r]+", " ", l).strip() for l in t.split("\n")]
    out = []
    for l in lines:
        if l or (out and out[-1]):
            out.append(l)
    return "\n".join(out).strip()


def cmd_outline(args):
    doc = Doc(args.file)
    reg = doc.reg
    print("%s  %d bytes  %d items, %d work, %d keys" % (args.file, len(doc.text.encode("utf-8")), len(reg["items"]), len(reg["work"]), len(reg["keys"])))
    group = None
    for ident, attrs, start, end in sections_of(doc.text):
        if attrs.get("data-group", "") != group:
            group = attrs.get("data-group", "")
            print(group or "(no group)")
        body = doc.text[start:end]
        words = len(as_text(body, doc).split())
        area = attrs.get("data-area")
        n = sum(1 for it in reg["items"] if it.get("area") == area) if area else 0
        print("  %-16s %-34s %6d words  %2d mockups%s" % (ident, attrs.get("data-title", ""), words, len(re.findall(r'<figure class="mock"', body)),
              "  %d items" % n if area else ""))
    return 0


def cmd_section(args):
    doc = Doc(args.file)
    for ident, attrs, start, end in sections_of(doc.text):
        if ident == args.id:
            print(doc.text[start:end].strip() if args.html else as_text(doc.text[start:end], doc))
            return 0
    raise Problem("no section %s; outline lists them" % args.id)


def cmd_export(args):
    doc = Doc(args.file)
    os.makedirs(args.out, exist_ok=True)

    def write(name, text):
        path = os.path.join(args.out, name)
        io.open(path, "w", encoding="utf-8", newline="\n").write(text)
        return path

    if args.what == "keys":
        print(write("keys.json", json.dumps(doc.reg["keys"], ensure_ascii=False, indent=1) + "\n"))
    elif args.what == "items":
        print(write("items.json", json.dumps({k: doc.reg[k] for k in ("meta", "areas", "work", "items")}, ensure_ascii=False, indent=1) + "\n"))
    elif args.what == "tokens":
        m = re.search(r'<style id="product-tokens">(.*?)</style>', doc.text, flags=re.S)
        if not m:
            raise Problem('no <style id="product-tokens"> block')
        css = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
        rules = OrderedDict()
        for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            rules.setdefault(" ".join(selector.split()), OrderedDict()).update(
                (name.strip(), " ".join(value.split())) for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+)", body))
        print(write("tokens.json", json.dumps(rules, ensure_ascii=False, indent=1) + "\n"))
    elif args.what == "icons":
        n = 0
        for name, attrs, body in re.findall(r'<symbol id="i-([\w-]+)"\s*([^>]*)>(.*?)</symbol>', doc.text, flags=re.S):
            svg = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" %s>%s</svg>\n' % (attrs.strip(), re.sub(r"<title>.*?</title>", "", body, flags=re.S))
            if args.color:
                svg = svg.replace("currentColor", args.color)
            write(name + ".svg", svg)
            n += 1
        print("%d icons in %s" % (n, args.out))
    return 0


def cmd_verify(args):
    doc = Doc(args.file)
    command = [c for c in args.command if c != "--"]
    if not command:
        raise Problem("verify needs the command that runs the product's tests, after --")
    print("verify: %s  (in %s)" % (" ".join(command), doc.root))
    try:
        code = subprocess.call(command, cwd=doc.root)
    except OSError as e:
        raise Problem("could not run %s: %s" % (command[0], e))
    if code != 0:
        print("verify: the tests did not pass (exit %d); the artifact is not stamped" % code)
        return code
    doc = Doc(args.file)  # the tests may have written it
    doc.reg["meta"]["verified"] = ordered({"date": today(), "commit": doc.head(), "command": " ".join(command)}, ("date", "commit", "command"))
    doc.save()
    print("verify: passed; stamped %s" % today())
    return 0


def cmd_init(args):
    source = args.template or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "template.html")
    if os.path.exists(args.out):
        raise Problem("%s exists; init does not write over a file" % args.out)
    text = io.open(source, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    text = re.sub(r"[ \t]*<!-- example:begin -->.*?<!-- example:end -->[ \t]*\n?", "", text, flags=re.S)
    name = html.escape(args.name, quote=False)
    for pattern, repl in ((r"<title>.*?</title>", "<title>%s</title>" % name), (r'<div class="brand">.*?</div>', '<div class="brand">%s</div>' % name),
                          (r"<h1>.*?</h1>", "<h1>%s</h1>" % name)):
        text, n = re.subn(pattern, lambda m, r=repl: r, text, count=1, flags=re.S)
        if n != 1:
            raise Problem("the template has no %s to name" % pattern)
    reg = OrderedDict((("meta", OrderedDict((("name", args.name), ("schema", SCHEMA), ("evidence", {"roots": ["src", "tests"] if args.roots is None else args.roots, "marker": "spec:"})))),
                       ("areas", []), ("work", []), ("keys", []), ("items", [])))
    for ident, body in ((REG, dump_registry(reg)), (HIST, dump_history({"through": None, "revisions": []}))):
        text, n = re.subn(BLOCK % ident, lambda m, b=body: m.group(1) + "\n" + b + "\n" + m.group(3), text, count=1, flags=re.S)
        if n != 1:
            raise Problem("the template has no %s block" % ident)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    io.open(args.out, "w", encoding="utf-8", newline="").write(text)
    print("init  %s" % args.out)
    rep = Report()
    hold(Doc(args.out), rep)
    return rep.show(args.out)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(prog="spec.py", description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__.split("\n\n", 2)[2])
    sub = p.add_subparsers(dest="cmd", metavar="COMMAND")
    sub.required = True

    def cmd(name, fn, text, file=True):
        s = sub.add_parser(name, help=text, description=text)
        s.set_defaults(fn=fn)
        if file:
            s.add_argument("file", help="the specification, an .html file")
        return s

    s = cmd("init", cmd_init, "a clean artifact from the template", file=False)
    s.add_argument("out")
    s.add_argument("--name", required=True, help="the product's name")
    s.add_argument("--roots", nargs="*", help="where the product's tests are, from the repository's root (default: src tests)")
    s.add_argument("--template", help="another template than the skill's own")
    cmd("check", cmd_check, "hold the registry to its rules, to the page and to the code").add_argument("--strict", action="store_true", help="a warning fails too")
    cmd("sync", cmd_sync, "read the tests for evidence and the repository for history, then check").add_argument("--strict", action="store_true")
    s = cmd("claim", cmd_claim, "change an item's state; refused where the state cannot be shown")
    s.add_argument("id")
    s.add_argument("state", choices=STATES)
    s.add_argument("--missing", help="for partial: what is not there, in a sentence")
    s.add_argument("--waits", help="for waiting: the work it waits for, ids with commas between")
    s.add_argument("--note", help="for cut: why")
    cmd("status", cmd_status, "where it stands, area by area").add_argument("--since", help="a commit's first characters, or a date as YYYY-MM-DD")
    cmd("next", cmd_next, "what can be built now, and what the rest waits for")
    cmd("show", cmd_show, "one item, or one piece of work, in full").add_argument("id")
    cmd("outline", cmd_outline, "the sections and their sizes")
    s = cmd("section", cmd_section, "one section, as text")
    s.add_argument("id")
    s.add_argument("--html", action="store_true", help="as it is written, markup and all")
    s = cmd("export", cmd_export, "tokens, keys, icons or items, as files a product's tests can read")
    s.add_argument("what", choices=("tokens", "keys", "icons", "items"))
    s.add_argument("--out", required=True, help="the directory to write into")
    s.add_argument("--color", help="for icons: what to write in place of currentColor")
    cmd("verify", cmd_verify, "run the product's tests, and stamp the artifact if they pass").add_argument("command", nargs=argparse.REMAINDER)
    args = p.parse_args(argv)
    try:
        return args.fn(args)
    except Problem as e:
        print("spec.py: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
