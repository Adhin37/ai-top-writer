#!/usr/bin/env python3
"""The writer's brief: one file holding what round 0 needs from the novel, chosen by code.

    brief.py NOVEL N [--out PATH]

Writes `<novel>/work/chNNNN/brief.md` (or PATH) and prints one line: its path, its size and what it
holds. `room.py approve` runs it, so the brief is built from the approved beat sheet.

Why: in run #11 the writer read whole cast profiles of characters not in the chapter, the canon,
`world.md` up to four times and up to three earlier chapters, about 50k tokens of the novel before a
word was drafted, and paid to write that context again at every revision whose cache had lapsed.
The brief holds the part of the novel this chapter names, each part under a heading that names its
file and lines, so a fact can be checked at its source. For anything else the writer Greps the bible.

What it holds, in order:
  - the beat sheet, whole;
  - `novel.md`, `bible/premise.md` and `bible/lexicon.md`, whole;
  - the voice rows (`bible/cast/_voices.md`) of the speakers on the sheet's `voices` line;
  - every bible file the sheet names by path (the speakers' profiles), whole;
  - bible sections the sheet names (`world.md § The docks`), then sections whose heading names a
    place or term the sheet uses, up to SECTION_BUDGET characters; a section over SECTION_MAX is
    left to the writer's Grep;
  - from chapter 2: the last continuity block, and the previous chapter's final scene.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib import mdio  # noqa: E402
from lib.novel import Novel  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTION_BUDGET = 24000   # characters (~6k tokens) of bible sections matched by heading
SECTION_MAX = 12000      # a section longer than this is not inlined
SCENE_MIN = 1500         # a final scene shorter than this brings the scene before it
WHOLE = ("novel.md", "bible/premise.md", "bible/lexicon.md")
VOICES = "bible/cast/_voices.md"
PATH_RE = re.compile(r"\b(?:bible/)?(?:cast/)?[\w.-]+\.md\b")
WHOLE_MAX = 8000         # a bible file outside cast/ named on the sheet is copied whole up to this
REF_RE = re.compile(r"\b([\w-]+\.md) ?§ ?([^)·;,\n]+)")
ARTICLE = re.compile(r"^(the|a|an) ", re.I)
SKIP_TITLES = {"other", "others", "notes", "sources", "unsure", "open questions"}
SCENE_BREAK = "* * *"


def _rel(nov, path):
    return os.path.relpath(path, nov.root).replace(os.sep, "/")


def field_block(text, key):
    """The sheet's `key   value` line with its indented continuation lines, or ''."""
    m = re.search(r"^%s\s.*(?:\n[ \t]+\S.*)*" % re.escape(key), text, re.M)
    return m.group(0) if m else ""


def name_keys(name):
    """What names someone on a voices line: each capitalised word of three letters or more
    ('Nessa Vane' -> Nessa, Vane), else the whole name without its article ('the perch man')."""
    caps = [w for w in re.findall(r"[\w'-]+", name) if w[:1].isupper() and len(w) >= 3]
    return caps or [ARTICLE.sub("", name.strip()).lower()]


def on_line(name, line):
    """True when a key of `name` is on `line`: capitalised words match case and all."""
    for key in name_keys(name):
        flags = 0 if key[:1].isupper() else re.I
        if key and re.search(r"(?<![\w'-])%s(?![\w-])" % re.escape(key), line, flags):
            return True
    return False


def voice_rows(nov, voices_line):
    """The header and the rows of `_voices.md` whose character is on the voices line."""
    path = nov.path(*VOICES.split("/"))
    if not voices_line or not os.path.isfile(path):
        return None
    lines = mdio.read_text(path).split("\n")
    table = [(i, l) for i, l in enumerate(lines, 1) if l.lstrip().startswith("|")]
    if len(table) < 3:
        return None
    keep = table[:2]
    for i, l in table[2:]:
        cell = l.strip().strip("|").split("|")[0].strip()
        if cell and on_line(cell, voices_line):
            keep.append((i, l))
    if len(keep) == 2:
        return None
    return [l for _i, l in keep]


