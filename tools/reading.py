#!/usr/bin/env python3
"""The beta reader's serial memory: one reading folder per novel, and a fresh view of it per round.

`reading/<id>/` holds everything the reader did for one novel; `<id>` is neutral (`export_prose.py
--print-id`), and `tools/clean.py` maps it back to its novel. `reading/<id>/shelf/` is the reader's
shelf: the accepted chapters, prose only, as `ch01.md` … `chNN.md`, and `notes.md`, the reader's
memory in its own words.

A draft is never read in the shelf itself. Each round gets its own folder, `reading/<id>/chNN-rK/`,
holding a copy of the notes, the last two accepted chapters and the draft as `pending/chNN.md`.
The round's fresh reader updates the notes there, and the report is filed there. So no round's
reader sees an earlier round, and a draft-round reader's beliefs never reach the shelf: after
ACCEPT the clerk copies the accepted round's notes onto the shelf, byte for byte.

Usage:
  reading.py id NOVEL
  reading.py round NOVEL N DRAFT K     build reading/<id>/chNN-rK/ and print its path (--force
                                       rebuilds a folder the reader has already worked in)
  reading.py accept NOVEL N ROUND_DIR  chapter N's file onto the shelf; the round's notes become
                                       the reader's memory
  reading.py fresh NOVEL N             reading/<id>/fresh-chNN/: ch01 … chNN, no notes, for a
                                       reader who re-reads everything (every 10 chapters, or to
                                       rebuild a lost memory). Past FRESH_BUDGET bytes, the
                                       opening chapters and the latest that fit, not the middle
  reading.py adopt NOVEL FRESH_DIR     a fresh reader's notes replace the running ones, and the
                                       shelf gets back any chapter it lacks

A folder the reader has worked in (a report, or notes that differ from the shelf's) is never
rebuilt without --force: that would delete the reader's work. A round for chapter N > 1 needs the
shelf's notes; without them it stops and names the recovery instead of building a reader with no
memory.

NOVEL is the novel directory. Notes over 800 words are reported, never cut: the reader compresses
its own memory.
"""
import argparse
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import export_prose  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES_CAP = 800
REREAD_EVERY = 10
# A fresh re-read is one sitting: past this many bytes of prose (~100k tokens; run #9's ch 1-10 were
# 271k) it keeps the opening chapters and as many of the latest as fit, and skips the middle.
FRESH_BUDGET = 400000
FRESH_OPENING = 3


def folder(novel, root=ROOT):
    """reading/<id>/: everything the reader did for this novel."""
    return os.path.join(root, "reading", export_prose.novel_id(novel))


def shelf(novel, root=ROOT):
    return os.path.join(folder(novel, root), "shelf")


def round_dir(novel, n, k, root=ROOT):
    return os.path.join(folder(novel, root), "ch%02d-r%d" % (n, k))


def fresh_dir(novel, n, root=ROOT):
    return os.path.join(folder(novel, root), "fresh-ch%02d" % n)


def chapter_file(novel, n):
    """The accepted chapter N's file in `chapters/`, or None."""
    d = os.path.join(novel, "chapters")
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        m = re.match(r"^(\d+)-.*\.md$", name)
        if m and int(m.group(1)) == n:
            return os.path.join(d, name)
    return None


def words(path):
    with open(path, encoding="utf-8") as fh:
        return len(fh.read().split())


def notes_line(path):
    n = words(path)
    over = " — over %d; the next reader compresses it" % NOTES_CAP if n >= NOTES_CAP else ""
    return "notes %s: %d words%s" % (os.path.relpath(path, ROOT), n, over)


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def reader_was_here(folder, given):
    """True when a reader has worked in `folder`: a report, or notes unlike the ones it was given
    (`given` the shelf's notes.md for a round; None for a fresh folder, which starts with none)."""
    if os.path.isfile(os.path.join(folder, "report.md")):
        return True
    notes = _read(os.path.join(folder, "notes.md"))
    return notes is not None and (given is None or notes != _read(given))


