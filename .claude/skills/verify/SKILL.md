---
name: verify
description: Check a change actually works before calling it done. Use after any code or content change, and before committing.
---

# Verify

Run this repo's checks:

```bash
npm run build 2>&1 | tail -30
```

Rules:
- Run them from the repo (or worktree) root. If `.venv` or `node_modules` is missing, run the project's Setup action first. In T3 Code it runs automatically for new worktrees.
- Read only the tail of the output (the commands already pipe to `tail`). Fix the first real failure, then re-run. Don't re-run unchanged code hoping for a different result.
- If a check was already failing before your change, say so, and don't "fix" unrelated failures unless you were asked to.
- Report the result in one line: what ran, pass or fail, and anything you skipped and why.

<!-- nis-tooling: managed copy, edit .nis-context/skills/ -->
