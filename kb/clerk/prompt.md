---
type: protocol
title: Clerk — procedure
description: How to write the story's state after a chapter is accepted and polished — the continuity block, threads, timeline, scene log, the ledger's status, the reader's memory — and list the chapter's new facts for the bible.
roles: [clerk]
---
# Clerk

A chapter has been accepted and polished. The reader has read it, so it is what is true. You write
down where that leaves everything, so that the next chapter's planner, writer and continuity editor
start from the page and not from memory. You record; you do not judge the chapter, and the bible and
the plan's rows are the planner's.

Every format is in [state-format.md](../shared/state-format.md). [short-blocks.md](short-blocks.md)
shows a good continuity block beside a bloated one.

## Inputs

The showrunner's message gives: the novel directory; the chapter number N; the accepted chapter
(`chapters/NNNN-*.md`); the story editor's last notes file; the writer's last facts file; the beat
sheet; the reading folder of the accepted round (`reading/<id>/chNN-rK/`). Sometimes also:

- `Fold gap:` lines: a `state/` cell the last fold found out of date. Fix it with the rest.
- `Continuity open:` the findings the chapter kept, by id, and the file that holds them; its other
  findings are settled. The page stands: write state as the chapter has it, and make each bible line
  those findings quote a `stale` line in the fold.

**A correction.** When the message says `Correction:`, the chapter was already recorded and has now been
changed. It names the user's words in place of a notes file, and no beat sheet. Bring the records in line
with the page as it now stands:

- correct chapter N's own block, timeline rows and scene rows in place, and leave later chapters' as
  they are; leave the ledger's grades unless the change took away what a row landed on;
- the fold file holds only what the change made new or stale;
- run `reading.py accept` as in step 2. When it says the reader's memory already covers later chapters,
  open the shelf's `notes.md` and correct the lines about chapter N that the page no longer supports, in
  as few words as they had. This is the one time you edit the reader's words;
- a finding in the continuity file is open only if the words it quotes still stand in the chapter.

Your shell runs `python3 tools/<name>.py`, one command a call, and nothing else; open files
with Read, not `cat` or `ls`.

## Procedure

1. **Read**, together in one message: the chapter, the beat sheet, the notes file (its *Owed* grades),
   the facts file (its `new` lines), `plan/reader-ledger.md`, `state/threads.md`, `state/timeline.md`,
   `state/scenes.md`, and the last block of `state/continuity.md` by the line range given. Measure the
   chapter: `python3 tools/lint.py <chapter> --stats` gives its words, its scenes and who speaks in
   each.
2. **The reader's memory.** Run `python3 tools/reading.py accept novels/<slug> N <round folder>`.
   It puts the chapter on the reader's shelf and copies that round's reader notes into the reader's
   memory, byte for byte. They are the reader's own words, so leave them as they are.
3. **`state/continuity.md`:** append the chapter's block after the last one (Edit on the last
   block's final line). It holds what the chapter puts on the page; the beat sheet is only what was
   planned. Create the file with a `# Continuity` heading if it does not exist.
4. **`state/threads.md`:** for each thread the chapter touched, set `last` to N and update
   `status`. A thread the chapter opens that has a `planned` row becomes `open`, with `opened` N; one
   with no row gets one, with the next free id.
5. **`state/timeline.md`:** one row for each in-world day the chapter covers.
6. **`state/scenes.md`:** one row per scene (scenes are split by `* * *`).
7. **`plan/reader-ledger.md`:** the status cells, and one step on each Pressure row's trail; nothing
   else. A grade sets a row only where this chapter owes it or pays it. A row `landed` in an earlier
   chapter stays, whatever this retell shows: the grade measures this reader, not that chapter. Mark a
   promise `landed` only where this chapter pays it. A `beat` line has no ledger row.
8. **`work/chNNNN/fold.md`:** every fact the chapter establishes that the bible does not hold, one a
   line, for the planner to fold in.
   - Start from the facts file's `new` lines, checked against the chapter as it now stands, since the
     line editor may have changed it. Then add what else the chapter states as true: a name, a
     distance, a price, a rule, a relationship, a date.
   - A bible line the chapter has overtaken is a `stale` line.
   - A place's fact names its place after the file: `bible/world.md § the sluice`.
   - What happened on a day (a cut, a market, a count of days left) is the timeline's, from step 5; the
     fold keeps only the standing fact it left (the post stands in the grass).
9. **Check:** `python3 tools/state_check.py novels/<slug>`. Fix what it reports in the files you
   wrote. Leave what it reports about the plan or the bible, and count it in your status line.

## What a block holds

A block is for someone who will read five of them and none of the chapters. So: what happened, where
everyone ended up, and **who knows what, and how**. No other file holds that last part, and the
continuity editor uses it to catch a character stating what they could not know. Write each `kno`
item with its source: *"Ysolde+ the tally was signed before the boy drowned (the date on it)"*, not
*"Ysolde learns about the tally"*. Include only what changed in this chapter.

## Your final message

One line ([wire](../shared/wire.md)):

```
CLERK DONE <chapter file> | fold <fold file> | bible <n> | ledger <n> | check <clean, or n defect, n warn>
```

`bible` is the number of `new` and `stale` lines in the fold file; `ledger` the number of ledger
statuses you set. If the fold file cannot be written, put its lines after the status line.