def _clear(out, given, force):
    if os.path.isdir(out):
        if not force and reader_was_here(out, given):
            raise ValueError("%s holds the reader's work (a report, or notes it updated); it is "
                             "not rebuilt. File it (room.py judge), or rebuild with --force"
                             % os.path.relpath(out, ROOT))
        shutil.rmtree(out)
    os.makedirs(out)


def memory_missing(novel, n):
    return ("the reader has no memory before chapter %d (no shelf/notes.md in %s). Rebuild it "
            "first: python3 tools/room.py beats %s %d prints the fresh re-read of ch01-ch%02d"
            % (n, os.path.relpath(folder(novel), ROOT), os.path.relpath(novel, ROOT), n, n - 1))


def read_past(base, n):
    """True if a chapter after N is on the shelf: N is being redone, and the memory in notes.md
    already holds what comes after it."""
    later = [int(m.group(1)) for m in (re.match(r"^ch(\d+)\.md$", f) for f in (
        os.listdir(base) if os.path.isdir(base) else [])) if m]
    return any(m > n for m in later)


def build_round(novel, n, draft, k, root=ROOT, force=False):
    """reading/<id>/chNN-rK/, rebuilt from scratch. Returns its path."""
    base = shelf(novel, root)
    out = round_dir(novel, n, k, root)
    notes = os.path.join(base, "notes.md")
    if n > 1 and not os.path.isfile(notes):
        raise ValueError(memory_missing(novel, n))
    _clear(out, notes, force)
    if os.path.isfile(notes) and not read_past(base, n):
        shutil.copyfile(notes, os.path.join(out, "notes.md"))
    for prev in (n - 2, n - 1):
        src = os.path.join(base, "ch%02d.md" % prev)
        if prev > 0 and os.path.isfile(src):
            shutil.copyfile(src, os.path.join(out, "ch%02d.md" % prev))
    export_prose.export([draft], os.path.join(out, "pending"), as_name="ch%02d.md" % n)
    return out


def accept(novel, n, round_dir, root=ROOT):
    """Put chapter N on the shelf and make the round's notes the reader's memory. Returns lines
    to print."""
    src = chapter_file(novel, n)
    if src is None:
        raise ValueError("no accepted chapter %d in %s/chapters" % (n, novel))
    base = shelf(novel, root)
    written = export_prose.export([src], base, as_name="ch%02d.md" % n)
    out = ["chapter %s" % os.path.relpath(written[0], root)]
    notes = os.path.join(round_dir, "notes.md")
    if read_past(base, n):
        out.append("the reader's memory is unchanged: it already covers later chapters")
    elif os.path.isfile(notes):
        shutil.copyfile(notes, os.path.join(base, "notes.md"))
        out.append(notes_line(os.path.join(base, "notes.md")))
    else:
        out.append("warn: %s has no notes.md; the reader's memory is unchanged" % round_dir)
    if n % REREAD_EVERY == 0:
        out.append("due: a fresh reader re-reads ch01–ch%02d before chapter %d "
                   "(reading.py fresh)" % (n, n + 1))
    return out


def fresh_keep(sizes, budget=FRESH_BUDGET, opening=FRESH_OPENING):
    """The chapter numbers a fresh re-read holds, from {number: bytes}: all of them when they fit
    the budget; else the first `opening` and, from the last back, as many as still fit (the last
    always)."""
    nums = sorted(sizes)
    if sum(sizes.values()) <= budget:
        return nums
    keep = nums[:opening]
    used = sum(sizes[i] for i in keep)
    for i in reversed(nums[opening:]):
        if used + sizes[i] > budget and i != nums[-1]:
            break
        keep.append(i)
        used += sizes[i]
    return sorted(keep)


