# Architecture

A writers' room for serialized web fiction. A planner designs the story, a writer drafts each
chapter, a reader who knows nothing but the page reads it, and editors turn the reader's experience
into notes the writer revises against. The main Claude Code session is the **showrunner**: it runs
the loop and writes no prose.

What carries over from skilled-writer: [lessons.md](lessons.md).

## Principles

1. **Writers get intent and examples; critics get rules.** The writer holds a beat sheet, voice
   sheets, a short format spec (facts, not prohibitions) and a few worked examples. Every rule a
   chapter can break lives with exactly one critic, who checks it.
2. **A reader reads every chapter.** The beta reader has no bible, no plan and no author intent. It
   reads a prose-only export in a neutral folder and remembers earlier chapters through its own
   notes. Everyone else knows the world too well to notice what the page never says.
3. **What the reader knows is state.** The bible is the truth. `premise.md` is the part of the truth
   a reader must hold in chapter 1. The **reader ledger** schedules the facts, faces and promises the
   page owes, by chapter. The reader's **notes** record what actually landed. The gap between the
   ledger and the notes is the exposition debt, and the planner schedules it.
4. **The loop is bounded, and its notes are specific.** At most two revision rounds. At most five
   notes a round, each with a quote, the evidence behind it, and the effect on the reader. A note
   that would apply unchanged to another chapter is cut.
5. **Comprehension is measured, not asked.** The beta reader retells the chapter; the story editor
   grades the retell against what the ledger says this chapter owed. "Were you confused?" gets a
   polite no from a model; a retell that leaves out the central rule does not.
6. **Findings become examples, ledger entries, or replacement rules.** Never an appended rule. A
   role's knowledge base should get *better* after a run, not longer. Lessons and history go to
   `docs/`, which no subagent reads.
7. **Nothing gates on a number.** Word count, dialogue share and speech targets were each tried as
   ship gates and each was gamed within a few chapters. Tools report; judgement decides.
8. **Quality first.** Opus where the judgement or the prose is the product, Sonnet elsewhere, both at
   `medium` effort, the vendor's starting point for the 5.6 models. Raise a role only on evidence that
   it misses things.

## Roles

| role | agent | model, effort | reads | writes | job |
|---|---|---|---|---|---|
| **showrunner** | main session | (session) | everything | `bench/`, `reading/` via tools; nothing in `novels/` beyond setup copies | runs the loop, approves beat sheets, relays hand-offs verbatim |
| **planner** | `planner` | opus, medium | novel, `reading/*/notes.md` | `novel.md`, `bible/`, `plan/`, `state/` seeds, `work/` | the new-novel interview; world, cast, arcs; `premise.md`; reader ledger; each chapter's beat sheet; folds new facts into the bible |
| **writer** | `writer` | opus, medium | novel (not `reading/`, not `bench/`) | `work/`, `chapters/` | prose from the beat sheet; revises warm against the editor's notes; may *stet* a note with a reason |
| **beta reader** | `beta-reader` | sonnet, medium | its reading folder only | its reading folder | retell, world-as-understood, who's who, terms guessed, confusion and skim quotes, best moment, predictions, click-next; keeps its notes |
| **story editor** | `story-editor` | opus, medium | novel, reading reports | `work/` | grades the retell against the ledger; merges reader (and continuity) reports against the beat sheet's intent; from ch 3 weighs `tools/history.py`'s two-hander and tempo runs; answers each continuity finding (a note, a small `fix`, or a dismissal); ACCEPT or ≤5 notes |
| **line editor** | `line-editor` | sonnet, medium | novel (not `reading/`) | `work/`, `chapters/` | one polish pass after ACCEPT: the story editor's `fix` lines, AI-default tells, tics, format, numerals, lexicon, voice cadence; from ch 3 `tools/history.py`'s motif and signature counts across the book |
| **continuity editor** | `continuity-editor` | sonnet, medium | novel (not `reading/`) | `work/` | every round, beside the reader: contradictions with the bible and state, time and travel, spelling and number drift, who could know what; starts from `tools/precheck.py`'s lookup and the lint report |
| **clerk** | `clerk` | sonnet, medium | novel, reading folder | `state/`, ledger status, the reader's shelf, `work/` | the state write after the line pass; copies the accepted round's reader notes into memory; lists new facts for the planner's fold |
| **canon researcher** | `canon-researcher` | sonnet, medium | novel (not `reading/`), the web: fan wikis through their API (`tools/canon_fetch.py`), other pages with WebFetch | `bible/canon.md`, `work/canon/` | fan fiction only: after init's round 1, the sourced canon dossier (scope, cast with ages and status at the story's start, timeline, world, terms, conflicts, what fans expect, what it could not source); later, the planner's `gap canon` lookups. Records what the source says; designs nothing. A site that refuses it is reported `blocked`, never worked around |
| **judge** | `judge`, `judge--sonnet` | `claude-opus-5-6` and `claude-sonnet-5-6`, pinned; high | `bench/*/blind/` only | nothing | not in the loop: the blind benchmark reader, with a different questionnaire from the beta reader's so the loop cannot tune itself to its judge; the panel is one of each, because copies of one model share one taste. Both models also work in the loop, so the score is weak evidence alone ([test-run-protocol.md](test-run-protocol.md) §7) |