def _parts(title):
    """The names a heading stands for: 'The sluice, the stone cut and the forty-first lamp' ->
    ['sluice', 'stone cut', 'forty-first lamp']."""
    out = []
    for p in re.split(r",\s*|\s+and\s+", title.lower()):
        p = ARTICLE.sub("", p.strip()).strip()
        if p and p not in SKIP_TITLES:
            out.append(p)
    return out


def sections(nov, sheet, named_paths):
    """[(rel path, first line, last line, text)] of bible sections for the brief, and the ones
    left out for size: [(rel path, title, chars)]."""
    files = []
    for dirpath, _dirs, names in sorted(os.walk(nov.path("bible"))):
        for name in sorted(names):
            path = os.path.join(dirpath, name)
            rel = _rel(nov, path)
            if (name.endswith(".md") and not rel.startswith("bible/cast/")
                    and rel not in WHOLE and rel not in named_paths):
                files.append((rel, mdio.read_text(path).split("\n")))
    low = sheet.lower()
    refs = [(f, t.strip().lower()) for f, t in REF_RE.findall(sheet)]
    explicit, matched, big = [], [], []
    for rel, lines in files:
        heads = mdio.headings(lines)
        for first, level, title, last, chars in heads:
            leaf = not any(h[1] > level and first < h[0] <= last for h in heads)
            named = any(rel.endswith(f) and ARTICLE.sub("", t) in title.lower()
                        for f, t in refs)
            if not named and not leaf:
                continue
            parts = _parts(title)
            if not named and (level < 2 or (level == 2 and len(" ".join(parts).split()) < 2)):
                continue                       # '## Cast', '## World': too general to match
            hits = sum(len(re.findall(r"\b%s\b" % re.escape(p), low)) for p in parts)
            if not named and not hits:
                continue
            if chars > SECTION_MAX:
                big.append((rel, title, chars))
                continue
            entry = (rel, first, last, "\n".join(lines[first - 1:last]))
            if named:
                explicit.append(entry)
            else:
                matched.append((-hits, entry))
    out, used = list(explicit), sum(len(e[3]) for e in explicit)
    for _h, entry in sorted(matched, key=lambda m: m[0]):
        if used + len(entry[3]) > SECTION_BUDGET:
            continue
        out.append(entry)
        used += len(entry[3])
    return out, big


def final_scene(path):
    """(first line, last line, text) of a chapter's final scene; the scene before it too when the
    last is short."""
    lines = mdio.read_text(path).split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        start = next((i + 1 for i, l in enumerate(lines[1:], 1) if l.strip() == "---"), 0)
    breaks = [i for i, l in enumerate(lines) if l.strip() == SCENE_BREAK and i >= start]
    end = len(lines)
    while end > start and not lines[end - 1].strip():
        end -= 1
    begin = breaks[-1] + 1 if breaks else start
    if len(breaks) > 1 and sum(len(l) + 1 for l in lines[begin:end]) < SCENE_MIN:
        begin = breaks[-2] + 1
    while begin < end and not lines[begin].strip():
        begin += 1
    return begin + 1, end, "\n".join(lines[begin:end])


def previous_chapter(nov, n):
    d = nov.path("chapters")
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        m = re.match(r"^(\d+)-.*\.md$", name)
        if m and int(m.group(1)) == n - 1:
            return os.path.join(d, name)
    return None


def part(label, text):
    """One part of the brief: the text inside a tag naming its source, so the file's own headings
    stay its own."""
    return ["", '<part from="%s">' % label, text.rstrip(), "</part>"]


def cast_names(nov):
    """{rel path: the profile's `name`} for each profile in bible/cast/."""
    out = {}
    d = nov.path("bible", "cast")
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not name.endswith(".md") or name.startswith("_"):
            continue
        front = mdio.frontmatter(mdio.read_text(os.path.join(d, name)))[0] or {}
        out["bible/cast/" + name] = str(front.get("name") or name[:-3].replace("-", " "))
    return out


