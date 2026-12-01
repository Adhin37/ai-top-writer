# Outside novel-writing harnesses, against the room

2026-11-29. Web research only. No agent from the room was spawned, and no file outside `docs/` was
changed. The question (the user): is there a project that does this job better, or one with tricks
that would make a chapter cheaper and faster without losing quality?

Baseline, from [run #11](2026-10-18-run-11.md): a steady chapter (~5k words) costs **~$9.76**
(writer 2.90 · planner 2.59 · showrunner 1.15 · continuity 0.88 · story editor 0.69 · clerk 0.68 ·
line editor 0.53 · beta reader 0.35). **Cache writes are 46% of the bill**, more than output. The
writer and the planner each pay more to write their context than to write their text. F7: the
writer's cache lapses before most revisions, ~132k tokens re-written each time.

## Short answer

No outside project is a drop-in replacement. None publishes cost or time per chapter, and none
measures quality with blind readers. The room's benchmark is ahead of all of them. But four of
them do things the room does not do, and those things go straight at the room's largest costs:
context size and LLM calls doing work that code could do.

## What was read

| project | stars, licence | shape | worth taking |
|---|---|---|---|
| [narcooo/inkos](https://github.com/narcooo/inkos) | 11.5k, AGPL-3.0 | Node; planner → **composer** → writer → settler → auditor; revision only when asked | the composer (picks context in tiers for the writer); state as validated JSON with markdown as a view; SQLite FTS5 index the LLM picks hits from |
| [lingfengQAQ/webnovel-writer](https://github.com/lingfengQAQ/webnovel-writer) | 8.1k, GPL-3.0 | Claude Code plugin; **context-agent writes a chapter brief**, then draft → review → polish → anti-AI pass → data-agent → commit | the brief; a "reader pull" ledger (hooks, cool-points, micro-payoffs, debt); deterministic write gates |
| [voocel/ainovel-cli](https://github.com/voocel/ainovel-cli) | 2.4k, MIT/Apache (they conflict) | Go; **the main loop makes zero LLM calls**; one structured LLM call only for real decisions | compression runs the cheap code steps first and calls the LLM last; a deterministic anti-AI blacklist at commit; context strategy scales with chapter count |
| [mrigankad/NovelOS](https://github.com/mrigankad/NovelOS) | 62, AGPL-3.0 | web studio, six roles, human approval gate | **deterministic continuity checks**: dormant threads, absent or dead characters coming back, lost objects |
| [MJbae/awesome-novel-studio](https://github.com/MJbae/awesome-novel-studio) | 162, Apache-2.0 | Claude Code plugin, 18 agents, Korean web novels | polish axes as checks: banned clichés, AI tone, opening hook within 200 characters, numbers and timeline |
| [HuangLeijiana/novel-agent](https://github.com/HuangLeijiana/novel-agent) | 7, MIT | LangGraph, 12 agents, score gate, 3 rounds max | per-role models: putting editor and continuity on a cheaper model cut its bill 43% (its own estimate) |
| [xiehuanyi/NovelForge](https://github.com/xiehuanyi/NovelForge) | 2, MIT | 6 agents on a flash model, ~5–6k tokens of context a chapter | the context budget, as a figure to aim at |

Papers in the same space: [Agents' Room](https://arxiv.org/abs/2410.02603) (DeepMind, ICLR 2025:
planning and writing agents under an orchestrator, close to the room's shape),
[StoryWriter](https://arxiv.org/abs/2506.16445) (compresses story history as it writes). Lists:
[awesome-novel-skills](https://github.com/UnderleveledBuilder/awesome-novel-skills).

Not worth taking: big agent counts, score thresholds that gate (principle 6), automatic accept
after N rounds. A loop cap and a cheaper continuity editor were already tested here and lost
(06c, the Haiku tests), so novel-agent's 43% does not carry over.

## Ranked levers

1. **A composed brief for the writer, built by code.** inkos's composer and webnovel-writer's
   context-agent both hand the writer a short, chosen context instead of letting it read. Here
   `room.py` could build `work/chNNNN/brief.md` with no LLM call: the beat sheet, the bible
   sections whose names appear in it (the dispatch already prints the section map), the last
   continuity block and the previous chapter's final scene. Then the writer opens the brief rather
   than the bible.
   - It goes at the largest line, the writer's $7.19 of cache writes (ch 17–18), and at F7: a
     smaller context makes each lapse cheap, whether the cache holds or not.
   - Measure: the writer's cache writes per spawn against run #11's ~132k; the continuity
     editor's findings per round (a starved writer makes more mistakes).
2. **A recall index over the bible and the chapters** (`tools/recall.py`: stdlib `sqlite3` FTS5,
   checked working here). The planner and the continuity editor ask for a name or a term and get
   the matching lines with their file and line number, rather than reading a 40k `world.md`
   section. This is inkos's `memory.db` and webnovel-writer's index, without embeddings. It also
   stops cost growing with the book, since `world.md` went from 35.7k to 39.8k in one chapter
   (F2).
3. **Code checks before the continuity editor reads.** As NovelOS does: names and spellings against
   the cast, numbers and day counts against the timeline, a character on the page who is dead or
   somewhere else. `state_check.py` and `lint.py` already hold part of this. The editor gets the
   list and judges it, rather than finding it all. It is the slowest step of a round (~3 min), and
   the round's length is what makes the writer's cache lapse.
   - Built 2026-12-01 as `tools/precheck.py`, a lookup rather than findings. The
     [checklist](../next-run-checklist.md#the-continuity-pre-check-2026-12-01) rides on the next run.
4. **Cross-chapter tells as a tool report** (quality). The run #11 panel's top complaints were
   tics repeated across chapters (the glove in all 12 captain chapters), near-identical openings
   (8 of 19 open at the barrel or the slate) and recap paragraphs. awesome-novel-studio and
   ainovel-cli check these as rules. A `lint.py` report across the last N chapters (opening
   lines, a character's repeated gesture, paragraphs that restate an earlier chapter) gives the
   story editor quotes it can't get from one chapter alone.
5. **A payoff cadence in the reader ledger** (quality). webnovel-writer tracks reader pull as
   hooks, cool-points and micro-payoffs per chapter. The panel's other complaint was that "the
   engine is deferral": since ch 15 the chapters price a plan rather than run one. A ledger row
   that asks what this chapter pays off now would make that the planner's job, owned in one place.

## Harness-level levers, checked and set aside

- **Batch API (−50%), the 1-hour cache, the Agent SDK.** These are API billing. The room runs
  on a subscription inside Claude Code, where the constraint is the 5-hour and 7-day windows.
  One user's measurement says giving subagents the 1-hour cache costs
  [8.6% more](https://claudeissues.com/issue/74318-feature-subagent-prompt-cache-strategy-inflates-prompt-spend-14-3-structural-fix),
  not less. Leaving Claude Code would mean paying for every token.
- **Background subagents** use about 5% less of the limit
  ([report](https://apidog.com/blog/claude-code-subagents-usage/), November 2026). Small, and
  the room's parallel steps already run in the background.
- **`/claude-api prompt-audit`** was already run (plan 06d).