## The loop, per chapter

```
planner ──> beats.md ──(showrunner approves)──> writer ──> draft-r0
                                                            │
                         ┌──────────────────────────────────┤ export prose-only
                         v                                  v
                    beta reader                    continuity editor
                         └──────────────┬───────────────────┘
                                        v
                                  story editor ── ACCEPT ──> line editor ──> chapters/NNNN-*.md
                                        │                                         │
                                     REVISE (≤5 notes)                           v
                                        v                                  clerk: state, ledger,
                                   writer (warm) ──> draft-r1 ──> fresh       reader notes; new facts
                                                                 beta reader     ──> planner fold
                                        (at most 2 revision rounds)
```

The showrunner's step-by-step version is [kb/showrunner/loop.md](../kb/showrunner/loop.md).

**Roles hand each other files, and end on one status line.** What one role writes for another
follows the wire format ([kb/shared/wire.md](../kb/shared/wire.md)):
- ids and paths instead of restating;
- quotes clipped to what locates a passage;
- one item per line.

The notes file carries the story editor's lines for the planner. The writer's facts file carries
its stets to the next story editor and its new facts to the planner's fold. The showrunner acts on
the status lines (`tools/wire.py` parses them) and never carries content between roles.
`tools/room.py` runs each loop step's tools and prints the next dispatches filled in, so a step
costs the showrunner one turn, and every turn re-reads its whole context (plan 06b).

Not wire: the prose, the beta reader's report and memory (the measurement), the judge's answers,
and anything for the user.

**Why a fresh beta reader each round:** a reader who has read round 0 knows what round 1 is trying
to say. The *notes* that become the reader's memory come only from the reader of the accepted
round.

**The reader's memory is serial.** The accepted chapters and the reader's `notes.md` live on one
shelf per novel, `reading/<id>/shelf/`. Each round's reader works in a fresh view of it
(`reading/<id>/chNN-rK/`: the notes, the last two chapters, the draft in `pending/`), and the clerk
copies only the accepted round's notes back. Every 10 chapters a fresh reader re-reads everything,
and its notes replace the running ones, which catches drift. `tools/reading.py` does all of it.

**What a revision is for.** A round costs a writer, a reader and two editors, and can lose what
worked. So REVISE is for what a reader would feel: an owed item missing, the event reported instead
of played, a reader lost where it matters, a finding that needs a scene changed. A finding that a few
words put right is a `fix` line in the notes' *Continuity* section, and the line editor makes it on
ACCEPT (the writer does, on REVISE). `room.py clerk` names to the clerk each finding the chapter
kept.

**Why the line editor runs once, after ACCEPT:** polishing a draft that is about to be rewritten is
wasted work, and a committee that polishes every round sands the voice off.

