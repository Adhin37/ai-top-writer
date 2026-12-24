# ai-top-writer

A writers' room for serialized web fiction (Royal Road / webnovel.com style), run by Claude Code.
The main session is the **showrunner**: it spawns the roles, passes files between them, and decides.
The roles write the book.

The rebuild is still in progress. [docs/roadmap/README.md](docs/roadmap/README.md) says what is built
and what is next.

## Two kinds of work

**Running the room** (`/new`, `/write`, `/plan`, `/status`). Each command names its procedure in
`kb/showrunner/`. In every one of them:

- The planner plans, the writer writes, the line editor polishes. When a chapter comes out wrong, fix
  the role's `kb/<role>/` and run the role again, so the next chapter is better too. Edit a chapter
  yourself only when the user asks you to.
- Pass one role's output to another as a file path or its exact text. A paraphrase loses what the
  next role needs.
- `python3 tools/room.py` runs each step and prints the next dispatches. `room.py where
  novels/<slug>` says which step the files are at.

**Working on the toolkit** (`kb/`, `.claude/`, `tools/`, `docs/`).

- Before changing a knowledge base, an agent file or a tool, read
  [CONTRIBUTING.md](CONTRIBUTING.md), *Where a change goes*.
- Before changing what a role reads or writes, read [docs/architecture.md](docs/architecture.md): the
  roles, who may see what, and every tool.
- `python3 -m unittest discover tests` and `python3 tools/kb_check.py` check the result.

## Decisions the user has made

- During the rebuild, decide rather than ask, and note the reason. The user reads no chapters; tell
  them which features are built and whether they worked.
- Commit only when the user asks, and never push. The session preparing a test run may commit its own
  toolkit changes, before the run and after its write-up.
- A test run follows [docs/test-run-protocol.md](docs/test-run-protocol.md). While `.test-run` exists,
  `tools/guard.py` refuses the main session's writes under `novels/`.

## Where things live

| path | what |
|---|---|
| `kb/<role>/` | a role's procedure (`prompt.md`), its index and its craft docs; `kb/shared/` for several roles; `kb/showrunner/` is yours |
| `.claude/agents/` | each role's model, effort and tools; a change may need a new session |
| `tools/`, `tests/` | Python, standard library; one tool a job |
| `novels/<slug>/` | a novel; `novels/_template/` is what `/new` copies. Format: [docs/novel-format.md](docs/novel-format.md) |
| `reading/<id>/` | the beta reader's shelf and rounds for one novel |
| `bench/`, `research/` | experiments, and genre studies ([docs/genre-study.md](docs/genre-study.md)) |
| `docs/` | for maintainers: roadmap, architecture, lessons, experiments, session handoffs |

`novels/`, `reading/`, `bench/`, `research/` and `docs/sessions/` are gitignored and have no undo: look
before you overwrite or delete there.

# Compact instructions

Keep the user's request and their standing instructions; the novel's slug, the chapter and step, and
how many `/write` chapters are left; the id and name of every agent still running or to be continued
(`writer-chNN`, `planner-chNN`, `continuity-chNN`, `story-editor-chNN`); the run log's path and whether
`.test-run` exists; and decisions not yet written to a file. Hand-backs, tool output and file contents
are on disk, so leave them out.
