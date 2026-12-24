# Writing a knowledge base

How the docs under `kb/` are laid out and written. `python3 tools/kb_check.py` checks the format.

## The shape of a knowledge base

```
kb/<role>/
  index.md      the role's map. Preloaded (the prompt tells the agent to read it first). One line per
                doc: link, what it is for, and when to open it. No frontmatter (OKF reserved file)
  prompt.md     the role's procedure: inputs, outputs, steps. The agent file points here
  <doc>.md      one topic each, OKF frontmatter, opened on demand
kb/shared/      docs more than one role opens (the format spec, the glossary). A role's index links
                the shared docs it uses
```

- **One level of disclosure.** A role goes index → doc and never index → sub-index → doc. A second
  level "never helps and sometimes breaks accuracy" (arXiv 2607.17598).
- **OKF frontmatter.** `type` is required; `title` and `description` are recommended. The types used
  here are:
  - `howto`: how to do one thing;
  - `example`: worked examples;
  - `reference`: facts and formats;
  - `protocol`: a procedure with inputs and outputs;
  - `catalog`: a list of patterns, for critics.

  Two custom keys are allowed: `roles:` (who opens it) and `toggle:` (the `novel.md` key that
  switches it on, for optional modules). OKF says consumers keep unknown keys.

**Every craft doc follows this template:**

```markdown
---
type: howto
title: <topic>
description: <one sentence: what a reader of the doc can do afterwards>
---
# <topic>

<The idea in three sentences or fewer.>

## Examples
<Two or three worked examples: the version that works, and a flat version beside it with one
line on the difference. Invented, genre-neutral nouns.>

## When to break it
<The case where the chapter is better without this.>
```

**How to write a doc:**
- **Prefer examples to rules.** A doc that grows by adding "don't" lines is getting worse, whatever
  its length. `tools/kb_check.py` prints each doc's negation count so the trend is visible. It is a
  number to watch, never a limit.
- **Keep history out.** "Run #4 shipped…" belongs in `docs/lessons.md`, never in a knowledge base. An
  agent reading why a rule exists is spending attention on the past.
- **Output templates are wire; teaching stays prose.** A `prompt.md` that defines what a role hands
  back links `kb/shared/wire.md` instead of restating its rules. Craft docs keep writing
  in full sentences and examples.
- **Keep examples genre-neutral.** Use invented proper nouns and portable officialdom (an inspector, a
  toll-keeper). The last novel always leaks into the examples written right after it, so sweep
  for it at the end of every run.
