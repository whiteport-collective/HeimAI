---
tool: microsoft365
used_by: [the person's own agent]
skills: []
needs: Python 3 with requests, the Bitwarden CLI
version: 0.1.0
copied_from: "an earlier agent-space repo, 2026-11-20, when it was archived; translated to English"
---

# microsoft365

Outlook mail, the Outlook calendar and Teams chats through Microsoft Graph, with one Python script, `ms365.py`. No MCP and no connector: it works in every session and on every computer with Python, `requests` and the Bitwarden CLI.

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/microsoft365/`.

## Calls

`BW_SESSION` is passed in the environment per command (from `bw unlock`), never saved.

```bash
MS=agents/heim/tools/microsoft365/ms365.py
BW_SESSION=... python $MS me
BW_SESSION=... python $MS mail --top 20                 # latest in all folders, * = unread
BW_SESSION=... python $MS mail --query "schedule week 45"
BW_SESSION=... python $MS mail --folder inbox
BW_SESSION=... python $MS read <message-id>
BW_SESSION=... python $MS draft --to name@example.com --subject "Subject" --body "Text"
BW_SESSION=... python $MS calendar --days 14
BW_SESSION=... python $MS chats                         # Teams chats, latest first
BW_SESSION=... python $MS chat <chat-id> --top 50
```

## Sign-in

- **The first time, and when the refresh token has died:** `python $MS login` opens Microsoft's sign-in in the browser and receives the answer on `http://localhost:<port>` (authorization code with PKCE). The person signs in themselves; the agent never types the password. `python $MS login-device` uses a code on https://login.microsoft.com/device instead, for computers without a browser.
- **Client:** Microsoft Graph Command Line Tools (`14d82eec-204b-4c2f-b7e8-296a70dab67e`), Microsoft's own public client, against `login.microsoftonline.com/organizations`. No app registration of one's own is needed.
- **Permissions (delegated):** `User.Read`, `Mail.ReadWrite`, `Calendars.Read`, `Chat.Read`, `offline_access`. None of them needs admin consent according to Graph's permission reference, but a tenant can turn off user consent ("Need admin approval").
- **The refresh token** is a secure note in Bitwarden, named in `ms365_token_item:` in `~/.heimai/me.md`. It changes at every use and the script saves the new one. It lasts 90 days and can be revoked by the tenant's IT; the script then says `login` has to run again. The access token exists only in memory during a run.

## Rules

- **Never sends mail.** `draft` puts the mail in Outlook's Drafts; the person sends it themselves. The script has no `Mail.Send`.
- **Teams is read-only.** No chat messages are sent.
- **A work account belongs to the employer:** read what the person asks for, and never copy work mail or chats into a repo.

## Measured and tried

- **2026-10-30, one organization's tenant was blocked by its IT.** The client was accepted and the code was issued, but sign-in was stopped by Conditional Access, both with the code and in the browser (`access_denied`). Probably a computer managed by the organization is required. No API route works there unless their IT opens one; do not try again unless something has changed.
- The Graph calls (`me`, `mail`, `calendar`, `chats`) have not been tried against any tenant yet. Try them the first time a tenant allows the sign-in.

## Exception: Claude's Microsoft 365 connector (2026-11-04)

Where a tenant blocks the script, the person can choose an exception from the no-MCP rule (Mårten, 2026-11-04, translated: "I can live with one MCP in this case"). The script above is stopped by Conditional Access, but claude.ai's official **Microsoft 365** connector got through with the same account at the first try there. It is connected in claude.ai → Connectors.

- **Its permissions are wider than the script's**, among them sending mail and chat messages and writing the calendar. The rules above still apply: **the agent never sends** mail or chat messages and never writes in the calendar unless the person says so for that very thing. Drafts are fine.
- Every other Microsoft account goes through the script. Which account the exception covers is in the Heim's customization of this tool.
