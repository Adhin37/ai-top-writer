---
name: xephyr-use
description: Computer-use style mouse, keyboard and screenshot control of the isolated Xephyr screen (:99) where the debug Chrome runs, for native UI that DevTools/MCP cannot reach (Chrome context menu, toolbar, browser dialogs). Use together with chrome-debug, for example to test the Ask Gemini right-click menu.
---

# Xephyr computer use (display :99 only)

Same tool set as [computer-use-mcp](https://github.com/felipethecosta/computer-use-mcp), but implemented as a local script, `xu.sh`, that is **locked to the Xephyr display `:99`**. The user has 3 monitors. Xephyr is one window on the built-in display, so coordinates are local to that window and can never reach the real desktop (`:0`).

Prerequisite: Xephyr and the debug Chrome are running (see the **chrome-debug** skill). `xu.sh` refuses to run if `:99` does not exist.

## Tools

Run from the project root. Pass `XU_SHOT_DIR` set to the scratchpad directory for screenshots.

```
X=.claude/skills/xephyr-use/xu.sh
$X screenshot [out.png] [scale_width]   # then Read the PNG
$X click X Y [left|right|middle]
$X double_click X Y
$X mouse_move X Y
$X drag X1 Y1 X2 Y2
$X scroll X Y up|down [N]
$X type_text "text"
$X key_press KEYS                        # e.g. ctrl+a, Return, Escape, shift+F10
$X get_screen_size                       # "2560 1600"
$X get_cursor_position
$X find_window "Example Domain"          # first visible window id
```

- Coordinates are screen pixels of `:99`. A full-size screenshot (no `scale_width`) maps 1:1 to click coordinates. With `scale_width` (for example 1280 for a 2560 screen), multiply the coordinates you read by `2560 / scale_width` before clicking.
- Always take a fresh screenshot before clicking. Menus and pages move.
- Prefer MCP (`chrome-devtools`) for anything inside a web page (fill, click, read text). Use `xu.sh` only for native UI: context menus, toolbar icons, browser dialogs.

## Recipe: Ask Gemini context menu

1. MCP `evaluate_script` on the test page: select text (Range plus `getSelection().addRange`).
2. `$X screenshot "$XU_SHOT_DIR/page.png" 1280` and locate the selection.
3. `$X click <x> <y> right` on the selection (full-scale coordinates).
4. `$X screenshot ...` and locate **Ask Gemini: "..."**.
5. `$X click <x> <y>`.
6. MCP `list_pages`, then read the injected message on the new Gemini tab.
7. If a temporary Prompt Engineering rule was set (for `{{title}}` / `{{url}}`), remove it afterwards.

## Guardrails (mandatory)

- **Only through `xu.sh`.** Do not call `xdotool` / `xwd` directly. The chrome-debug guard hook blocks direct calls on any display, `:99` included.
- **Only the debug Chrome on `:99`.** Click page content, the Ask Gemini context-menu items and the Ask Gemini toolbar icon. Never click:
  - the profile/avatar button, sync or "Enter passphrase" prompts
  - other context-menu items (Search Google, Translate, Print, Inspect, ...)
  - Chrome settings, other extensions, or the window close button
- **Never type secrets** (passwords, passphrases, tokens) with `type_text`.
- **The chrome-debug guardrails apply as well** (allowed URLs, no account or Gemini settings, test chats only).
- **Never stop Chrome or Xephyr from here.** If the debug browser must be restarted, ask the user to close the Xephyr window themselves. Forced kills have already reset the profile's `Secure Preferences` once, unloading the extension.