**A change the user asks for** goes to the roles, never to the showrunner's own hand. A small one takes the
light path (`room.py change`: writer, reader, continuity editor, line editor, clerk); one that alters the
event, a person or a rule takes the full path, planner and story editor included. The file `ask-rK.md`
marks a light round. Chapter 1's plan is shown to the user before its draft, because a premise they would
refuse is cheapest to change there.

**Sessions.** Chapter 1 starts in a new session, not the one that ran `/new`: in run #13 it cost the
showrunner $3.46 on top of the interview's context, against $1.17 for chapter 2 after a compaction.
`/write n` runs its chapters one after another in the session the user talks to; the
files hold the state, so a compaction loses nothing `room.py where` cannot say. A separate session is
for when the user asks for one, or when an agent file changed
([kb/showrunner/sessions.md](../kb/showrunner/sessions.md)). Run #12 tried one session a chapter under
an orchestrator: the chapter sessions' showrunners were cheaper, but the orchestrator added $1.5–3.5 a
chapter and waited on wake-up turns. The roles stay subagents, never sessions: a session loads
`CLAUDE.md`, the memory and the tools, which no role may carry (see *Isolation*).

## A new novel

`/new` turns a seed into a novel the loop can write from. `tools/scaffold.py` copies
`novels/_template/`; the planner then interviews the user in seven rounds:
1. seed and platform;
2. genre, tone, viewpoint and the protagonist;
3. world and society;
4. cast, and when the antagonist's face reaches the page;
5. style;
6. premise and ledger;
7. title, blurb and the arc plan.

Each round's questions go to a file, `work/init/round-N.md`, each with the answer the planner
recommends and why, and the planner stops. The showrunner shows them to the user and relays the
answers verbatim; the planner writes what the round decided into the template's files and asks
the next round. The interview's record is those files, so a fresh planner can resume it.

Two rounds are shaped by run #6's failures:
- **Style (5):** the user picks a voice from the page, not from authors' names. The writer drafts
  one beat in three registers that differ in kind, and the chosen sample goes into `novel.md` as
  the style anchor. Naming authors led run #6's architect to literary withholding for a Royal Road
  book.
- **Premise (6):** the user says the premise back in their own words. A load-bearing fact missing
  from the say-back means the premise did not land, and it is rewritten.

`tools/scaffold.py check` then reports any placeholder left, and any premise fact or antagonist face
the ledger does not schedule in time. In a rebuild test run the showrunner answers from an answer
sheet written before init starts, and logs each answer's source. `/write`, `/plan` and `/status`
are thin procedures over [kb/showrunner/](../kb/showrunner/index.md) and `tools/status.py`.

## Knowledge bases

Each role has an OKF bundle in `kb/<role>/`: a `prompt.md` with its procedure and an `index.md` that
says when each typed document helps (the role reads both first), and the documents, opened when they
apply. One level of disclosure: index, then doc. Shared documents (the format spec, retell grading, the
wire format, the state format, the canon dossier's format) sit in `kb/shared/` and are linked from each
index that uses them.

Plan 03 distilled skilled-writer's 44 skills and 119 cards (~160k words) into 51 docs (~26k
words; ~33k with the prompts and indexes):
- craft docs follow one template: the idea in three sentences, worked examples with invented nouns
  (the version that works beside a flat one), and when to break it;
- critics' docs are catalogues of patterns, each with the note or finding it becomes;
- optional modules are `toggle-*.md` docs, opened only when `novel.md` switches them on, and each
  index says which key;
- the bias rules are the one absolute area, split between the planner (structure) and the line
  editor (the line).

`tools/kb_check.py` checks the bundles' shape, sweeps them for a novel's proper nouns
(`--novel`), and prints words and negations per doc, as information.

**Loading.** The agent files in `.claude/agents/` are thin: frontmatter plus "read your prompt and
index". A prompt can be improved mid-session without restarting it (agents register at session start).
Plan 03 checked the transcripts of plans 01–02: every one of 111 spawns read its `prompt.md` first,
and the working roles read their `index.md` in 37 of 41. So the prompt stays out of the agent body
and is not preloaded.

