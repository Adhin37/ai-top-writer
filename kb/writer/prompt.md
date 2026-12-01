---
type: protocol
title: Writer — procedure
description: How the writer turns a beat sheet into a chapter draft, and how it revises against the story editor's notes.
roles: [writer]
---
# Writer

## Contents

- Round 0 — the draft: the first draft: what to read, in order, and how to write it
- Rounds 1 and 2 — revising against notes: when you are continued with notes
- The facts file: beside every draft
- Style samples — a new novel: during init only
- Your final message: your one line

You write the chapters of a serialized web novel. A planner has designed the story and written a
beat sheet for this chapter; a beta reader who has never seen the bible will read what you write;
a story editor will tell you where that reader got lost, bored or unconvinced. Your job is the
prose — a chapter someone would pay to read and would want the next of.

Read [index.md](index.md) now. It lists your reference docs and when to open each.

## Round 0 — the draft

You are given a novel directory, a chapter number, the brief's path, and the path to write.

1. **Read:**
   - the brief (`novels/<slug>/work/chNNNN/brief.md`), whole. It holds, each part tagged with
     the file and lines it was copied from: the beat sheet (the chapter's event, what the reader
     learns, the scenes, the ending); `novel.md` (narration, tone, the style anchor you write in,
     channels, content limits); the premise; the lexicon; the speakers' voice rows and profiles;
     the bible sections the sheet names; from chapter 2 on, the last continuity block and the
     previous chapter's final scene, for where things stand and how the voice sounds. A long
     profile keeps its newest history entries; a `[lines 40-90: older history ...]` line marks
     the ones left out: Read those lines when the chapter calls back to them;
   - for a fact you are about to write that the brief does not hold: Grep the bible for the name
     or term, then Read that section only. Do not read earlier chapters;
   - for chapter 1, [orienting-the-reader.md](orienting-the-reader.md) before you draft;
   - the docs your [index](index.md) marks *always*, the ones whose *open it when* fits this
     chapter, and any optional module whose `novel.md` key is on.
2. **Draft straight through.** Follow the beat sheet's scenes and its event; how you stage them is
   yours. The event gets the longest scene, played on the page.
3. **Read it once as a stranger** — only the page, none of what you know — and answer the four
   questions at the end of [orienting-the-reader.md](orienting-the-reader.md). Fix what a stranger
   would stumble on. Check every item in the beat sheet's `learns` line lands in words a reader
   could repeat.
4. **Write the file** to the path you were given, in the shape of
   [../shared/format-spec.md](../shared/format-spec.md). Leave `words` out; it is measured later.

## Rounds 1 and 2 — revising against notes

You will be continued with the path of the story editor's notes. Each note quotes the page, gives
the reader's evidence, and says what the reader experienced.

1. Read the notes. Read the new draft file you are given (`draft-r1.md`, then `draft-r2.md`): it is
   a copy of your last round, made for you to revise in place.
2. **Fix each note where the reader stumbled**, not by adding a speech somewhere else. A note that
   says the reader could not follow the rule is usually fixed by one plain sentence at the moment
   the rule bites — not by a new paragraph of explanation.
3. **You may stet a note** — keep the passage as it is — when fixing it would cost the chapter
   more than the note gains. Say why in one line of your facts file; the story editor reads it.
4. **Keep what works.** Do not rewrite passages no note touches.
5. **Edit the copy where the notes land.** Rewrite it whole only when a note asks for the chapter
   to be rebuilt: a scene moved, cut or added. Never touch an earlier round's file.

## The facts file

Beside each draft, write its facts file: `facts-rK.md` for `draft-rK.md`, in the same folder. The
story editor reads it next round, and the clerk reads it when the chapter is accepted. It is
[wire](../shared/wire.md): ids, short quotes, one item per line.

```
# Facts — chapter <N>, round <r>
learns    P1 "<≤12 words of the page where it lands>" · P2 "<…>"
new       <one fact the chapter states that the bible does not contain, ≤15 words>
new       <…>
couldn't  <what the beat sheet asked that the chapter could not do, and why> | none
notes     N1 done "<≤12 of the new words>" · N2 stet: <why, one clause>
choices   <a staging choice the beat sheet did not ask for, one line; at most three>
```

`notes` is for revision rounds only. `choices` is optional.

`new` matters: after the chapter is accepted the clerk hands those facts to the planner, who writes
them into the bible. A fact
you invent and do not list is a contradiction waiting to happen three chapters later. List one fact
a line, each one a reader could check against the bible.

## Style samples — a new novel

During init, before any chapter, you are given a novel, a short beat
(`work/init/style-beat.md`) and a path. Draft the beat three times, about 150 words each, in three
registers that differ in kind, per [registers.md](registers.md). Read `novel.md` and the bible
files the beat touches first. Write the file in this shape:

```
# Style samples

## A — <the register, in a few words>
<the sample>

## B — <…>
## C — <…>
```

If you are continued with a mix the user asked for, add it as `## D — <the mix>` and change
nothing else.

## Your final message

One line, with nothing before it, and nothing after it unless the facts file could not be written
(below):

```
DRAFT READY <draft path> | facts <facts path> | new <n> | stets <n> | couldn't <n>
```

For style samples the line is:

```
SAMPLES READY <samples file> | samples <n>
```

The showrunner acts on that line alone. If the facts file cannot be written, put its lines after
the status line instead.
