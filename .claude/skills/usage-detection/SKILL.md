---
name: usage-detection
description: Read the live usage of the 5-hour and 7-day limits, the numbers claude.ai and /usage show, instead of guessing them. Use before a long step or a run, when a hook's usage warning looks wrong, or when the user asks how much usage is left.
---

# Usage detection

`python3 .claude/skills/usage-detection/scripts/live.py` prints both windows and when each resets,
fetched now from the account's usage endpoint, the one `/usage` reads. It saves the reading to
`docs/sessions/usage-live.json`.

The handoff hooks (`.claude/skills/handoff/scripts/session_hooks.py`) and `tools/room.py`'s
`PAUSE` read it on their own, in this order:

1. the status line's reading (`usage.json`), where the terminal CLI runs one;
2. this live reading, refetched at most every two minutes; or one the session recorded (below).

**In the Claude desktop app** there is no status line, and `live.py` usually has no login to read
(the app keeps its own; `~/.claude/.credentials.json` goes stale with no `claude` CLI to refresh
it). Read the plan limits with the app's tool `mcp__ccd_session_mgmt__get_usage` (load it with
`ToolSearch`) and record them, so the hooks and `room.py` see them for ten minutes:

```
python3 .claude/skills/usage-detection/scripts/live.py --record 38 2026-12-02T00:50:00Z 22 2026-12-04T02:00:00Z
```

(the 5-hour window's percent and reset, then the weekly's). In a run, do it before each chapter's
first step and before any long one. A failing `live.py` is not a reason to stop: record instead.

With no reading at all, no hook warns and `room.py` prints no PAUSE: then check usage yourself
before each chapter. Run `live.py` to see why it failed: no credentials file (macOS keeps the login
in the Keychain), an expired login (a terminal `claude` request refreshes it), or no network.

Act on the live number as on the status line's: 80% of the 5-hour window, finish the step and
start no new chapter; 95% of either window, the handoff skill.