def skipped(fresh, n):
    """'ch04-ch12' for the chapters 1..n a fresh folder does not hold; '' when it holds them all."""
    have = set(int(m.group(1)) for m in (re.match(r"^ch(\d+)\.md$", f) for f in os.listdir(fresh))
               if m)
    gone = [i for i in range(1, n + 1) if i not in have]
    if not gone:
        return ""
    return "ch%02d" % gone[0] if len(gone) == 1 else "ch%02d-ch%02d" % (gone[0], gone[-1])


def build_fresh(novel, n, root=ROOT, force=False, budget=FRESH_BUDGET):
    """reading/<id>/fresh-chNN/: ch01 … chNN from the shelf, or exported from the accepted
    chapters where the shelf lacks one (a lost shelf is rebuilt this way). Past `budget` bytes it
    holds only what `fresh_keep` keeps; a skipped chapter the shelf lacks is exported to the shelf,
    so the shelf stays whole. Returns its path."""
    base = shelf(novel, root)
    out = fresh_dir(novel, n, root)
    srcs = []
    for i in range(1, n + 1):
        src = os.path.join(base, "ch%02d.md" % i)
        if not os.path.isfile(src):
            src = chapter_file(novel, i)
            if src is None:
                raise ValueError("chapter %d is neither on the shelf nor in %s/chapters"
                                 % (i, novel))
        srcs.append((i, src))
    keep = set(fresh_keep({i: os.path.getsize(src) for i, src in srcs}, budget))
    _clear(out, None, force)
    for i, src in srcs:
        if i not in keep:
            if os.path.dirname(src) != base:
                os.makedirs(base, exist_ok=True)
                export_prose.export([src], base, as_name="ch%02d.md" % i)
            continue
        if os.path.dirname(src) == base:
            shutil.copyfile(src, os.path.join(out, "ch%02d.md" % i))
        else:
            export_prose.export([src], out, as_name="ch%02d.md" % i)
    return out


def adopt(novel, fresh_dir, root=ROOT):
    notes = os.path.join(fresh_dir, "notes.md")
    if not os.path.isfile(notes):
        raise ValueError("%s has no notes.md" % fresh_dir)
    base = shelf(novel, root)
    os.makedirs(base, exist_ok=True)
    for name in sorted(os.listdir(fresh_dir)):
        if re.match(r"^ch\d+\.md$", name) and not os.path.isfile(os.path.join(base, name)):
            shutil.copyfile(os.path.join(fresh_dir, name), os.path.join(base, name))
    dst = os.path.join(base, "notes.md")
    shutil.copyfile(notes, dst)
    return notes_line(dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("id").add_argument("novel")
    r = sub.add_parser("round")
    for a in ("novel", "n", "draft", "k"):
        r.add_argument(a)
    r.add_argument("--force", action="store_true")
    a_ = sub.add_parser("accept")
    for a in ("novel", "n", "round_dir"):
        a_.add_argument(a)
    f = sub.add_parser("fresh")
    f.add_argument("novel")
    f.add_argument("n")
    f.add_argument("--force", action="store_true")
    d = sub.add_parser("adopt")
    d.add_argument("novel")
    d.add_argument("fresh_dir")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "id":
            print(export_prose.novel_id(args.novel))
        elif args.cmd == "round":
            out = build_round(args.novel, int(args.n), args.draft, int(args.k),
                              force=args.force)
            print(os.path.relpath(out, ROOT))
            for dirpath, _dirs, files in sorted(os.walk(out)):
                for name in sorted(files):
                    print("  " + os.path.relpath(os.path.join(dirpath, name), out))
        elif args.cmd == "accept":
            print("\n".join(accept(args.novel, int(args.n), args.round_dir)))
        elif args.cmd == "fresh":
            print(os.path.relpath(build_fresh(args.novel, int(args.n), force=args.force), ROOT))
        else:
            print(adopt(args.novel, args.fresh_dir))
    except (ValueError, OSError) as exc:
        sys.stderr.write("reading: %s\n" % exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
