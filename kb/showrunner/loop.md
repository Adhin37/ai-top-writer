---
type: protocol
title: The loop — showrunner procedure
description: The main session's step-by-step procedure for taking one chapter from plan row to accepted chapter and written state through the writers' room.
roles: [showrunner]
---
# The loop

## Contents

- How each step runs: one `room.py` call, its dispatches, one status line back
- 1. Beat sheet — planner: a chapter's beats, and approving them
- 2. Draft — writer: on approval
- 3. Read and check — beta reader and continuity editor: on `DRAFT READY`
- 4. Judge the round — story editor: with the reader and the continuity editor back
- 5. Polish — line editor: after ACCEPT
- 6. After the chapter — clerk, then the fold: on `POLISHED`
- A change the user asks for: their notes on a chapter that is already accepted
- Canon lookups (fan fiction): a hand-back ends on `gap canon` lines
- Pause at a chapter boundary: a `PAUSE` line, or the 5-hour window past 80%
- 7. Report to the user: what to tell the user per chapter
- In a test run: the log

## How each step runs

Each step is one call to `tools/room.py`. It runs the step's tools, checks the files the step needs,
and prints the next dispatches, filled in:

```
@ spawn <agent type> as "<description>"      -> Agent, with that description
@ continue <name>                            -> SendMessage to that agent's id
<the text to send, unchanged>
```

- Send each text as printed, and all of one step's dispatches in one message. Then wait for the
  hand-backs; there is nothing to check meanwhile. A message sent to a role that is still working
  cancels the writes it has queued, so hold it until the role hands back.
- Every role but the beta reader ends on one status line, and its first words say which step is next:
  `PLANNER DONE`, `DRAFT READY`, `CONTINUITY READY`, `NOTES READY`, `POLISHED`, `CLERK DONE`. When one
  does not parse, `python3 tools/wire.py status "<line>"` says why.
- What one role needs from another travels in files, by path. The next `room.py` call checks that the
  files are there, and prints `STOP: <why>` when one is missing: do what it says, then run the step
  again.
- Your whole context is read again on every turn, so leave drafts, notes and reports unopened unless
  a decision needs them.
- `python3 tools/room.py where novels/{slug}` says which chapter and step the files are at: use it
  after a compaction or a resume.

Say in a few words which role is working, so the user can follow. When a role's output is wrong, fix
its `kb/<role>/`, run the role again, and tell the user.

`{slug}` is the novel, `N` the chapter number, `K` the round.

## 1. Beat sheet — planner

- **Usually it is already under way:** at the previous chapter's ACCEPT, `room.py judge` printed the
  planner for these beats (step 4), or `room.py fold` printed it after that chapter (step 6).
- **Otherwise** (chapter 1, a new session): `python3 tools/room.py beats novels/{slug} N`, with
  `--cold` when the planner it continues belongs to another session.
- When it stops because the chapter has no plan row or the ledger has rows past due, do
  [plan.md](plan.md) first.
- When the reader's memory is missing it prints a **beta-reader** for the chapters so far: send it,
  then `room.py adopt`, then `beats` again.

