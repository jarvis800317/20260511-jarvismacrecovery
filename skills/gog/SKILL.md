---
name: gog
description: Google Workspace CLI for Gmail, Calendar, Drive, Contacts, Sheets, and Docs.
homepage: https://gogcli.sh
metadata: {"clawdbot":{"emoji":"🎮","requires":{"bins":["gog"]},"install":[{"id":"brew","kind":"brew","formula":"steipete/tap/gogcli","bins":["gog"],"label":"Install gog (brew)"}]}}
---

# gog

Use `gog` for Gmail/Calendar/Drive/Contacts/Sheets/Docs. Requires OAuth setup.

Setup (once)
- `gog auth add you@gmail.com --services gmail,calendar,drive,contacts,sheets,docs`
- `gog auth list`

## ⚠️ Critical: Enable ALL needed APIs in Google Cloud Console FIRST

Before using gog, you MUST enable APIs for your OAuth project. Each service needs its own enable:

| Service | Enable URL | gog subcommand |
|---------|-----------|-----------------|
| Gmail | https://console.developers.google.com/apis/api/gmail.googleapis.com/overview | `gog gmail search/send/read` |
| Calendar | https://console.developers.google.com/apis/api/calendar-json.googleapis.com/overview | `gog calendar list` |
| Drive | https://console.developers.google.com/apis/api/drive.googleapis.com/overview | `gog drive ls/search` |
| Contacts | https://console.developers.google.com/apis/api/people.googleapis.com/overview | `gog contacts list` |
| Tasks | https://console.developers.google.com/apis/api/tasks.googleapis.com/overview | `gog tasks list @default` |

## Setup — Full OAuth (all services at once)

After enabling all APIs above, run ONE re-auth command to get all scopes:
```bash
gog auth add <you@gmail.com> --services gmail,calendar,drive,contacts,tasks --force-consent
```

If you enable a new API later (e.g. Tasks), re-run with `--force-consent` to add its OAuth scope.

## Setup Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `config_exists: false` | Normal, config optional | Works fine if `credentials_exists: true` |
| `gmail: Expected "<query> ..."` | Wrong subcommand | Use `gog gmail search "in:inbox"` not `gog gmail list` |
| `Gmail API is not enabled` | API not turned on in Cloud Console | Visit console.developers.google.com/apis/api/gmail.googleapis.com/overview |
| Calendar/Drive/Contacts/Tasks 403 `insufficientPermissions` | Missing OAuth scope for that service | Re-run `gog auth add <account> --services gmail,calendar,drive,contacts,tasks --force-consent` |
| `gog tasks list` → `expected "<tasklistId>"` | Wrong syntax | Use `gog tasks list @default` |
| Drive `ls` → `unexpected argument "list"` | Wrong subcommand | Use `gog drive ls` (not `drive list`) |
| Drive `move` → `unexpected argument` | Wrong syntax | Use `gog drive move <fileId> --parent <folderId>` — `--parent` is required, not positional |
| Drive `rm` in script → `refusing to trash without --force` | Non-interactive mode blocks deletion | Add `--force` flag: `gog drive rm <fileId> --force` |
| Drive `upload` → `unknown flag --file` | Wrong flag position | File path is positional: `gog drive upload /local/path --parent <folderId>` |
| Drive `mv` → `unexpected argument` | `mv` is not a subcommand, use `move` | Use `gog drive move <fileId> --parent <folderId>` |
| Drive `ls <folderId>` → `unexpected argument` | `ls` doesn't accept folder ID positionally | Use `gog drive search "name" --limit 10` or `gog drive tree` |

Common commands
- Gmail search: `gog gmail search 'in:inbox' --limit 5 --plain`
- Gmail read: `gog gmail read <message_id> --plain`
- Gmail send: `gog gmail send --to a@b.com --subject "Hi" --body "Hello" --plain`
- Calendar: `gog calendar list --limit 10 --plain`
- Drive ls: `gog drive ls --limit 10 --plain` (⚠️ not `drive list`)
- Drive search: `gog drive search "filename" --limit 10 --plain`
- Drive upload: `gog drive upload /local/path --parent <folderId>` (file path is positional, NOT `--file`) |
- Contacts: `gog contacts list --limit 20 --plain`
- Tasks: `gog tasks list @default --plain` (⚠️ `@default` is the default task list ID)
- Sheets get: `gog sheets get <sheetId> "Tab!A1:D10" --json`
- Sheets update: `gog sheets update <sheetId> "Tab!A1:B2" --values-json '[["A","B"],["1","2"]]' --input USER_ENTERED`
- Sheets append: `gog sheets append <sheetId> "Tab!A:C" --values-json '[["x","y","z"]]' --insert INSERT_ROWS`
- Sheets clear: `gog sheets clear <sheetId> "Tab!A2:Z"`
- Sheets metadata: `gog sheets metadata <sheetId> --json`
- Docs export: `gog docs export <docId> --format txt --out /tmp/doc.txt`
- Docs cat: `gog docs cat <docId>`
- Auth status: `gog auth status --plain`

Notes
- Set `GOG_ACCOUNT=you@gmail.com` to avoid repeating `--account`.
- For scripting, prefer `--json` plus `--no-input`.
- Sheets values can be passed via `--values-json` (recommended) or as inline rows.
- Docs supports export/cat/copy. In-place edits require a Docs API client (not in gog).
- Confirm before sending mail or creating events.