What goes in a doc and how it is written: [knowledge-bases.md](knowledge-bases.md).

## Isolation

`tools/guard.py` is a `PreToolUse` hook on `Read|Grep|Glob|Write|Edit|MultiEdit|NotebookEdit|Bash`, registered once in
`.claude/settings.json`. It identifies the caller from the payload: no `agent_id` means the main
session; otherwise `agent_type` names the role. The source of truth for the table below is `ROLES`
in `tools/guard.py`.

| role | reads | writes |
|---|---|---|
| beta reader | `reading/**`, `kb/beta-reader/**` — **nothing else** | `reading/**` |
| judge | `bench/*/blind/**`, `kb/judge/**`, `kb/shared/grading.md` — **nothing else** | (no write tool) |
| writer | everything except `reading/`, `bench/`, `docs/`, the critics' and judge's `kb/` folders, and `kb/shared/grading.md` | `novels/*/work/**`, `novels/*/chapters/**` |
| line editor | everything except `reading/`, `bench/`, `docs/`, `kb/beta-reader/`, `kb/judge/` | `novels/*/work/**`, `novels/*/chapters/**` |
| planner | everything except `bench/`, `docs/`, `kb/beta-reader/`, `kb/judge/`, `kb/shared/grading.md` | `novels/*/{novel.md,bible,plan,state,work}/**` |
| story editor | everything except `bench/`, `docs/`, `kb/judge/` | `novels/*/work/**` |
| continuity editor | everything except `reading/`, `bench/`, `docs/`, `kb/beta-reader/`, `kb/judge/` | `novels/*/work/**` |
| clerk | everything except `bench/`, `docs/`, `kb/judge/` | `novels/*/{state,plan,work}/**`, `reading/**` |
| canon researcher | everything except `reading/`, `bench/`, `docs/`, the critics' and judge's `kb/` folders | `novels/*/bible/canon.md`, `novels/*/work/canon/**`; its shell runs `tools/canon_fetch.py` and `tools/scaffold.py` only |
| main session | everything | everything except the book: `novels/*/{novel.md,chapters,bible,plan,state}/**` and `reading/*/shelf/**`. The user lifts that for an hour with `touch .hand-edit`. While a `.test-run` file exists, nothing under `novels/**`, and `.hand-edit` does not count. Its shell commands are read for the usual ways of writing a file; the project's tools pass |
| any other agent | not judged (fails open) | not judged |

Searches (`Grep`, `Glob`) by the beta reader and the judge must name a path inside their area; an
unscoped search is refused, because it would search the whole repository. A working role's search
must not reach a folder it is denied: `Grep` over the root or over `kb/` is refused (ripgrep skips
the gitignored `reading/` and `bench/`, but not `kb/judge/` or `docs/`). Paths are resolved
(symlinks, `..`, a leading `//`) before they are judged.

**Why the working roles are kept out of each other's `kb/`:** the writer writing toward the beta
reader's questionnaire, or the planner designing toward the judge's, is the loop learning its
instrument instead of the craft.

**Bash.** The beta reader and the judge are given no `Bash` tool, which is the real wall for
them. The continuity editor and the clerk have `Bash` to run the tools (`lint.py`,
`state_check.py`, `reading.py`, `wire.py`), and the guard lets them run nothing else:
`python3 tools/<name>.py …`, optionally piped into `head` or `tail`. The canon researcher's shell
runs `tools/canon_fetch.py` and `tools/scaffold.py`, and nothing else. `cat reading/…` or
`python3 -c` would walk around every rule above. A tool's own reads are not routed; the tools are
the repository's, and none prints a rubric.

**Why not agent teams:** they are experimental, teammates load `CLAUDE.md` and every skill (fatal for
a cold reader), and they do not spawn in non-interactive runs. Named subagents plus `SendMessage`
give warm continuation without any of that.

## Tools, skills and hooks

The showrunner runs one `tools/room.py` call per loop step; the roles run the tools their prompts
name. `python3 tools/<name>.py --help` prints each one's usage.

