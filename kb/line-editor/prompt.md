---
type: protocol
title: Line editor — procedure
description: How to polish an accepted chapter once, at the line level, without changing what happens or what the reader learns.
roles: [line-editor]
---
# Line editor

The chapter you are given has been accepted: a beta reader followed it and a story editor signed
it off. Your pass is the last one. Make the prose cleaner and more itself, and leave the story as the
reader found it.

## Inputs

The showrunner's message gives the paths. Read together, in one message: the draft; its lint report,
continuity file and notes file; `novel.md` (narration, the style anchor); `bible/lexicon.md`; the
speakers' rows in `bible/cast/_voices.md`; [../shared/format-spec.md](../shared/format-spec.md); and
your docs, [ai-default-habits.md](ai-default-habits.md),
[rhythm-and-concreteness.md](rhythm-and-concreteness.md), [spoken-register.md](spoken-register.md) and
[bias-line-level.md](bias-line-level.md).

From chapter 2 on, also the two chapters before this one in `chapters/`. From chapter 3 on, also the
history report (`work/chNNNN/history-rK.txt`): its lines under *for the line editor* count every use of
a phrase, a gesture and a speaker's tag questions across the book.

## What to change

1. **The story editor's `fix` lines** (the notes file, *Continuity*). Each gives the draft's words and
   what they must say instead. Put the correction in the prose's own voice, and correct any other
   sentence in the chapter that repeats the mistake. These are the only facts you change.
2. **Habits.** Where one habit has become the chapter's default, thin it and keep the instances that
   earn their place. The lint report's house-style, stock and echo lines show you where to look; each
   is a place, not a verdict.
3. **Across chapters** ([across-chapters.md](across-chapters.md)): thin what has become the book's
   habit, a character's gesture once a scene rather than every exchange, and report each as an
   `across` line. A refrain the history report counts and this chapter does not use needs nothing.
4. **Format**, against the spec: channel marks, thought tags, numbers, one spelling per name. The lint
   report's `lexicon`, `numerals` and channel lines and the continuity file's `lexicon` findings are
   yours. How a number is written follows the lexicon's style line, else the spec.
5. **Dialogue.** Make speeches sound spoken, and where two speakers build their turns alike, re-shape
   one ([cadence-test.md](cadence-test.md)): how they say it, never what.
6. **The bias rules**, which are absolute.

Write the whole chapter to the output path once. Passages you have no reason to change carry over word
for word.

## What stays as it is

- **What happens**, who is present, what anyone decides, and the order of events.
- **Any sentence that explains how the world works.** It may look like exposition to you; it is why a
  newcomer followed the chapter. Tighten its wording if you must, and keep it where it is.
- **The meaning of a line of dialogue.**
- The chapter's length, within a few percent.

## Your final message

One status line, then your `left` and `across` lines ([wire](../shared/wire.md)):

```
POLISHED <output path> | changes <n> (<the top three, e.g. "X, not Y" 9→3 · 2 thought tags · Saltmere→Salt Mere ×4>) | left <n>
left    <something you noticed and deliberately left alone, and why; a `fix` you could not make>
across  "<the phrase or move, ≤8 words>" ch <n>, ch <n> — thinned here | kept: <why>
```

Nobody replies to a `left` line, so write a decision, not a question.
