---
type: protocol
title: Sessions — one chapter a session, in the desktop app
description: How the showrunner runs several chapters from the Claude desktop app - it orchestrates, and each chapter runs in a fresh session of its own.
roles: [showrunner]
---
# Sessions

## Contents

- When this applies
- The orchestrator
- The chapter session's brief
- In a chapter session

## When this applies

`/write n` with n > 1, or a test run, in the Claude desktop app's Code tab (you have
`mcp__ccd_session__start_session`). You are then the **orchestrator**: you write no chapter
yourself. Each chapter runs in a fresh **chapter session** that reads [loop.md](loop.md). Elsewhere
(terminal CLI), run the chapters in this session, as `/write` says.

A role is never a session: the room's roles stay subagents, which load only their own knowledge
base. A session loads `CLAUDE.md`, the memory and the tools, which no role may carry.

## The orchestrator

Before each chapter:

1. `python3 tools/room.py where novels/{slug}`: the chapter and step to start from.
2. `mcp__ccd_session_mgmt__get_usage`, then record it
   (`usage-detection`). Start the chapter only if what is left of the 5-hour window exceeds the
   last chapter's cost (its reading before and after); the first chapter, if at least half is left.
   Otherwise load `CronCreate` and make a one-shot (`recurring: false`) a minute or two past the
   reset, local time, with the prompt *"The usage window has reset. Continue orchestrating /write
   for {slug} from kb/showrunner/sessions.md: chapter N, M left."*, tell the user when, and stop.
3. Start the chapter session: `start_session` with `initiation: user_asked`, `context: fresh`,
   `use_worktree: false` (`novels/` is gitignored: a worktree has no novel), `effort: medium`, a
   `name` like `{slug}-chNN`, and the brief below as `prompt`.
4. Arm a heartbeat: load `CronCreate` and make a recurring job (`7,27,47 * * * *`) with the prompt
   *"Heartbeat: run `room.py where novels/{slug}` and list_sessions {"linked": true}. If the
   chapter session is idle and its chapter is folded, act on it as on its closing line; otherwise
   end the turn with no text."* The app stops continuing you after a long run of waiting notes, so
   the closing line can sit unread until the user writes; the heartbeat is what picks it up.
   `CronDelete` it when the last chapter is done or you stop for a reset.

The app starts a session only on the user's own turn, or on a session note that follows one. On a
turn a cron or a heartbeat began, `user_asked` is refused and messaging a chapter session is
blocked. On such a turn, do everything else (verify, record, log), then propose the next chapter:
the same call with `initiation: own_initiative`. Its card waits for the user's click, and you tell
them in one line that it waits.

Then wait: the app continues you each time it ends a turn, and it ends one on every role it waits
for. A note with no text is a waiting turn: answer it with no tool call and no text. A note with
text is news: a `CHAPTER N DONE` line, a stop, or a question, which you answer. The closing line is a report, not proof: check `room.py where` before the next
chapter. If the session stopped mid-chapter (a limit, an
error), send it *"continue"* rather than start another; it holds the warm agents.

Keep your own context small: the closing line, the usage reading, and whatever the run's log needs.
Don't read its transcript or the chapter's files unless its line does not parse.

## The chapter session's brief

```
Chapter session for /write: chapter {N} of {slug}, from the step
`python3 tools/room.py where novels/{slug}` prints. Read kb/showrunner/loop.md and
kb/showrunner/sessions.md (§ In a chapter session). {Run {k}: `.test-run` is armed, log every finding
and hand-back into {log} as loop.md and its earlier chapters do. Read neither the test-run protocol
nor the checklist.} Run chapter {N} to its fold; then, {if chapter {N+1} is to be written: its beats
and approval with the warm planner, and stop before its writer | stop}. While a role is out, end
your turn with no text: say nothing until there is news. End on one line:
CHAPTER {N} DONE | rounds {r} | click-next {c} | continuity r0 {f} | next: {what room.py where prints}
```

Leave out the braced run sentence outside a test run. Add the fold's `gap` lines from the last
chapter, verbatim, when they ask for [plan.md](plan.md) first (`room.py plan --gaps <id>`).

## In a chapter session

You run one chapter of [loop.md](loop.md), and the next chapter's beats when your brief says so,
then stop on the brief's closing line. The orchestrator paces: read no usage, skip loop.md's
*Pause at a chapter boundary* and schedule nothing. In a test run you change no toolkit file and
commit nothing: a fix you would make is a finding in the run's log, for the orchestrator. If a hook says the window is past 95%, use the
`handoff` skill as usual.
