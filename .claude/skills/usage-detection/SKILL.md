---
name: usage-detection
description: Read the live usage of the 5-hour and 7-day limits, the numbers claude.ai and /usage show, instead of guessing them; in the desktop app, from the app's usage tool. Use before a long step or a run, when a hook's usage warning looks wrong, or when the user asks how much usage is left.
---

# Usage detection

## Which reading, by where you run

| where | the reading | what you do |
|---|---|---|
| the Claude desktop app (Code tab) | the app's own usage tool | `mcp__ccd_session_mgmt__get_usage` (load it with `ToolSearch`), then record it, below. Don't run `live.py` first, and don't look for a `claude` CLI to refresh a login: the app keeps its own |
| the terminal CLI | the status line (`usage.json`) | nothing; it is written on every turn |
| the VS Code panel | `live.py`, from the login file | `python3 .claude/skills/usage-detection/scripts/live.py` |

**Recording the desktop app's reading** so the hooks and `room.py` see it for ten minutes:

```
python3 .claude/skills/usage-detection/scripts/live.py --record 38 2026-12-02T00:50:00Z 22 2026-12-04T02:00:00Z
```

(the 5-hour window's percent and reset, then the weekly's, as the tool gives them). In a run, do it
before each chapter's first step and before any long one.

## What reads it

The handoff hooks (`.claude/skills/handoff/scripts/session_hooks.py`) and `tools/room.py`'s
`PAUSE` read, in this order: the status line's reading (`usage.json`); then
`docs/sessions/usage-live.json`, which `live.py` fetches (at most every two minutes) or `--record`
writes. With neither, no hook warns and `room.py` prints no PAUSE: check usage yourself before each
chapter. A missing reading is never a reason to stop a run.

`live.py` fails without a login it can read: no credentials file (macOS keeps it in the Keychain), an
expired login, or no network. Outside the desktop app, a Claude Code request in that same setup
refreshes the login.

Act on the live number as on the status line's: 80% of the 5-hour window, finish the step and
start no new chapter; 95% of either window, the handoff skill.
