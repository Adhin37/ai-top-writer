---
name: chrome-debug
description: Start (or reuse) the debug Chrome with remote debugging on port 9222 and the unpacked Ask Gemini extension, inside an isolated Xephyr screen (:99), so the chrome-devtools MCP server can drive it. Use when the user wants Claude to control the browser, test the extension live, or check a Gemini page. For native UI (context menu, toolbar) combine with the xephyr-use skill.
---

# Debug Chrome for the chrome-devtools MCP

Chrome is the Flathub build (`com.google.Chrome`) on Zorin OS (X11, 3 monitors). The plain `google-chrome` binary does not exist. The MCP server is defined in `.mcp.json` and attaches to `http://127.0.0.1:9222`.

The debug Chrome runs **inside Xephyr on display `:99`**, a nested X server shown as one window on the user's desktop. It is placed on the **built-in display** (`eDP-1-1`, 2560x1600 at +1920+0, the user's "screen 1") and sized to fill it. There is no window manager inside Xephyr, so Chrome cannot be maximized: it is launched at the full Xephyr size instead. If `xrandr --listactivemonitors` shows a different geometry for `eDP-1-1`, use that. Native-UI automation (xephyr-use skill) targets `:99` only, so it can never reach the user's real monitors (`:0`).

## Steps

1. **Check whether it is already running.**
   `curl -s http://127.0.0.1:9222/json/version`
   If it answers, skip to step 4. **Never start a second instance on the same profile.** The Flatpak sandbox hides the profile lock, so two instances can corrupt `.chrome-debug`.

2. **Build the extension.** `npm run build`. The manifest loads `src/**/*.min.*`, so Chrome needs a fresh build.

3. **Start Xephyr, then Chrome on `:99`** (each with Bash `run_in_background: true`, from the project root):

   ```bash
   # only if `.claude/skills/xephyr-use/xu.sh get_screen_size` fails (Xephyr not running yet)
   Xephyr :99 -screen 2560x1600+1920+0 -title "Ask Gemini debug (Claude)" -ac -br -noreset
   ```

   ```bash
   DISPLAY=:99 flatpak run --filesystem="$PWD" com.google.Chrome \
     --remote-debugging-port=9222 \
     --user-data-dir="$PWD/.chrome-debug" \
     --no-first-run --window-position=0,0 --window-size=2560,1600 about:blank
   ```

   Then poll until `curl -s http://127.0.0.1:9222/json/version` answers (up to about 20 s). Do not pass `--load-extension`: branded Chrome 137+ ignores it.

4. **Extension loaded?** The `.chrome-debug` profile persists, so the unpacked extension is loaded once and stays. Use the MCP page list (or `curl -s http://127.0.0.1:9222/json`) and look for a `chrome-extension://` target. If it is missing, tell the user to open `chrome://extensions`, enable Developer mode and **Load unpacked** on the project root. Do not try to do this through automation.

5. **After code changes:** run `npm run build`, then call `reload_extension` with id `nbcpccbpelghopjbpdbhopaheaphjeob` (or click the reload icon on its card in `chrome://extensions`). Skipping the reload means testing old code. What a reload does and does not refresh:
   - **`manifest.json`** (permissions, host permissions, CSP, content_scripts, commands, `minimum_chrome_version`) is only re-read on reload. Confirm permission changes with `evaluate_script` on the service worker: `() => chrome.permissions.getAll()`.
   - **Service worker** restarts with the new code. `list_pages` may still show the old worker id for a moment; use the newest `sw-N`.
   - **Content script:** Gemini tabs that were already open keep the old `content.js` until the tab itself is reloaded. Reload or open a fresh Gemini tab after the extension reload.
   - **Popup / options / welcome pages** that are already open keep the old code. Close and reopen them.
   - **Storage** (`chrome.storage.local` / `sync`) survives a reload; `chrome.storage.session` is cleared.

6. **MCP not connected?** If the `chrome-devtools` tools are missing, ask the user to run `/mcp` and reconnect, or reload the window. After a Chrome restart, page ids change: call `list_pages` again.

7. **Stopping or restarting the debug Chrome: ask the user** to close the Xephyr window, which shuts Chrome down cleanly. Never kill Chrome or Xephyr processes yourself: a forced stop has already reset the profile's `Secure Preferences` once, which unloaded the extension and required a manual **Load unpacked**.

## Native UI (context menu, toolbar)

DevTools cannot reach Chrome's native UI. Use the **xephyr-use** skill (`.claude/skills/xephyr-use/xu.sh`, locked to `:99`). It covers screenshots, clicks and keys, plus the Ask Gemini context-menu recipe.

## Guardrails (mandatory)

The debug profile is separate from the user's normal Chrome, but it is **signed in to the user's real Google account**. Anything done on Google's side is real.

- **Purpose only:** use this browser only to test or inspect the Ask Gemini extension. No web searches, no general browsing, no looking things up. Use WebSearch / WebFetch for research.
- **Allowed URLs** (enforced by `.claude/hooks/chrome-debug-guard.sh`): `gemini.google.com`, `consent.google.com`, the extension's own `chrome-extension://nbcpccbpelghopjbpdbhopaheaphjeob/*` pages, `chrome://extensions`, `about:blank`, and `https://example.com/` (neutral page for `activeTab` and context-menu tests). If a test needs any other page, ask the user first.
- **Extension tools:** `reload_extension` / `trigger_extension_action` only on `nbcpccbpelghopjbpdbhopaheaphjeob`. `install_extension` / `uninstall_extension` are blocked by the hook. Do not edit the hook to get around it.
- **xdotool / xwd only on `:99`.** Never act on the user's real display `:0`. Only click Chrome content, its context menu items for Ask Gemini, or the Ask Gemini toolbar icon. Never click the profile/avatar button, the "Enter passphrase" sync prompt, or other menu items (Search Google, Translate, Print, ...).
- **Never touch account or browser settings:** no Google Account pages, no Gemini settings / Apps Activity / saved info / extensions-in-Gemini toggles, no `chrome://settings`, no sync, passwords or payment pages. Do not follow links that leave the allowed URLs.
- **Gemini chats:** sending test prompts is fine. Do not delete, rename, pin or share existing conversations. Prefer **Temporary chat** for test sends when the scenario allows it.
- **`chrome://extensions`:** only reload the Ask Gemini card or read its errors. Never remove, disable or change other extensions or their site access.
- **Extension settings** (options page, `chrome.storage`) may be changed for a test. Say what you changed, and restore it afterwards when the user relies on it.
- **Do not upload user files.** Only use test files from the repo (`e2e/`), never files from the user's home folders.

## Notes

- Gemini sign-in is stored in `.chrome-debug` (gitignored). If uploads or thinking-level switching are disabled, ask the user to sign in once in that window.
- The popup can also be opened as a tab: `chrome-extension://nbcpccbpelghopjbpdbhopaheaphjeob/src/popup/popup.html` (needs `--categoryExtensions` in `.mcp.json`), or as the real popup with `trigger_extension_action`.
- To check what an `activeTab` grant exposes without a click: navigate to `about:blank` and back (a same-origin reload keeps the grant), check that `chrome.tabs.query({ active: true, lastFocusedWindow: true })` in the service worker hides `url`/`title`, then `trigger_extension_action` and query again.
- Never use `flatpak override`: it would widen the sandbox of the user's normal Chrome.
