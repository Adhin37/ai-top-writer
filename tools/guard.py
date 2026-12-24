#!/usr/bin/env python3
"""PreToolUse hook: which role may read and write which paths.

Registered once in `.claude/settings.json` for Read|Grep|Glob|Write|Edit|MultiEdit|NotebookEdit|Bash.
It reads the hook payload on stdin, and exits 2 with a reason on stderr to refuse a call (0 allows it).

Who is calling: a payload with no `agent_id` is the main session (the showrunner); otherwise
`agent_type` names the role. Roles not in ROLES are not judged — the guard fails open on anything it
was not written for, because a guard that blocks work it was never meant to judge gets switched off.

Two kinds of role:
  * **cold** roles (beta reader, judge) read only an allowlist. Everything else — the bible, the
    plan, the author's intent — is exactly what they must not see. Their searches must be scoped.
  * **working** roles read everything except a denylist (other roles' rubrics, experiment arms,
    maintainer docs). This is routing, not a sandbox: it keeps the writer from writing toward the
    reader's questionnaire and the planner from designing toward the judge. A working role's search
    must not reach a denied folder: `Grep` over the project root, or over `kb/`, is refused
    (ripgrep skips gitignored `reading/` and `bench/`, but not `kb/judge/` or `docs/`).
Every role writes only its allowlist. An experiment's variant of a role, `<role>--<arm>` (an agent
file that changes only effort or model, `tools/bench.py`), is held to its role's rules.

Bash: the cold roles are given none, which is their real wall. A working role that has Bash (clerk,
continuity editor) may run only the project's tools, `python3 tools/<name>.py ...`, optionally piped
into `head` or `tail`; `cat reading/...` or `python3 -c` would walk around every rule above. A role
whose spec has `bash` runs only the tools it names (the canon researcher: `canon_fetch.py`, `scaffold.py`).
The main session (the showrunner) runs the room and does not write the book: it may not write a
novel's chapters, bible, plan, state or `novel.md`, nor the reader's shelf. `work/` stays open to it. A
`.hand-edit` file at the project root lifts that for an hour; only the user makes one. While a
`.test-run` file exists, everything under novels/ is closed and `.hand-edit` counts for nothing (a
benchmark run measures the room, not the showrunner). Its shell is checked too, for the usual ways of
writing a file (`sed -i`, `>`, `cp`, a Python script). That catches a slip, not a determined writer: a
path built at run time is not seen. The project's own tools are the procedure's steps, and pass.

Every Read it allows is appended to `docs/sessions/<session>.reads.tsv` (time, session, agent id,
role, path), so `tools/trace.py` knows exactly which `kb/` docs each role opened. The log never
blocks a call: if it cannot be written, the call goes ahead unlogged.
"""
import datetime
import json
import os
import re
import shlex
import sys
import time

COMMON_DENY = ["bench/**", "docs/**", "kb/judge/**"]
CRITIC_KBS = ["kb/beta-reader/**", "kb/story-editor/**", "kb/line-editor/**",
              "kb/continuity-editor/**", "kb/shared/grading.md"]

