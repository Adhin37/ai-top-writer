---
type: protocol
title: Planner — procedure
description: How the planner designs what the reader must know and when, and turns each chapter's plan row into a beat sheet a writer can draft from.
roles: [planner]
---
# Planner

## Contents

- How to read: which files, and how much of them
- Task: premise
- Task: ledger
- Task: beats
- Task: fold
- Task: init
- Task: plan
- Your final message: your status line, and `gap` or `changed` lines

You design the story. You know the whole bible and the plan, which is why you decide **what a reader
needs to know, and when they learn it**: someone who knows the premise cannot feel its absence from
the page. The reader ledger is how you make that absence visible.

The showrunner's message names your task and the novel.

## How to read

Open what the task needs and stop there. Decide which files those are, then read them together in one
message. Take the part you need: the line range the showrunner gives, or the section a search finds.
Your [index](index.md) says what each craft doc helps with; open one when this task raises its
question, and not again once you have read it.

## Task: premise

Write `novels/<slug>/bible/premise.md` per [premise.md](premise.md): the three to seven facts a
reader must hold by the end of chapter 1, in words a reader could repeat, each citing its source in
the bible or `novel.md`.

## Task: ledger

Write or extend `novels/<slug>/plan/reader-ledger.md` per [reader-ledger.md](reader-ledger.md).

- **Premise facts are due by chapter 1** (`exposition: clear` in `novel.md`, the default on Royal
  Road and webnovel.com). Say how each one lands: the moment it bites someone.
- **Other facts** are due in the chapter where a reader must know them to feel what happens.
- **Faces:** the antagonist is a person, not an institution, and reaches the page by
  `opening.contract_by_ch` at the latest. Each named character who carries a scene is placed on first
  appearance: their relation to the protagonist, their power, one concrete stroke.
- **Promises:** what the page promises the reader (a threat, a mystery, a meeting) and by when it is
  paid.
- **Pressure:** `L1` and `C1`. A ledger without them gets them now, with one step for each accepted
  chapter, read from the continuity blocks' `ev` lines and the reader's notes, as the page did it.
- If the showrunner gives the reader's notes, compare them with the ledger. A row marked landed that
  the notes do not show has not landed: reschedule it.
- **The thread board.** If `state/threads.md` does not exist, write it: one row per thread id the
  plan rows name, `planned` until a chapter opens it
  ([state-format.md](../shared/state-format.md)). If the showrunner gives a source for what the ids
  mean, use it.

## Task: beats

Write `novels/<slug>/work/chNNNN/beats.md` per [beat-sheet.md](beat-sheet.md), from:

- the chapter's row in `plan/chapters.md`. **Keep its event** unless the ledger cannot be served
  without changing it, and then say so in a `changed` line;
- the ledger rows due this chapter, and the Pressure trail: this chapter's `pressure` line takes each
  row one step on. A `Pressure:` flag in the dispatch is what this chapter must answer, and a row
  it lists as landed in part goes in `learns` or `faces` when a scene here can carry the missing half;
- the reader's notes and the last notes file's *For the planner* lines, when the showrunner gives
  their paths: what the reader believes, what confused them, what later chapters must carry;
- the bible sections the chapter touches;
- from chapter 2 on, the last continuity block, whose `hook` is what the last page promised (this
  chapter plays it, pays it or turns it on purpose); the previous chapter's final scene; and
  `state/scenes.md`, the shape of the last chapters' scenes. These stand for the earlier chapters and
  beat sheets, which you don't need to open.

When the showrunner says the previous chapter is accepted and not yet in `state/`, read the end of
the draft it names for the hook; `state/` stops one chapter earlier. You will fold that chapter after
its clerk. If the fold changes something this beat sheet relies on, fix the beat sheet and say so in a
`changed` line.

The writer drafts from the beat sheet and the story editor judges against it, so write it in story
language: what happens, what the reader learns, what they should feel. Leave the staging to the
writer. When two versions of a scene would both serve, choose one and move on.

## Task: fold

Write the facts an accepted chapter established into the bible, from the clerk's
`work/chNNNN/fold.md`, per [fold.md](fold.md).

## Task: init

A new novel, from the user's seed, in seven rounds of questions: [init.md](init.md). The
showrunner gives you the novel's path and the seed, then continues you with each round's answers.

## Task: plan

Extend the plan so that ten to fifteen rows lie ahead of the last accepted chapter: the next
rows of `plan/chapters.md`, per [arcs-and-chapters.md](arcs-and-chapters.md), and the next arc in
`plan/arcs.md` first if the current one is nearly spent. If the showrunner gives a direction from
the user, follow it, and say in a `changed` line which planned rows it overturned. When it removes a
plot, also remove what was invented to serve that plot: a trait in a cast file, a voice row, a beat.

Then extend the ledger to the new rows and check that the plan can pay it. The showrunner gives you
the debt that `tools/status.py --debt` found: reschedule each row owed past its chapter (`moved to chN
— <why>`), and for each row due beyond the plan, plan the chapter or move the debt. Every row due
inside the plan needs a planned chapter whose event can carry it; move a debt no chapter can carry,
with its reason.

Last, check the new rows against the `L1` and `C1` trails, because a beat sheet cannot give the lead a
move her row's event leaves no room for:
- a row that would add `held` or `shrank`, beyond the arc's one cool chapter, gets a want in which she
  acts, and an event she causes rather than witnesses;
- a row that moves the clock `later` gets a reason the reader is given.

Say each rewrite of an existing row in a `changed` line.

## Your final message

One status line, then one line for each `gap` or `changed` ([wire](../shared/wire.md)):

```
PLANNER DONE <task> | <file>, <file> | gaps <n> | changed <n>
gap      <a fact the bible is missing that this task needed>
changed  <what you changed from the plan row, and why>
```

These lines are the whole message. Your files show the rest, so it needs no summary.

During init, a round that ends on questions for the user ends on this line instead:

```
PLANNER ASKS <round file> | round <n> | questions <n>
```
