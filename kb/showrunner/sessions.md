---
type: protocol
title: Sessions — running chapters in a session of their own
description: How the showrunner starts another desktop-app session that writes chapters, when the user asks for one or a test run needs agents freshly loaded.
roles: [showrunner]
---
# Sessions

`/write n` runs all its chapters in one session ([loop.md](loop.md)). Use this page only when the
work has to run in another one:

- the user asks for a separate session, or for one session a chapter;
- chapter 1 is asked for in the session that ran `/new` ([init.md](init.md), step 5);
- a test run follows changes to `.claude/agents/`, which a session loads when it starts.

A role is never a session. The room's roles are subagents, which load only their own knowledge base;
a session loads `CLAUDE.md`, the memory and the tools, which no role may carry.

## Starting it

One session takes the whole count. `mcp__ccd_session__start_session` with `initiation: user_asked`,
`context: fresh`, `use_worktree: false` (`novels/` is gitignored, so a worktree has no novel), a `name`
like `{slug}-chNN`, and this prompt:

```
Write {n} chapter(s) of {slug}, from the step `python3 tools/room.py where novels/{slug}` prints, by
following kb/showrunner/loop.md, its pause included. {Test run {k}: `.test-run` is armed; log to {log}
as loop.md's last section says. Read neither the test-run protocol nor the checklist: the session that
started you follows them. Before the first chapter, spawn each loop role once and ask, without opening
a file, what its context holds besides the question and which model it runs on; if one holds CLAUDE.md
or a memory index, stop and say so. Change no toolkit file and commit nothing: a fix you would make is
a finding in the log.} When the last chapter is folded, end on one line:
CHAPTERS DONE {first}-{last} | rounds {r, r, …} | click-next {c, c, …} | next: {what room.py where prints}
```

Leave out the braced part outside a test run.

The app refuses to start a session on a turn the user did not begin. Then propose it
(`initiation: own_initiative`) and tell the user the card waits for their click.

## While it runs

That session paces itself and schedules its own resume, so there is nothing to poll. The app
continues you when it ends a turn. A note without a closing line, a stop or a question needs no
answer. When the closing line comes, check it with `room.py where` and report to the user. If the
session stopped mid-chapter, send it *"continue"* rather than start another: it holds the warm agents.
