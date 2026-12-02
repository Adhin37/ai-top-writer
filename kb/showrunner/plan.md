---
type: protocol
title: Extending the plan — showrunner procedure
description: The main session's procedure for /plan — the planner extends the chapter rows, the arcs and the ledger, and squares what the ledger owes with what the plan delivers.
roles: [showrunner]
---
# Extending the plan

Run it when `tools/status.py` says fewer than five rows lie ahead of the last chapter, when the
user gives a direction, or when the ledger is in debt.

1. `python3 tools/room.py plan novels/{slug}` — the ledger's debt, and the planner's plan task
   with every debt line whole. It continues `planner-ch(N+1)` when that planner folded the last
   chapter (`--cold` spawns one). Add `--gaps <its agent id>` when the fold's hand-back had `gap`
   lines (they go in verbatim), and `--direction "<their words, verbatim>"` when the user gave one.
   Send what it prints.
2. It ends on `PLANNER DONE plan | …`. If `gap canon` lines follow it, run the lookup first
   ([loop.md](loop.md), *Canon lookups*). Run `python3 tools/status.py novels/{slug} --debt` and `tools/state_check.py`; send
   any line still standing back to the planner, verbatim.
3. Report to the user: the new rows' titles and events, any `changed` line (a planned row the
   direction overturned), and any debt the planner moved, with its reason.
