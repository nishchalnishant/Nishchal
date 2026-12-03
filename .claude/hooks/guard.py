#!/usr/bin/env python3
"""PreToolUse guard for Claude Code (and Grok Build, which reads .claude/ hooks).

Blocks, for every repo:
  - writing secrets (API keys, private keys, tokens) into any file
  - writing to .env*, secrets/, *.pem, *.key
Per-repo flags in .claude/hooks/guard.json:
  "trading": true   -> also blocks ALLOW_LIVE = True, OpenAlgo order endpoints in shell commands,
                       git push while NSE is open (push = deploy), and asks before deletes / force-push
  "broker_mcp_prefixes": [...] -> MCP server names whose tools are limited to read-only prefixes

Managed copy: edit Documents/GitHub/.nis-context/hooks/guard.py and re-run apply_tooling.py.
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "private key"),
    (r"sk-or-v1-[A-Za-z0-9]{20,}", "OpenRouter key"),
    (r"sk-ant-[A-Za-z0-9_\-]{20,}", "Anthropic key"),
    (r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}", "OpenAI-style key"),
    (r"AIza[0-9A-Za-z_\-]{35}", "Google API key"),
    (r"\bgh[pousr]_[A-Za-z0-9]{36}\b|github_pat_[A-Za-z0-9_]{40,}", "GitHub token"),
    (r"xox[baprs]-[A-Za-z0-9\-]{10,}", "Slack token"),
    (r"\b\d{8,10}:AA[A-Za-z0-9_\-]{33}\b", "Telegram bot token"),
    (r"eyJ[A-Za-z0-9_\-]{20,}\.eyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}", "JWT / session token"),
    (r"(?i)\b(?:api[_-]?key|api[_-]?secret|secret[_-]?key|access[_-]?token|auth[_-]?token|totp[_-]?(?:secret|key)|password|passwd)\b\s*[:=]\s*['\"][A-Za-z0-9/+_\-=]{16,}['\"]", "hard-coded credential"),
]
PLACEHOLDER = re.compile(r"(?i)your[_-]|example|placeholder|xxxx|<[^>]+>|\$\{|os\.environ|getenv|dummy|fake|test[_-]?key|redacted|\*\*\*")
BLOCKED_PATHS = re.compile(r"(^|/)(\.env(\..*)?|secrets/.*|.*\.pem|.*\.key)$")
ORDER_ENDPOINTS = re.compile(r"(?i)/api/v\d+/(placeorder|placesmartorder|basketorder|splitorder|modifyorder|cancelorder|cancelallorder|closeposition)")
READ_ONLY_PREFIXES = ("get_", "fetch_", "calculate_", "calculator", "curate_", "resolve_", "search_", "list_", "fno_mcx_contracts_search")


def out(decision: str, reason: str):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


def load_flags() -> dict:
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    try:
        with open(os.path.join(root, ".claude", "hooks", "guard.json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def find_secret(text: str):
    for pat, label in SECRET_PATTERNS:
        for m in re.finditer(pat, text or ""):
            line = text[max(0, text.rfind("\n", 0, m.start())):text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text)]
            if not PLACEHOLDER.search(line):
                return label
    return None


def nse_open_now() -> bool:
    ist = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
    if ist.weekday() >= 5:
        return False
    hm = ist.hour * 60 + ist.minute
    return 8 * 60 + 30 <= hm <= 15 * 60 + 55


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}
    flags = load_flags()
    trading = flags.get("trading", False)

    # Broker MCP: read-only tools only.
    for server in flags.get("broker_mcp_prefixes", []):
        prefix = f"mcp__{server}__"
        if tool.startswith(prefix):
            name = tool[len(prefix):]
            if not name.startswith(READ_ONLY_PREFIXES):
                out("deny", f"Blocked {tool}: the broker MCP is connected to Nis's REAL account and is read-only for agents. "
                            "Orders happen only in OpenAlgo Sandbox via the agents' own code.")
            sys.exit(0)

    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        rel = os.path.relpath(path, os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())) if path else ""
        if BLOCKED_PATHS.search(rel.replace(os.sep, "/")):
            out("deny", f"Blocked write to {rel}: secrets and .env files are written by Nis only.")
        texts = [ti.get("content", ""), ti.get("new_string", ""), ti.get("new_source", "")]
        texts += [e.get("new_string", "") for e in ti.get("edits", []) or []]
        blob = "\n".join(t for t in texts if t)
        label = find_secret(blob)
        if label:
            out("deny", f"Blocked: the change contains what looks like a {label}. Read secrets from the environment "
                        "or the server's secrets file; never write them into the repo.")
        if trading and re.search(r"ALLOW_LIVE\s*=\s*True", blob):
            out("deny", "Blocked: ALLOW_LIVE must stay False. Going live is Nis's decision (AlgoTrading non-negotiable rule).")
        sys.exit(0)

    if tool == "Bash":
        cmd = ti.get("command", "")
        label = find_secret(cmd)
        if label:
            out("deny", f"Blocked: the command contains what looks like a {label}.")
        if trading:
            if ORDER_ENDPOINTS.search(cmd):
                out("deny", "Blocked: agents never call OpenAlgo order endpoints directly. Orders go through agents/engine.py + guard.py only.")
            if re.search(r"\bgit\s+push\b", cmd) and "--dry-run" not in cmd:
                if nse_open_now():
                    out("deny", "Blocked: pushing to main deploys to the server. Push only when NSE is closed "
                                "(weekdays outside 08:30-15:55 IST, or weekends).")
                if re.search(r"\s(-f|--force|--force-with-lease)\b", cmd):
                    out("ask", "Force-push rewrites the deployed history. Nis must approve.")
            if re.search(r"(^|[;&|]\s*)(rm\s|git\s+rm\b|git\s+clean\b|git\s+reset\s+--hard)", cmd):
                out("ask", "AlgoTrading rule: nothing is deleted (retire, archive or move instead). Confirm this delete.")
    sys.exit(0)


if __name__ == "__main__":
    main()