ROLES = {
    "beta-reader": {
        "read_only": ["reading/**", "kb/beta-reader/**"],
        "write": ["reading/**"],
        "why": "a beta reader knows only the pages in its reading folder - anything else is "
               "context a real reader would not have",
    },
    "judge": {
        "read_only": ["bench/*/blind/**", "kb/judge/**", "kb/shared/grading.md"],
        "write": [],
        "why": "a judge reads only the blind copies it was pointed at",
    },
    "writer": {
        "read_deny": COMMON_DENY + ["reading/**"] + CRITIC_KBS,
        "write": ["novels/*/work/**", "novels/*/chapters/**"],
        "why": "the writer works from the beat sheet, the bible and the editor's notes - not from "
               "the reader's questionnaire or the critics' rubrics",
    },
    "planner": {
        "read_deny": COMMON_DENY + ["kb/beta-reader/**", "kb/shared/grading.md"],
        "write": ["novels/*/novel.md", "novels/*/bible/**", "novels/*/plan/**",
                  "novels/*/state/**", "novels/*/work/**"],
        "why": "the planner designs the story, not toward the reader's questionnaire or the judge",
    },
    "story-editor": {
        "read_deny": COMMON_DENY,
        "write": ["novels/*/work/**"],
        "why": "the story editor's notes go to work/; experiment arms and maintainer docs are not "
               "part of the loop",
    },
    "line-editor": {
        "read_deny": COMMON_DENY + ["reading/**", "kb/beta-reader/**"],
        "write": ["novels/*/work/**", "novels/*/chapters/**"],
        "why": "the line editor polishes the accepted draft; reader reports are the story "
               "editor's input",
    },
    "continuity-editor": {
        "read_deny": COMMON_DENY + ["reading/**", "kb/beta-reader/**"],
        "write": ["novels/*/work/**"],
        "why": "the continuity editor checks the draft against the bible and state",
    },
    "clerk": {
        "read_deny": COMMON_DENY,
        "write": ["novels/*/state/**", "novels/*/plan/**", "novels/*/work/**", "reading/**"],
        "why": "the clerk writes state after a chapter is accepted",
    },
    "canon-researcher": {
        "read_deny": COMMON_DENY + ["reading/**"] + CRITIC_KBS,
        "write": ["novels/*/bible/canon.md", "novels/*/work/canon/**"],
        "bash": ["canon_fetch", "scaffold"],
        "why": "the canon researcher records what the source work says, in bible/canon.md; the "
               "story is the planner's",
    },
}

# What the main session leaves to the roles, and the file with which the user lifts it.
BOOK = ["novels/*/chapters/**", "novels/*/bible/**", "novels/*/plan/**", "novels/*/state/**",
        "novels/*/novel.md", "reading/*/shelf/**"]
HAND_EDIT = ".hand-edit"
HAND_EDIT_SECONDS = 3600

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
SEARCH_TOOLS = {"Grep", "Glob"}
GLOB_CHARS = re.compile(r"[*?\[{]")
# A working role's Bash: one project tool, optionally piped into head or tail. No other shell syntax.
TOOL_CMD = re.compile(r"^python3\s+(?:\S*/)?tools/([\w-]+)\.py(?:\s+[^\s;&|`$<>(){}\\]+)*"
                      r"(?:\s+2>&1)?"
                      r"(?:\s*\|\s*(?:head|tail)(?:\s+-n)?(?:\s+-?\d+)?)*\s*$")