def named_files(nov, sheet, voices_line):
    """The bible files the sheet names, in order: paths on the voices line, speakers it names
    without a path, then the sheet's other short bible files (`_extras.md`, `society.md`); a
    profile named elsewhere on the sheet is not a speaker's and is left to Grep."""
    out = []

    def add(ref):
        ref = ref.rstrip(".")
        rel = ref if ref.startswith("bible/") else "bible/" + (
            ref if ref.startswith("cast/") else "cast/" + ref)
        if ref.count("/") == 0 and not os.path.isfile(nov.path(*rel.split("/"))):
            rel = "bible/" + ref                 # world.md, society.md
        path = nov.path(*rel.split("/"))
        if (rel in out or rel in WHOLE or rel == VOICES or not os.path.isfile(path)):
            return
        if not rel.startswith("bible/cast/") and os.path.getsize(path) > WHOLE_MAX:
            return                               # a long file: its sections, below
        out.append(rel)

    for ref in PATH_RE.findall(voices_line):
        add(ref)
    for rel, who in cast_names(nov).items():
        if on_line(who, voices_line):
            add(rel)
    for ref in PATH_RE.findall(REF_RE.sub("", sheet)):   # 'world.md § X' is a section, below
        if "/" not in ref.replace("bible/", "", 1) or "/_" in ref or ref.startswith("_"):
            add(ref)                             # not a profile: a speaker is on the voices line
    return out


def build(novel, n, out=None):
    """Write the brief; return (its path, '<size>: <what it holds>')."""
    nov = Novel(os.path.abspath(novel))
    beats = nov.path("work", "ch%04d" % n, "beats.md")
    if not os.path.isfile(beats):
        raise ValueError("no beat sheet: %s" % _rel(nov, beats))
    sheet = mdio.read_text(beats).rstrip()
    out = out or nov.path("work", "ch%04d" % n, "brief.md")
    parts = ["# Brief - chapter %d" % n, "",
             "Built by tools/brief.py from the approved beat sheet. Each part is copied from the "
             "file and lines its tag names: check a fact there. For anything the brief does not "
             "hold, Grep the bible for the name or term and Read that section only."]
    parts += part(_rel(nov, beats), sheet)
    held = ["beats"]

    for rel in WHOLE:
        path = nov.path(*rel.split("/"))
        if os.path.isfile(path):
            parts += part(rel, mdio.read_text(path))
            held.append(os.path.basename(rel)[:-3])

    voices_line = field_block(sheet, "voices")
    rows = voice_rows(nov, voices_line)
    if rows:
        parts += part("%s, the rows of this chapter's speakers" % VOICES, "\n".join(rows))
        held.append("voices %d" % (len(rows) - 2))

    named = named_files(nov, sheet, voices_line)
    for rel in named:
        parts += part(rel, mdio.read_text(nov.path(*rel.split("/"))))
    if named:
        held.append("files %d" % len(named))

    secs, big = sections(nov, sheet, named)
    for rel, first, last, text in secs:
        parts += part("%s lines %d-%d" % (rel, first, last), text)
    if secs:
        held.append("sections %d" % len(secs))
    if big:
        parts += part("sections the sheet names, too long to copy here: Grep, or Read by lines",
                      "\n".join("%s § %s (%s chars)" % (r, t, mdio.size(c)) for r, t, c in big))

    if n > 1:
        cont = nov.path("state", "continuity.md")
        blocks = nov.blocks() if os.path.isfile(cont) else []
        b = nov.block(n - 1) or (blocks[-1] if blocks else None)
        if b:
            lines = mdio.read_text(cont).split("\n")
            parts += part("state/continuity.md lines %d-%d, where things stand"
                          % (b.line_no, b.last_line),
                          "\n".join(lines[b.line_no - 1:b.last_line]))
            held.append("block ch %d" % b.number)
        prev = previous_chapter(nov, n)
        if prev:
            first, last, text = final_scene(prev)
            parts += part("%s lines %d-%d, how chapter %d ends" % (_rel(nov, prev), first, last,
                                                                   n - 1), text)
            held.append("final scene")

    text = "\n".join(parts) + "\n"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    return out, "%s: %s" % (mdio.size(len(text)), " · ".join(held))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("novel")
    ap.add_argument("n", type=int)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        path, line = build(a.novel, a.n, a.out)
    except ValueError as exc:
        print("STOP: %s" % exc)
        return 2
    shown = os.path.relpath(path, ROOT) if os.path.abspath(path).startswith(ROOT) else path
    print("brief %s %s" % (shown, line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