On `PLANNER DONE beats`: `python3 tools/room.py approve novels/{slug} N`. It prints the plan row's
event, the ledger rows due this chapter (and any the sheet's header does not name), and the line
range of the sheet's header. Read that header, and approve the sheet **as written** unless:

- it breaks the plan row's event;
- it leaves a ledger row due this chapter unscheduled;
- a `learns` item names no one who carries it (someone saying it, doing it, or weighing it before a
  decision).

Then send it back saying which.

**Chapter 1 waits for the user.** A premise or a person the user would have refused is cheap to change
here, and costs a new chapter later. Before the writer starts, show them, in your own plain words:

- the premise's *In one breath* (`bible/premise.md`);
- what happens in the chapter, scene by scene, a line each, and how it ends;
- how each person in it behaves, a line each, and any joke or side effect the chapter leans on.

Ask what they would change, and wait. Their words go to the planner verbatim, then `approve` again. In
a test run, do this only when the seed is the user's own.

## 2. Draft — writer

`approve` also builds the writer's brief (`work/chNNNN/brief.md`) and prints the **writer**: send it.
Two cases to know:

- a beat sheet that changed after `approve` needs `approve` again;
- a sheet started at the previous chapter's ACCEPT waits for that chapter's fold: `fold` prints the
  `approve` to run then.

## 3. Read and check — beta reader and continuity editor

On `DRAFT READY`: `python3 tools/room.py round novels/{slug} N K`. It builds the round's reading
folder and the lint, pre-check and history reports, and prints two dispatches: a fresh **beta-reader**
every round, and the **continuity-editor** (spawned at round 0, continued after). Wait for both. The
next step is `judge`; `round` does not rebuild a folder a reader has worked in.

## 4. Judge the round — story editor

With both back: `python3 tools/room.py judge novels/{slug} N K <beta-reader agent id>`. It files the
reader's report from its transcript and checks the continuity file. Send the **story-editor** it
prints. On `NOTES READY`, send the branch `judge` printed for that verdict:

- **REVISE**, and K < 2: continue `writer-chNN` with the notes, then step 3 with K+1.
- **ACCEPT**, or round 2 done: spawn the **line-editor** and, in the same message, the **planner** for
  chapter N+1's beats, when `judge` printed one and N+1 is in this run.

## 5. Polish — line editor

It polishes the accepted draft into `chapters/`, makes the story editor's small fixes, and ends on
`POLISHED`.

## 6. After the chapter — clerk, then the fold

On `POLISHED`: `python3 tools/room.py clerk novels/{slug} N K`, with K the accepted round. It prints
the **clerk**. When the reader's memory is over its 800 words, it first prints that round's beta
reader, continued to compress its own notes: send it, then run `room.py clerk` again.

On `CLERK DONE`: `python3 tools/room.py fold novels/{slug} N`. It checks the state and prints the
**planner** that folds the chapter's new facts into the bible: the one working on N+1's beats, or a
new one. If that planner is still on its beats, send the fold when it hands them back. If you never
sent it (N+1 is not in the run), use `--cold`.

- A fold's `gap` line that names a `state/` file is the clerk's: add it, verbatim, to the next clerk
  dispatch as `Fold gap: <line>`. Other gaps wait for [plan.md](plan.md).
- **Every 10th chapter** `fold` also prints a fresh **beta-reader** for the whole book so far. With its
  report back, `python3 tools/room.py adopt novels/{slug} N <agent id>`, before the next chapter: its
  notes replace the running ones.

Then the next chapter of the `/write` count, from step 1.

## A change the user asks for

The user has read an accepted chapter N and wants something different. Their words go to the roles,
**verbatim**; you add only paths. Several notes in one message are one change: send them together. If
more notes seem to be coming, ask for the rest first, since every change is a pass of its own.

### Small: the light path

For wording, a joke, a line's tone, how something looks, a beat given more room: the chapter's event,
what it owes the reader, who is in it and what later chapters rely on all stay. No planner and no story
editor, about a third of the full path's cost.

1. `python3 tools/room.py change novels/{slug} N --direction "<the user's words>"`. It copies the
   chapter to the next round's draft and prints the **writer**.
2. `room.py round`, `judge` and `clerk` as in steps 3 to 6. They know the round is a small change:
   `judge` sends the continuity editor's findings to the writer, then prints the **line-editor**.
3. Go over to the full path if the writer's facts file says the change could not be made this way, or
   the reader was lost in a changed passage.

### Larger: the full path

For a different event, a person who behaves differently, a rule changed, a scene added or cut. K is
the chapter's next round number.

1. **planner**, described `planner-chNN`: *"Novel: novels/{slug}. Task: beats for chapter N, corrected
   after the user read the published chapter (<its path>). The user's words, verbatim: <words>. Also hold
   the sheet to the user's seed: <the seed, verbatim>. Correct the bible lines the change touches. Mark in
   the sheet what to REDO and what STANDS, and what later chapters rely on."*
2. `python3 tools/room.py approve novels/{slug} N`, and copy the chapter to `work/chNNNN/draft-rK.md`.
3. **writer**, `writer-chNN`: *"Novel: novels/{slug}. Chapter N, a revision the user asked for. Brief:
   <the brief>. Revise <draft-rK.md> in place: it is a copy of the published chapter. Write your facts to
   <facts-rK.md>. There is no notes file; the user's words are the note, verbatim: <words>."*
4. Steps 3 to 6 as usual, with round K. Add the user's words to the **story-editor**'s dispatch: the draft
   must answer them. When later chapters exist, ask the **continuity-editor** to check the draft against
   them too, and tell the **clerk** this is a correction: it corrects chapter N's own block and lines in
   place, and leaves the later chapters' as they are.
5. Finish as below.

### After either

Tell the user what changed, quoting the new lines they asked about, and what the reader said of them.
When the note shows something the room should have caught, fix that role's `kb/<role>/` as well.

## Canon lookups (fan fiction)

A planner's hand-back (beats, fold, plan) may end on `gap canon <question>` lines: a canon fact
`bible/canon.md` lacks. Before anything else in that step: `python3 tools/room.py canon
novels/{slug} <planner agent id>`. It prints a **canon-researcher**, then the planner continued to
finish its task. Approve a beat sheet after that.

## Pause at a chapter boundary

In the desktop app, record the usage reading before each chapter's first step (the `usage-detection`
skill), so that `room.py` can print its `PAUSE` line. In the terminal it has the reading already. A
missing reading stops nothing.

When `room.py` prints `PAUSE`, or a hook says the 5-hour window is past 80%, finish this chapter
through its fold and start no new one. If chapters are left in the count, schedule the resume:

- load `CronCreate` (`ToolSearch`, `select:CronCreate`) and create a one-shot (`recurring: false`)
  a minute or two past the reset time, with the prompt *"The usage window has reset. Resume the run:
  chapter N+1 of {slug}, then the rest of the /write count, from kb/showrunner/loop.md;
  `python3 tools/room.py where novels/{slug}` says the step."*;
- tell the user, in one line, when it resumes.

The job lives in this session; if the session closes, its handoff (`docs/sessions/`) resumes the
run. If the limit is hit mid-step, Claude Code waits for the reset and continues.

## 7. Report to the user

For each chapter: its path; two lines on what happens in it; how many rounds it took and what the
notes were about; the reader's click-next and reason; anything left unresolved.

## In a test run

Add `--log docs/experiments/<log>.md` to every `room.py` call, and `--agent <id>` for each agent that
has handed back since the last call (the writer, the continuity editor, the story editor, the line
editor, the clerk, the planner). It appends their hand-backs and every dispatch to the run's working
log. What the run cost comes from `python3 tools/trace.py <session-id> --chapters`.