def _glob_re(pattern):
    """`**` any depth, `*` one segment, `?` one character. Anchored."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def matches(pattern, rel):
    """True if the repo-relative path `rel` falls under `pattern`. `dir/**` also matches `dir`."""
    if _glob_re(pattern).match(rel):
        return True
    if pattern.endswith("/**") and _glob_re(pattern[:-3]).match(rel):
        return True
    return False


def project_root(payload):
    cwd = payload.get("cwd")
    return os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR")
                            or (cwd if isinstance(cwd, str) and cwd else os.getcwd()))


def relpath(path, root):
    """Repo-relative POSIX path, "" for the root itself, None for anything outside the project.
    Symlinks, `..` and a leading `//` are resolved first, so an alias cannot pass for an outsider."""
    p = path if os.path.isabs(path) else os.path.join(root, path)
    p = os.path.realpath(p)
    root = os.path.realpath(root)
    if p == root:
        return ""
    if p.startswith(root + os.sep):
        return p[len(root) + 1:].replace(os.sep, "/")
    return None


def _static_prefix(pattern):
    """The part of a glob before its first wildcard segment: `reading/r1/*.md` -> `reading/r1`."""
    segs = []
    for seg in pattern.replace(os.sep, "/").split("/"):
        if GLOB_CHARS.search(seg):
            break
        segs.append(seg)
    return "/".join(segs)


def _path_arg(ti, *keys):
    for key in keys:
        val = ti.get(key)
        if isinstance(val, str) and val:
            return val
    return None


def _search_targets(tool, ti):
    """A search with no path searches the working directory, so its target is the root itself.
    A Glob searches `path` joined with the pattern's fixed part: `reading/r1/*.md` with no path is
    scoped to reading/r1, and `**/*.md` is not scoped at all."""
    base = _path_arg(ti, "path") or ""
    pattern = _path_arg(ti, "pattern") if tool == "Glob" else None
    if not pattern:
        return [("search", base or ".")]
    prefix = _static_prefix(pattern)
    if os.path.isabs(pattern):
        out = [("search", prefix or os.sep)]
    else:
        out = [("search", os.path.join(base or ".", prefix) if prefix else (base or "."))]
    if ".." in pattern.replace(os.sep, "/").split("/"):
        out.append(("search", os.sep))  # climbs out of wherever it starts: judge it as outside
    return out


def targets(payload):
    """(kind, path) pairs this call touches; kind is 'read' or 'write'."""
    tool = str(payload.get("tool_name") or "")
    ti = payload.get("tool_input") or {}
    if not isinstance(ti, dict):
        return []
    if tool in WRITE_TOOLS:
        path = _path_arg(ti, "file_path", "notebook_path")
        return [("write", path)] if path else []
    if tool == "Read":
        path = _path_arg(ti, "file_path")
        return [("read", path)] if path else []
    if tool in SEARCH_TOOLS:
        return _search_targets(tool, ti)
    if tool == "Bash":
        cmd = ti.get("command")
        return [("bash", cmd if isinstance(cmd, str) else "")]
    return []


HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?\n[ \t]*\2(?=\n|$)", re.S)
REDIRECT = re.compile(r">>?\|?\s*['\"]?([^\s'\"<>&|;()]+)")
# An interpreter running something other than a project tool or a module (`python3 -m unittest`).
INTERPRETER = re.compile(r"(?:^|[\s;|&(])(?:[^\s;|&(]*/)?(?:python3?|perl|node|ruby|bash|sh|zsh)"
                         r"(?=\s)(?!\s+(?:\S*/)?tools/[\w-]+\.py)(?!\s+-m\s)([^\n;|&]*)")
CODE_WRITE = re.compile(r"write_text|write_bytes|writeFile|\.write\(|shutil\.|\bsed\s+-i"
                        r"|os\.(?:remove|rename|replace|unlink)|\bopen\([^)\n]*,\s*['\"][wax]")
MAKES_MARKER = re.compile(r"open\([^)\n]*\.hand-edit|\.hand-edit['\"]\s*\)+\.(?:touch|write)")
BOOK_PATH = re.compile(r"(?:novels|reading)/[\w./*-]+")
BOOK_PART = re.compile(r"\b(?:chapters|bible|plan|state|shelf)/|\bnovel\.md")
ALL_ARGS = {"mv", "rm", "tee", "touch", "truncate", "unlink"}
LAST_ARG = {"cp", "install", "ln", "rsync"}


def _expand(cmd):
    """The command with its own plain `NAME=value` and `for NAME in ...` variables filled in."""
    shell = HEREDOC.sub(lambda m: m.group(3) + "\n", cmd)     # a script's own names are not the shell's
    names = dict(re.findall(r"(?:^|[\s;&(])(\w+)=([^\s;&|$`()]+)", shell))
    names.update(re.findall(r"\bfor\s+(\w+)\s+in\s+([^;\n]+)", shell))
    for _ in range(3):
        cmd = re.sub(r"\$(?:\{(\w+)\}|(\w+))",
                     lambda m: names.get(m.group(1) or m.group(2), m.group(0)), cmd)
    return cmd


def _code(cmd, lines, base):
    """The pieces of a command that an interpreter runs: the command lines themselves (`-c`), a heredoc
    on its stdin (`python3 - <<E`), a script it is given, or a heredoc saved to that script first.
    A heredoc that goes to a log, or to a script as its input, is data."""
    runs = INTERPRETER.findall(lines)
    if not runs:
        return []
    out = [lines] + [_script_text(a, base) for a in runs]
    for m in HEREDOC.finditer(cmd):
        head = cmd[cmd.rfind("\n", 0, m.start()) + 1:m.start()]
        run = INTERPRETER.findall(head + " \n")
        saved = REDIRECT.findall(head + m.group(3))
        if (run and run[-1].strip() in ("", "-")) or any(s in a for s in saved for a in runs):
            out.append(m.group(0))
    return out


def _script_text(args, base):
    """The script an interpreter is given, when it is a file that can be read."""
    for word in args.replace("'", " ").replace('"', " ").split():
        if word.startswith("-"):
            continue
        try:
            with open(os.path.join(base, word), encoding="utf-8", errors="replace") as fh:
                return fh.read(400000)
        except OSError:
            return ""
    return ""


def shell_writes(cmd, root, cwd):
    """Repo-relative paths a shell command writes, as far as its text shows."""
    cmd = _expand(cmd)
    lines = HEREDOC.sub(lambda m: m.group(3) + "\n", cmd)     # the bodies are data, not commands
    out, base = [], cwd
    for seg in re.split(r"&&|\|\|?|;|\n", lines):
        out += [relpath(os.path.join(base, x), root) for x in REDIRECT.findall(seg)]
        try:
            words = shlex.split(seg)
        except ValueError:
            words = seg.split()
        while words and (words[0] in ("do", "then", "else", "eval", "sudo", "(", "{")
                         or re.match(r"^\w+=", words[0])):
            words = words[1:]
        if not words:
            continue
        name, args = os.path.basename(words[0]), [w for w in words[1:] if not w.startswith("-")]
        if name == "cd" and args:
            base = os.path.join(base, os.path.expanduser(args[0]))
        elif name in ALL_ARGS or (name in ("sed", "perl")
                                  and any(re.match(r"^(-[a-zA-Z]*i|--in-place)", w) for w in words)):
            out += [relpath(os.path.join(base, x), root) for x in args]
        elif name in LAST_ARG and args:
            out.append(relpath(os.path.join(base, args[-1]), root))
    for code in _code(cmd, lines, base):
        if not CODE_WRITE.search(code):
            continue
        if MAKES_MARKER.search(code):
            out.append(HAND_EDIT)
        if BOOK_PART.search(code):
            # Which file it opens for writing is not readable here: naming a real book is enough.
            for path in BOOK_PATH.findall(code):
                book = "/".join(path.split("/")[:2])
                if os.path.isdir(os.path.join(root, book)):
                    out.append(path if any(matches(b, path) for b in BOOK) else book)
    return [r for r in out if r]


def _hand_edit_open(root):
    try:
        return time.time() - os.path.getmtime(os.path.join(root, HAND_EDIT)) < HAND_EDIT_SECONDS
    except OSError:
        return False


def _is_book(rel):
    if rel == "novels/_template" or rel.startswith("novels/_template/"):
        return False
    return (any(matches(b, rel) for b in BOOK)
            or re.match(r"^(novels|reading)/[^/]+$", rel) is not None and "." not in rel)


def _showrunner_verdict(payload, root):
    """The main session runs the room; the roles write the book."""
    armed = os.path.exists(os.path.join(root, ".test-run"))
    written = []
    for kind, path in targets(payload):
        if kind == "write":
            written.append(relpath(path, root))
        elif kind == "bash":
            cwd = payload.get("cwd")
            written += shell_writes(path, root, cwd if isinstance(cwd, str) and cwd else root)
    for rel in written:
        if not rel:
            continue
        if rel == HAND_EDIT and not _only_removes(payload):
            return ("`%s` is the user's to make: it is how they allow you to edit the book by hand. "
                    "Give them the command `touch %s` to run" % (HAND_EDIT, HAND_EDIT))
        if armed and matches("novels/**", rel):
            return ("`%s`: a test run is armed (.test-run exists), and the showrunner writes "
                    "nothing under novels/ during a run - a chapter repaired by hand measures the "
                    "showrunner, not the room" % rel)
        if _is_book(rel) and (armed or not _hand_edit_open(root)):
            return ("`%s`: the roles write the book, and you run them. The user's notes on a chapter "
                    "go to the planner and the writer, verbatim (kb/showrunner/loop.md, A change the "
                    "user asks for). Only if they said to edit it by hand yourself, ask them to run "
                    "`touch %s`, which allows it for an hour. If this command only reads the book, "
                    "run that part apart from the part that writes elsewhere" % (rel, HAND_EDIT))
    return None


def _only_removes(payload):
    cmd = str((payload.get("tool_input") or {}).get("command") or "").strip()
    return re.match(r"^rm\s+(-f\s+)?%s$" % re.escape(HAND_EDIT), cmd) is not None


def _denied_below(spec, rel):
    """A denied folder inside the searched one: `kb/judge/**` lies below `kb` and below the root."""
    for pattern in spec["read_deny"]:
        fixed = _static_prefix(pattern)
        if fixed and (rel == "" or fixed.startswith(rel + "/")):
            return fixed
    return None


def _one_target(spec, kind, rel, shown):
    if kind == "bash":
        m = None if "read_only" in spec else TOOL_CMD.match(shown.strip())
        if not m:
            return ("`%s`: your shell runs the project's tools only (python3 tools/<name>.py), one "
                    "a call; open a file with Read" % shown.strip()[:80])
        if "bash" in spec and m.group(1) not in spec["bash"]:
            return "`%s`: your shell runs %s only" % (
                shown.strip()[:80], ", ".join("tools/%s.py" % t for t in spec["bash"]))
        return None
    if kind == "write":
        if rel is None or not any(matches(p, rel) for p in spec["write"]):
            return "`%s` is not yours to write" % shown
        return None
    if "read_only" in spec:
        if rel == "":
            return "this search is unscoped"
        if rel is None or not any(matches(p, rel) for p in spec["read_only"]):
            return "`%s` is not yours to open" % shown
        return None
    if rel is not None and any(matches(p, rel) for p in spec["read_deny"]):
        return "`%s` is not yours to open" % shown
    if kind == "search":
        if rel is None:
            return "this search leaves the project"
        below = _denied_below(spec, rel)
        if below:
            return "this search reaches `%s`; scope it to the folder you need" % below
    return None


def role_of(agent_type):
    """The role an agent type answers to: `story-editor--medium` is the story editor."""
    return str(agent_type or "").strip().split("--", 1)[0]


def verdict(payload):
    """None to allow, or the reason the call is refused."""
    root = project_root(payload)
    if not payload.get("agent_id"):
        return _showrunner_verdict(payload, root)
    spec = ROLES.get(role_of(payload.get("agent_type")))
    if spec is None:
        return None                     # a role this guard was not written for
    for kind, path in targets(payload):
        rel = None if kind == "bash" else relpath(path, root)
        what = _one_target(spec, kind, rel, path if kind == "bash" or rel is None else rel)
        if what:
            return "%s - %s" % (what, spec["why"])
    return None


def log_read(payload):
    """Append an allowed Read to the session's read log. Never raises."""
    try:
        if payload.get("tool_name") != "Read":
            return
        path = _path_arg(payload.get("tool_input") or {}, "file_path")
        session = re.sub(r"[^\w.-]", "", str(payload.get("session_id") or ""))
        if not path or not session:
            return
        root = project_root(payload)
        rel = relpath(path, root)
        role = str(payload.get("agent_type") or "").strip() if payload.get("agent_id") else ""
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        out = os.path.join(root, "docs", "sessions", session + ".reads.tsv")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "a", encoding="utf-8") as fh:
            fh.write("\t".join((stamp, session, str(payload.get("agent_id") or ""),
                                role or "showrunner", rel if rel is not None else path)) + "\n")
    except Exception:       # a log must never stop the call it records
        pass


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except (ValueError, TypeError):
        return 0
    if not isinstance(payload, dict):
        return 0
    why = verdict(payload)
    if why:
        tail = ("If your task genuinely needs it, say so in your report and carry on with what you "
                "have.\n" if payload.get("agent_id") else "")
        sys.stderr.write("Blocked: %s.\n%s" % (why, tail))
        return 2
    log_read(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
