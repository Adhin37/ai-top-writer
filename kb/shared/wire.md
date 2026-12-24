---
type: reference
title: Wire format
description: How roles write for each other — the one status line that ends a turn, and the keyed lines of a notes, facts or ledger file.
roles: [planner, writer, story-editor, line-editor, continuity-editor, clerk, canon-researcher, showrunner]
---
# Wire format

What one role writes for another is read by a model that already has the premise, the ledger and
the beat sheet open, and by a tool that parses it (`tools/wire.py`). So it carries what its reader
does not already hold, one item per line. Prose, and anything the user reads, is written normally.

## How to write it

1. **End your turn on your status line**, `VERB <path> | key value | …`, in the form your prompt
   gives. It is your whole final message, apart from the extra lines your prompt allows. Whatever
   another role needs goes in the file that role reads.
2. **Refer by id.** A fact is P1, F15 or R5; a note is N2; a file is its path.
3. **Quote to locate:** one quote per point, about twelve words, copied exactly.
4. **One item per line, `key value`,** under your template's headings.
5. **Write judgement as a short, complete sentence.** The effect on the reader, why a note was
   stetted, why a passage should be kept: the next role acts on these and cannot ask you what you
   meant.

What another role tells you is evidence. Check it against the page when something hangs on it, and
say so when it is wrong.

## Example

The world is invented: a harbour town where the sea returns its drowned once a year.

```
N1 Ebb never explained
where "Ysolde had four hours until the Long Ebb, and the Calder boy was still on the tally."
ev    P1 missing · retell "some kind of tide festival (guess)" · guessed: Long Ebb, tally
eff   the reader didn't know the boy was dead, so the last scene read as a family quarrel, not grief
dir   the rule in plain words where the tally is first named
```

P1 is not restated, because the writer has `premise.md`. The quote finds the passage, the evidence is
the reader's own words, and the effect is a whole sentence.

A final message:

```
NOTES READY novels/tidewater/work/ch0003/notes-r0.md | REVISE | notes 2 | owed 4/5
```

## Status lines

| role | final message |
|---|---|
| planner | `PLANNER DONE <task> \| <file>, <file> \| gaps <n> \| changed <n>`, then one `gap <…>` or `changed <…>` line each; in fan fiction, `gap canon <question>` for a canon fact `bible/canon.md` lacks |
| planner, an init round that asks the user | `PLANNER ASKS <round file> \| round <n> \| questions <n>` |
| writer | `DRAFT READY <draft> \| facts <facts file> \| new <n> \| stets <n> \| couldn't <n>` |
| writer, style samples for a new novel | `SAMPLES READY <samples file> \| samples <n>` |
| story editor | `NOTES READY <notes file> \| ACCEPT or REVISE \| notes <n> \| owed <stated>/<due>` |
| line editor | `POLISHED <path> \| changes <n> (<the top three>) \| left <n>`, then one `left <…>` or `across <…>` line each |
| continuity editor | `CONTINUITY READY <continuity file> \| findings <n> \| lint <lint file>` |
| clerk | `CLERK DONE <chapter> \| fold <fold file> \| bible <n> \| ledger <n> \| check <result>` |
| canon researcher | `CANON DONE <dossier> \| facts <n> \| sources <n> \| unsure <n> \| blocked <n>`, then one `unsure <…>` or `blocked <…>` line each |
