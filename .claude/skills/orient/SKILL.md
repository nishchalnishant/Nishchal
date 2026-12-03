---
name: orient
description: Get up to speed on this repo cheaply before changing anything. Use at the start of a task, when picking up someone else's thread, or when you're unsure where something lives.
---

# Orient (spend as few tokens as possible)

1. **Read the handoff first.** If `NOTES.md` exists, read only its latest entries (the top ~40 lines). They say what the last agent did and what's next.
2. **Check recent history:** `git log --oneline -15` and `git status --short`. Don't open diffs unless you need them.
3. **Find, then read.** Locate code with `rg -n "<term>"` or a glob, then read only the line ranges you need. Don't open whole large files to skim them.
4. **Never read** lockfiles, build output (`dist/`, `.astro/`), virtualenvs, `node_modules/`, data dumps, PDFs, or anything under `secrets/` / `.env*`. The repo's ignore files and permission rules already block most of these.
5. **Don't re-read** a file that's already in your context unless it changed.
6. **Long command output:** pipe it through `| tail -40` (failures) or `| head -40` (listings). Never paste whole logs into the conversation.
7. **Library or framework questions:** use the docs MCP (`context7`, or `astro-docs` in the site repo) before web search. It returns exact, current docs in fewer tokens.
8. **Plan before big edits.** For anything touching more than 3 files, write a 3–6 line plan first, then work through it.

<!-- nis-tooling: managed copy, edit .nis-context/skills/ -->