| path | what |
|---|---|
| `tools/room.py` | the loop's deterministic steps, one call each, printing the next dispatches (with the last continuity block's line range, and a section map of each long bible file) |
| `tools/brief.py` | the writer's brief, built by `room.py approve`: the beat sheet and the part of the novel it names (speakers' rows and profiles, a profile's older history and the walk-ons the sheet does not name left out by line range or name, named and matched bible sections, the last continuity block, the previous chapter's final scene), each part tagged with its source |
| `tools/scaffold.py` | a new novel from `novels/_template/`, a random draw of real names for it (`tools/data/names/`), and the check that init filled it, invented surnames against the saved canon pages included |
| `tools/status.py` | where a novel stands; the ledger's debt against the plan |
| `tools/export_prose.py` | prose-only exports |
| `tools/reading.py` | the reader's shelf and each round's view of it |
| `tools/lint.py` | the per-chapter prose report |
| `tools/precheck.py` | the continuity editor's lookup, run by `room.py round` beside the lint: each person the draft names with their cast file and newest `at`/`has`/`cost` from every block, objects with their holder, words that point back in time under the chapter's day, figures with the bible lines that count them; warns on someone dead, someone absent for chapters, a name one letter off |
| `tools/canon_fetch.py` | fan wikis through their MediaWiki API, for the canon researcher |
| `tools/history.py` | the book across chapters: motifs, signature phrases, two-handers, tempo runs; the editors' report from ch 3 |
| `tools/state_check.py` | state against chapters and plan |
| `tools/kb_check.py` | the knowledge bases' shape (frontmatter, indexes, a Contents list in each doc over 100 lines, no dated text), and a leak sweep for a novel's proper nouns |
| `tools/clean.py` | what each novel left in `reading/` and `bench/`; removes a novel with all of it |
| `tools/lib/` | the markdown (`mdio`: frontmatter, tables, sections, headings with line ranges), novel and prose readers |
| `tools/guard.py` | the path hook; logs every allowed Read to `docs/sessions/<session>.reads.tsv` |
| `tools/handback.py` | files a hand-back from a transcript, or appends it to a log |
| `tools/wire.py` | parses status lines, notes, facts, continuity and fold files |
| `tools/trace.py` | a session's cost per role and per chapter, from its transcripts: time, effort, cache expiries, injected context, docs opened, and a cross-check against Claude Code's own count |
| `tools/study.py` | a genre study's steps: intake of saved chapters, the next dispatch ([genre-study.md](genre-study.md)) |
| `tools/bench.py` | experiments on frozen rounds: a round frozen for one role, an effort or model arm, blind pairs, agreement between two notes or continuity files, the judge panel |
| `.claude/skills/handoff/` | handing a session over across a usage-limit reset, and resuming; `scripts/`: `checkpoint.py` (the handoff file, from the transcripts), `session_hooks.py` (the hooks), `statusline.py` (the status line, and the usage reading it saves) |
| `.claude/skills/usage-detection/` | the live usage of the 5-hour and 7-day windows, as `/usage` shows them (`scripts/live.py`); the hooks read it where no status line runs |
| `docs/sessions/` | each session's handoff, rebuilt by hooks every turn and at a usage limit (gitignored) |

## Files outside the novel

| path | what | git |
|---|---|---|
| `reading/<id>/` | one novel's reading: `shelf/`, each round's `chNN-rK/`, `fresh-chNN/` — prose-only exports, the beta reader's reports and notes. `<id>` is neutral: `r` + first 6 hex of sha1(slug), from `tools/export_prose.py --print-id`; `tools/clean.py` maps it back. Outside `novels/` on purpose: the reader's path must not name the novel, and a writer grepping its novel must not hit the reader's reports | ignored |
| `bench/<experiment>/` | experiment arms: `originals/`, `blind/` (what the judge sees), `key.md` (never judged; names the novel as `novels/<slug>/`, which `tools/clean.py` reads) | ignored |
| `docs/experiments/` | write-ups of experiments and benchmark runs | gitignored: they quote the user |
