#!/usr/bin/env python3
"""The continuity pre-check: what the state and the bible hold on everything a draft names.

    precheck.py NOVEL N DRAFT [--out FILE]     (with --out, prints the file and its count line)

`room.py round` runs it beside the lint and hands its path to the continuity editor, who starts from
it instead of finding each line by search. It lists; it never judges, and nothing gates on it.

Why: the continuity editor is the slowest step of a round (~3 min), and the round's length is what
lets the writer's cache lapse. Most of that time is lookup: a Grep per name and per figure, and the
last five blocks read for where people are. The lookup is code's job (NovelOS does it in code: dead
or absent characters coming back, lost objects); the judging stays the editor's.

What it reports, one line each (`level kind: detail`, as `lint.py` does):
  - `person`: each cast name the draft uses, with its cast file and the newest `at`, `has` and
    `cost` items about them from *every* block, not only the last five; `warn absent` when the
    state last placed them several chapters back, and `warn dead` when a block or their roster
    line says they died;
  - `object`: each object from a block's `has` line that the draft names, with its newest holder;
  - `time`: each word that points back in time (`yesterday`, `two days ago`, `for five nights`),
    under the chapter's day from the beat sheet and the last timeline rows;
  - `figure`: each number-and-noun in the draft whose noun the bible or `plan/timeline.md` gives a
    number for, with those lines;
  - `name`: a capitalised word one letter off a cast name or lexicon term (`Rensu`, `Renshu`).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lib import mdio  # noqa: E402
from lib.novel import Novel, ROSTER_LINE  # noqa: E402
from lib.textstats import Chapter, near  # noqa: E402

ABSENT = 5        # chapters since the state last placed someone, before `warn absent`
CLIP = 170        # characters of a quoted state or bible line
CAP = {"object": 15, "time": 20, "figure": 15, "name": 10}
FIGURE_LINES = 2  # bible lines shown for one figure

NUMBERS = ("one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
           "fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy "
           "eighty ninety hundred").split()
NUM = r"(?:\d+|(?:%s)(?:[- ](?:%s))?)" % ("|".join(NUMBERS), "|".join(NUMBERS[:9]))
UNITS = r"(?:days?|nights?|weeks?|months?|years?|summers?|winters?|hours?|mornings?|evenings?)"
TIME = re.compile(
    r"\b(?:yesterday|the day before(?: yesterday)?|the night before|last (?:night|evening|week)|"
    r"this morning|earlier that day|"
    r"(?:%s|a|a whole|a full|half a) %s(?: (?:ago|back|before|after|earlier|since|later|on))?)\b"
    % (NUM, UNITS), re.I)
FIGURE = re.compile(r"\b(%s)\s+([a-z][a-z'-]{2,})\b" % NUM, re.I)
STOP = set("""a an the and or but of to in on at by for with from up down out off over under into
onto upon as than then that this these those it its his her their our your my me him them they we
you he she i is was were be been being are am do did done have had has not no nor so too very
more most less least some any each every all both few many much own same other such only just
again ever never still yet already also there here where when while who whom whose which what why
how if else once times time more one ones way ways first second third last next rest end side
half top bottom front back middle part kind sort lot""".split())
# words before a name that are a rank or a form of address, not the name
TITLES = set("""Captain Commander Sergeant Private Corporal Lieutenant General Admiral Colonel Major
Lord Lady Master Mistress Sir Dame Mr Mrs Ms Miss Doctor Elder Father Mother Brother Sister Aunt
Uncle Grandfather Grandmother Prince Princess King Queen Harbourmaster""".split())
# words after a number that are not the thing counted ("six old buckets")
ADJECTIVES = set("""old new more other small big great long short little good bad full empty whole
young high low same last first like extra deep wide tall thick apiece abreast together across
""".split())
GENERIC = 4       # a noun the bible counts with this many different numbers is a unit, not a figure
DEATH = re.compile(r"(?<!near )(?<!nearly )(?<!half )(?<!almost )(?<!as good as )"
                   r"\b(?:dead|died|killed|buried|drowned|hanged|corpse)\b", re.I)
# a phrase ending in one of these is someone, not something
PERSONS = set("""man men woman women boy boys girl girls child children mother father son daughter
wife husband brother sister aunt uncle cousin widow cook guard soldier soldiers elder elders
""".split())
# where an item is kept, after the thing itself: 'the list, folded in his inside pocket'
WHERE = re.compile(r",| (?:in|on|at|under|inside|by|beside|behind|against|into|onto|upon|from|"
                   r"to|over|round|around|across) ")
DETERMINER = re.compile(r"\b(?:the|a|an|his|her|their|its|[A-Z][\w-]*'s)\s+", re.I)


def clip(text, n=CLIP):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def stem(word):
    w = word.lower().strip("'")
    for suffix in ("ies", "es", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[:-len(suffix)] + ("y" if suffix == "ies" else "")
    return w


# ------------------------------------------------------------------ people

class Person(object):
    """A cast name, the patterns that find it on the page and in a state key, and its file.

    A name with proper nouns is found by each of them that is its own: not a title, and not shared
    with another name ('Nessa' and 'Vane' for Nessa Vane; 'Shuren' for Captain Shuren). A name
    without one ('the hen woman') is found by its words after the article."""

    def __init__(self, name, source, shared=()):
        self.name = name
        self.source = source
        self.status = ""
        words = [w for w in re.split(r"[^\w'-]+", name) if w]
        proper = [w for w in words if w[:1].isupper() and w.lower() not in STOP and len(w) >= 3]
        own = [w for w in proper if w not in TITLES and w not in shared]
        if own:
            self.keys = own
            self.page = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in own))
        else:
            phrase = " ".join(w for w in words if w.lower() not in ("the", "a", "an"))
            self.keys = [phrase]
            self.page = re.compile(r"\b%s\b" % re.escape(phrase), re.I)

    def named_in(self, text):
        return any(re.search(r"\b%s\b" % re.escape(k), text, 0 if k[:1].isupper() else re.I)
                   for k in self.keys)


def cast(novel):
    """[Person] for every speaker, with the file that holds them (a profile, the roster, voices)."""
    files = {}
    folder = novel.path("bible", "cast")
    if os.path.isdir(folder):
        for fn in sorted(os.listdir(folder)):
            if fn.endswith(".md") and not fn.startswith("_"):
                name = mdio.frontmatter(novel.text("bible", "cast", fn))[0].get("name")
                if name:
                    files[str(name)] = "bible/cast/" + fn
    roster = {}
    for n, line in enumerate(novel.text("bible", "cast", "_extras.md").split("\n"), 1):
        m = ROSTER_LINE.match(line)
        if m:
            name = m.group(1).strip()
            files.setdefault(name, "bible/cast/_extras.md:%d" % n)
            roster[name] = line.rsplit("—", 1)[-1].strip()
    names = novel.speakers()
    counts = {}
    for n in names:
        for w in set(re.split(r"[^\w'-]+", n)):
            counts[w] = counts.get(w, 0) + 1
    shared = {w for w, c in counts.items() if c > 1}
    people = [Person(n, files.get(n, "bible/cast/_voices.md"), shared) for n in names]
    for p in people:
        p.status = roster.get(p.name, "")
    # a shorter name inside a longer one ("the terrace boy" in "the terrace boy's mother") is
    # matched after the longer one has been masked
    return sorted(people, key=lambda p: -len(p.keys[0]))


def items(value):
    """`Who: what · Who: what` -> [(who, what)]; an item with no colon has who ''."""
    out = []
    for part in value.split(" · "):
        who, sep, what = part.partition(": ")
        out.append((who.strip(), what.strip()) if sep else ("", part.strip()))
    return out


def held(value, people):
    """A `has`, `at` or `cost` value as [(holder, what, key)]: an item with no colon belongs to
    the holder before it ('Iven: the list · the cord' -> both Iven's). An item whose key is not a
    person ('the boathouse key: on its nail') is about a thing: holder '', key the thing."""
    out, holder = [], ""
    for who, what in items(value):
        if who and any(p.named_in(who) for p in people):
            holder = who
            out.append((who, what, ""))
        elif who:
            holder = ""
            out.append(("", what, who))
        else:
            out.append((holder, what, ""))
    return out


def dies_later(status, n):
    """True when a roster line dates the death to chapter n or later ('dead, ch 5' read while
    chapter 4 is checked: a replayed or benchmarked round, where the bible is newer than the
    draft)."""
    chs = [int(c) for c in re.findall(r"\bch (\d+)", status)]
    return bool(chs) and min(chs) >= n


def on_page(people, body):
    """{Person: first offset} for the cast the draft names, longest names first, masked."""
    found, masked = {}, body
    for p in people:
        m = p.page.search(masked)
        if m:
            found[p] = m.start()
            masked = p.page.sub(lambda x: " " * len(x.group(0)), masked)
    return found


def check_people(novel, n, ch, people, rep):
    blocks = [b for b in novel.blocks() if b.number < n]
    found = on_page(people, ch.body)
    for p in sorted(found, key=found.get):
        newest, last_seen, dead = {}, None, []
        for b in blocks:
            for line_no, key, value in b.lines:
                if p.named_in(value):
                    last_seen = b.number
                if key not in ("at", "has", "cost"):
                    continue
                mine = [(who, what) for who, what, _k in held(value, people)
                        if who and p.named_in(who)]
                if mine:
                    newest[key] = (b.number, line_no, " · ".join(w for _p, w in mine))
                for who, what in mine:
                    if DEATH.search(what):
                        dead.append((b.number, key, "%s: %s" % (who, what)))
        line = ch.line_of(found[p])
        if p.status and DEATH.search(p.status) and not dies_later(p.status, n):
            dead.append((0, "roster", p.status))
        for num, key, text in dead[-1:]:
            where = "the roster" if not num else "C%04d %s" % (num, key)
            rep.add("warn", "dead", "%s on the page (line %d); %s: \"%s\""
                    % (p.name, line, where, clip(text)))
        if last_seen is not None and n - last_seen > ABSENT:
            at = newest.get("at")
            rep.add("warn", "absent", "%s on the page (line %d); last in a block C%04d%s"
                    % (p.name, line, last_seen,
                       (", at C%04d: \"%s\"" % (at[0], clip(at[2], 110))) if at else ""))
        parts = ["%s C%04d \"%s\"" % (k, newest[k][0],
                                      clip(newest[k][2], 150 if k == "has" else 110))
                 for k in ("at", "has", "cost") if k in newest]
        if last_seen is None:
            parts.append("in no block yet")
        if p.status and p.status.lower() != "alive":
            parts.append("roster: %s" % clip(p.status, 60))
        rep.add("note", "person", "%s (line %d, %s) — %s"
                % (p.name, line, p.source, " · ".join(parts) or "no at, has or cost line"))
    return found


# ------------------------------------------------------------------ objects

def phrases(text):
    """The noun phrases after a determiner: 'the pine post and the lamp chain' -> ['pine post',
    'lamp chain']. Up to three words, stopping at a stopword, a number or punctuation; the last
    two are kept. A one-word phrase is dropped: alone, a noun like 'board' or 'hand' is on every
    page, and a key like 'the cooper' is as often a person or a place as a thing."""
    out = []
    for m in DETERMINER.finditer(text):
        words = []
        for w in re.findall(r"[\w'-]+|[^\w\s]", text[m.end():])[:3]:
            if not re.match(r"^[a-z][a-z'-]*$", w) or w in STOP or w in NUMBERS:
                break
            words.append(w)
        if len(words) >= 2:
            out.append(" ".join(words[-2:]))
    return out


def object_pattern(phrase):
    words = phrase.split()
    last = re.escape(words[-1]) + r"(?:e?s)?"
    return re.compile(r"\b%s\b" % r"\s+".join([re.escape(w) for w in words[:-1]] + [last]), re.I)


def check_objects(novel, n, ch, people, rep):
    newest = {}
    for b in novel.blocks():
        if b.number >= n:
            continue
        for _line, key, value in b.lines:
            if key != "has":
                continue
            for holder, what, thing in held(value, people):
                head = WHERE.split(re.sub(r"\([^)]*\)", "", thing or what), 1)[0]
                for phrase in phrases(head):
                    if phrase.split()[-1] in PERSONS:
                        continue                   # 'the boy's mother: five coppers'
                    newest[phrase] = (b.number, "%s: %s" % (holder or thing, what)
                                      if holder or thing else what)
    hits = []
    for phrase, (num, item) in newest.items():
        m = object_pattern(phrase).search(ch.body)
        if m:
            hits.append((m.start(), phrase, num, item))
    # two phrases from one item on one line say the same thing once
    seen = set()
    for start, phrase, num, item in sorted(hits):
        if (num, item) in seen:
            continue
        seen.add((num, item))
        rep.add("note", "object", "\"%s\" line %d — C%04d has: \"%s\""
                % (phrase, ch.line_of(start), num, clip(item)))


# ------------------------------------------------------------------ time

def beat_day(novel, n):
    text = novel.text("work", "ch%04d" % n, "beats.md")
    m = re.search(r"^day\s+(.+(?:\n\s{2,}\S.*)*)", text, re.M)
    return clip(m.group(1), 140) if m else ""


def check_time(novel, n, ch, rep):
    hits = list(TIME.finditer(ch.body))
    if not hits:
        return
    day = beat_day(novel, n)
    rows = [r for r in novel.timeline() if r.get("ch").strip().isdigit()
            and int(r.get("ch")) < n][-3:]
    rep.add("note", "time", "this chapter: %s" % (day or "no `day` line in the beat sheet"))
    for r in rows:
        rep.add("note", "time", "timeline day %s (ch %s): %s"
                % (r.get("day"), r.get("ch"), clip(r.get("what happens"), 140)))
    seen = set()
    for m in hits:
        key = (ch.line_of(m.start()), m.group(0).lower())
        if key in seen:
            continue
        seen.add(key)
        start = max(0, ch.body.rfind("\n", 0, m.start()) + 1, m.start() - 60)
        end = ch.body.find("\n", m.end())
        end = min(end if end >= 0 else len(ch.body), m.end() + 40)
        rep.add("note", "time", "line %d \"%s\" — in \"%s\""
                % (ch.line_of(m.start()), m.group(0), clip(ch.body[start:end], 110)))


# ------------------------------------------------------------------ figures

def verb(word):
    """'crossed', 'tied': a past tense after a number is not the thing counted ('fifteen crossed
    out'); 'reed', 'shed' and 'bed' are nouns."""
    return len(word) >= 5 and word.endswith("ed") and not word.endswith("eed")


def bible_figures(novel):
    """{noun stem: [(file:line, line)]} for every line of the bible and the plan's timeline that
    puts a number before a noun."""
    paths = []
    for d, _subs, files in os.walk(novel.path("bible")):
        paths += [os.path.join(d, f) for f in sorted(files) if f.endswith(".md")]
    if os.path.isfile(novel.path("plan", "timeline.md")):
        paths.append(novel.path("plan", "timeline.md"))
    out = {}
    for path in sorted(paths):
        rel = os.path.relpath(path, novel.root)
        for i, line in enumerate(mdio.read_text(path).split("\n"), 1):
            for m in FIGURE.finditer(line):
                noun = m.group(2).lower()
                if noun in STOP or noun in ADJECTIVES or verb(noun):
                    continue
                out.setdefault(stem(noun), []).append(
                    ("%s:%d" % (rel, i), line, m.group(1).lower()))
    return out


def check_figures(novel, ch, rep):
    index = bible_figures(novel)
    seen = set()
    for m in FIGURE.finditer(ch.body):
        noun = m.group(2).lower()
        key = stem(noun)
        num = m.group(1).lower()
        if (noun in STOP or noun in ADJECTIVES or key not in index or (num, key) in seen
                or verb(noun)):
            continue
        rows = index[key]
        if num in ("one", "1") and any(r[2] in ("one", "1") for r in rows):
            continue                           # 'one breath': the bible says one too, or nothing
        if len({r[2] for r in rows}) >= GENERIC:
            # a unit the bible counts every way (days, men, steps): only the same number is news
            rows = [r for r in rows if r[2] == num]
            if not rows:
                continue
        if TIME.match(ch.body, m.start()):
            continue
        seen.add((m.group(1).lower(), key))
        # the bible lines that share the most words with the draft's sentence come first
        start = max(ch.body.rfind(".", 0, m.start()), ch.body.rfind("\n", 0, m.start())) + 1
        around = set(re.findall(r"[a-z]{4,}", ch.body[start:m.end() + 80].lower()))
        lines = sorted(rows, key=lambda r: -len(around & set(
            re.findall(r"[a-z]{4,}", r[1].lower()))))[:FIGURE_LINES]
        rep.add("note", "figure", "line %d \"%s\" — %s" % (
            ch.line_of(m.start()), m.group(0),
            " · ".join("%s \"%s\"" % (r[0], clip(r[1], 120)) for r in lines)))


# ------------------------------------------------------------------ names

def check_names(novel, ch, people, rep):
    known = set()
    for term in novel.lexicon_terms() + [p.name for p in people]:
        known.update(re.sub(r"'s?$", "", w) for w in re.split(r"[^\w'-]+", term)
                     if w[:1].isupper())
    singles = {w for w in known if len(w) >= 4}
    seen = set()
    # a capitalised word mid-sentence: a name, not the head of a sentence
    for m in re.finditer(r"(?<=[a-z,;] )([A-Z][a-z]{3,})\b", ch.body):
        word = m.group(1)
        # 'three Ishens at this table' is the family, 'the Warden' one of the Wardens: not a
        # misspelling
        forms = {word, word + "s", word + "es", re.sub(r"e?s$", "", word)}
        if forms & known or word in seen:
            continue
        close = sorted(n for n in singles if near(n, word))
        if close:
            seen.add(word)
            rep.add("warn", "name", "line %d \"%s\", near %s"
                    % (ch.line_of(m.start()), word, ", ".join(close)))


# ------------------------------------------------------------------ report

class Report(object):
    def __init__(self):
        self.lines = []

    def add(self, level, kind, detail):
        self.lines.append((level, kind, detail))

    def render(self, title):
        out, counts = [title], {}
        for kind in ("dead", "absent", "name", "person", "object", "time", "figure"):
            rows = [l for l in self.lines if l[1] == kind]
            cap = CAP.get(kind)
            for level, _k, detail in rows[:cap] if cap else rows:
                out.append("%s %s: %s" % (level, kind, detail))
                counts[level] = counts.get(level, 0) + 1
            if cap and len(rows) > cap:
                out.append("note %s: %d more not shown" % (kind, len(rows) - cap))
        out.append("%d warn · %d note" % (counts.get("warn", 0), counts.get("note", 0)))
        return "\n".join(out) + "\n"


def run(novel, n, draft):
    ch = Chapter(draft, novel.channels)
    rep = Report()
    people = cast(novel)
    check_people(novel, n, ch, people, rep)
    check_objects(novel, n, ch, people, rep)
    check_time(novel, n, ch, rep)
    check_figures(novel, ch, rep)
    check_names(novel, ch, people, rep)
    return rep.render("# Pre-check — chapter %d, %s" % (n, os.path.basename(draft)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("novel")
    ap.add_argument("n", type=int)
    ap.add_argument("draft")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    from lib.novel import resolve
    novel = resolve(a.novel, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if novel is None or not os.path.isfile(a.draft):
        print("precheck: no novel at %s, or no draft at %s" % (a.novel, a.draft), file=sys.stderr)
        return 2
    text = run(novel, a.n, a.draft)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("%s: %s" % (a.out, text.rstrip().rsplit("\n", 1)[-1]))
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
