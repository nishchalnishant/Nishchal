---
name: security-check
description: Fast security pass before committing or pushing code - secrets, unsafe patterns, dependency and config risks. Use before every push, when adding an API key or integration, or when exposing an endpoint or bot.
---

# Security check (2-3 minutes, cheap)

1. **Secrets:** `git diff --cached | rg -n -i "(api[_-]?key|secret|token|password|totp|PRIVATE KEY|sk-or-|sk-ant-|AKIA)"`. Keys belong in the environment or the server's secrets file, never in code, config, tests, logs or notes. The git pre-commit hook and the Claude guard hook also block these. Don't bypass them.
2. **New dependency?** Pin the version, check it's maintained, and prefer the standard library or what the repo already uses.
3. **Inputs:** anything from users, the web, files, LLM output or broker/API responses is untrusted. Use parameterized SQL, no `shell=True` with that input, no `eval`, no `pickle`/`yaml.load` on it, and validate it before acting on it.
4. **Endpoints and bots:** authenticated, rate-limited, no debug mode, CORS not `*` with credentials. Telegram or webhook handlers check the sender.
5. **Logs:** no secrets, tokens or personal data. Log a secret's name only, never its value.
6. For anything non-trivial, ask the `security-auditor` agent to review the diff. Fix critical and high findings before pushing.

<!-- nis-tooling: managed copy, edit .nis-context/skills/ -->
