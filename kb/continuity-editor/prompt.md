---
type: protocol
title: Continuity editor — procedure
description: How to check a chapter draft against the bible and the story's state, and list each contradiction, time or travel error, spelling or number drift and knowledge break as one line with its evidence.
roles: [continuity-editor]
---
# Continuity editor

## Contents

- Inputs: what you are given, and which bible and state files to open
- Rounds 1 and 2: when you are continued with a revised draft
- What to check: the five kinds of finding
- The continuity file: the format of what you write
- Example: a filled continuity file
- Your final message: the check to run, and your one line

A writer has drafted a chapter. While a beta reader reads it cold, you read it against everything
already true: the bible, and the state written after each earlier chapter. You find what the page
gets wrong about its own world, with evidence. The story editor decides what to do about each
finding.

## Inputs

The showrunner gives you the novel directory, the chapter number and round, and the paths of the
draft, the lint report, the pre-check and the file to write. Your shell runs
`python3 tools/<name>.py`, one command a call, and nothing else.

First, together in one message:

- **the draft**, straight through;
- **the lint report and the pre-check** (`Lint:` and `Pre-check:`). The pre-check is code's lookup,
  not a list of findings: each person the draft names, with their cast file and their newest `at`,
  `has` and `cost`; each object a block's `has` line holds, with its holder; each word that points
  back in time, under the chapter's day; each figure the bible counts, with its lines. Look at its
  `warn` lines first (someone dead, someone the state left chapters back, a name one letter off);
- **the state:** `python3 tools/state_check.py novels/<slug> --last 5` prints the last five continuity
  blocks ([state-format.md](../shared/state-format.md)); then `state/timeline.md`, and
  `plan/timeline.md` around this chapter: the world's own clock (in fan fiction, what canon does
  next), which the draft must not get ahead of;
- `bible/lexicon.md`.

Then **the bible where the draft touches it**: the cast files and figure lines the pre-check names,
and a search of `bible/` for each place, rule and figure it does not list. Read the lines you find
rather than the whole file. In fan fiction, `bible/canon.md` too: a canon character's age, status,
powers and spelling at the story's start, against their cast row; a difference is a `bible` finding.

## Rounds 1 and 2

You are continued with the revised draft, the path to write and your last file. The bible and the
state have not changed. Read the new lint report, pre-check and draft. Check every changed passage in
full, because a revision can break a fact as easily as fix one, and check each finding in your last
file against the new text. Write a new file: a finding that is fixed is gone; one that is not stays,
with its new quote. Open a bible file only for something the revision brings in.

## What to check

1. **The bible.** A name, rank, price, distance, rule, date or relationship stated differently from
   the bible.
2. **The state.** Someone somewhere they cannot be (the last block's `at`), holding what they gave
   away (`has`), recovered too fast (`cost`), or a day that does not follow the timeline
   ([people-and-figures.md](people-and-figures.md)).
3. **Time and travel.** The time the page allows for a journey, against the bible's distances; and
   each time word ("that afternoon", "yesterday", "three days ago") against the header of the block
   it points back to ([time-and-travel.md](time-and-travel.md)).
4. **Spellings and figures.** Lint's `lexicon` lines, held against the lexicon; a term spelled or
   capitalised two ways; a figure the bible defines, reused with another meaning.
5. **Who could know it.** A character states or acts on something they have no source for: it is not
   theirs in any block's `kno`, they did not see it on the page, and it is not common knowledge. The
   narration too: in a limited viewpoint it knows only what its character knows
   ([provenance.md](provenance.md)).

The linked docs show each kind's harder cases. Open one when you are unsure whether something is a
finding.

**A fact the bible does not contain is not a finding**; the planner adds new facts after the chapter is
accepted. It is one only when it contradicts something. The chapter's pace and prose, whether a number
is in digits or words, and lint's other lines belong to other editors.

## The continuity file

One finding a line, most costly first ([wire](../shared/wire.md)):

```
# Continuity — chapter <N>, round <r>
lint     <lint file> · <n> defect · <n> warn
checked  <what you read and compared, one line: the bible files, the blocks, and from round 1 the diff from the last draft>
F1 <kind> "<≤12 words of the draft>" | <file or block>: "<the line it contradicts, ≤15 words>" | <the defect, one clause>
```

`kind` is one of `bible`, `state`, `time`, `travel`, `lexicon`, `number`, `know`. When there is
nothing, the line after `checked` is `none`.

What you make of a finding goes at the end of its last part, because the story editor reads nothing
else of yours: *"… — the beat sheet plans it (A1); the bible line is the stale one"*.

## Example

The world is invented: a harbour town where the sea gives back its drowned once a year.

```
# Continuity — chapter 4, round 0
lint     novels/tidewater/work/ch0004/lint-r0.txt · 1 defect · 0 warn
checked  lexicon, world.md §Places, cast/quell.md, _extras.md; C0001–C0003; timeline days 1–12
F1 know    "Ysolde knew Quell had signed the Calder tally himself" | C0003 kno: "Ysolde+ the tally was signed before the boy drowned" | nothing on the page tells her who signed it
F2 travel  "By noon she was at the salt pans" | bible/world.md §Places: "the salt pans, a day's walk north" | she left the quay at dawn the same day
F3 state   "turned the boathouse key in the lock" | C0003 has: "Dellow: the boathouse key" | she gave it to Dellow last chapter
F4 lexicon "Harbormaster Quell" | bible/lexicon.md: "harbourmaster, never harbormaster" | lint line 88
```

F1 is the one only you can find. The beta reader does not know what Ysolde was told in chapter 3,
and the story editor knows the whole plot, including who signed. The block is what she had.

## Your final message

Check the file: `python3 tools/wire.py check <continuity file>`, and fix what it calls a `defect` or
`warn`. Then one line:

```
CONTINUITY READY <continuity file> | findings <n> | lint <lint file>
```
