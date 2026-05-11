---
name: mcporter
description: Use the mcporter CLI to list, configure, auth, and call MCP servers/tools directly (HTTP or stdio), including ad-hoc servers, config edits, and CLI/type generation.
metadata: {"clawdbot":{"emoji":"📦","requires":{"bins":["mcporter"],"install":[{"id":"node","kind":"node","package":"mcporter","bins":["mcporter"],"label":"Install mcporter (node)"}]}}}
---

# mcporter

Use `mcporter` to work with MCP servers directly.

Quick start
- `mcporter list`
- `mcporter list <server> --schema`
- `mcporter call <server.tool> key=value`

Call tools
- Selector: `mcporter call linear.list_issues team=ENG limit:5`
- Function syntax: `mcporter call "linear.create_issue(title: \"Bug\")"`
- Full URL: `mcporter call https://api.example.com/mcp.fetch url:https://example.com`
- Stdio: `mcporter call --stdio "bun run ./server.ts" scrape url=https://example.com`
- JSON payload: `mcporter call <server.tool> --args '{"limit":5}'`

Auth + config
- OAuth: `mcporter auth <server | url> [--reset]`
- Config: `mcporter config list|get|add|remove|import|login|logout`

Daemon
- `mcporter daemon start|status|stop|restart`

Codegen
- CLI: `mcporter generate-cli --server <name>` or `--command <url>`
- Inspect: `mcporter inspect-cli <path> [--json]`
- TS: `mcporter emit-ts <server> --mode client|types`

Notes
- Config default: `./config/mcporter.json` (override with `--config`).
- Prefer `--output json` for machine-readable results.

## Known Issues

### SKILL.md validation failure: "Unexpected key(s) in frontmatter: homepage"

When installing mcporter via `npx clawhub install`, the downloaded SKILL.md may contain a `homepage` field in the frontmatter. The skill-creator `package_skill.py` validation rejects this because `homepage` is not an allowed frontmatter key.

**Fix**: Remove the `homepage` line from SKILL.md frontmatter before packaging:

```
# Before (fails validation):
---
name: mcporter
description: ...
homepage: http://mcporter.dev     # <- REMOVE THIS
metadata: {"clawdbot":...}
---

# After (validates OK):
---
name: mcporter
description: ...
metadata: {"clawdbot":...}
---
```
