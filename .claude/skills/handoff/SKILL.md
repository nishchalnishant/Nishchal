---
name: handoff
description: Leave a short handoff note in NOTES.md so the next agent or thread starts without re-exploring. Use when finishing a task, before stopping, or when the context is getting long.
---

# Handoff

Update `NOTES.md` at the repo root (create it if missing). Put the new entry at the **top**:

```
## YYYY-MM-DD: <one-line goal of this thread>
- Changed: <files or areas, one line each>
- Decided: <decisions and why, if any>
- Open / next: <what's unfinished, known failures, the next step>
```

Rules:
- Keep each entry to 8 lines or fewer, and only facts that would change what the next agent does. No narration of steps.
- Keep the whole file under ~60 lines. When it grows past that, collapse the oldest entries into a single `## Earlier` section with one line each.
- Never put secrets, tokens, account numbers or personal data in it.
- If the task changed how the project runs (new command, new env var, new folder), also update the `## This project` part of `AGENTS.md` above the managed block, in one or two lines.

<!-- nis-tooling: managed copy, edit .nis-context/skills/ -->
