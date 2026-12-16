---
tool: gmail
source: heim
owner: idun
used_by: [the person's own mail agent]
skills: [mail-round, process-watch, email-triage]
tools: [keys]
needs: Python 3.8+ (standard library only), the Bitwarden CLI through bitwarden/bw.ps1, Windows Credential Manager or a Mac's Keychain (the keys tool) for rounds with nobody at the computer
version: 0.2.0
---

# gmail

`gmail.py` next to this file reads Gmail and Google Calendar straight from Google's APIs, with no server in between. It replaces the Supabase function `tool-gmail` (Agents Quarters story 2.3), which stopped when the project was paused on 2026-11-21. The script lies in this folder of the synced Heim capabilities.

**When:** the person's mail round and process watch, and whenever an agent needs to search or read the person's mail or calendar. Which agent runs the rounds and where the watch scripts and the draft sender live is set in the Heim's customization of this tool.

## Commands

```
python gmail.py status                          where the login comes from, and the account
python gmail.py search "<gmail query>" [--max 20]
python gmail.py count "<gmail query>"            a true count, paged through
python gmail.py read <message id>
python gmail.py attachment <message id> <attachment id> --out <file>
python gmail.py modify <message id> [--add LABEL …] [--remove LABEL …]
python gmail.py calendar [--days 7]
python gmail.py store                           save the login from the environment in Credential Manager
python gmail.py auth                            a new refresh token through a local sign-in
```

As a module: `search(query, max_results)`, `ids(query)`, `count(query)`, `read(id)`, `attachment(id, attachment_id)` (bytes), `modify(id, add, remove)`, `events(days)`, `profile()`. `call(action, **kw)` answers exactly like the old `tool-gmail` (`search` → `{"messages": […]}`, `read` → `{"message": {…}}`, `download-attachment` → `{"data_base64": …}`), so a script that used it swaps only its transport. There is no cache, so `cache-stats` and `sync` are no longer needed.

A message summary has `id`, `thread_id`, `date` (the Date header, RFC 2822), `from`, `to`, `cc`, `subject`, `snippet`, `labels`, `list_unsubscribe` and `list_unsubscribe_post` (the mail's own unsubscribe headers, empty when it has none; the ravens' [e-mail round](../../../../../../ravens/email-round.md) unsubscribes only through them) and `internal_date` (unix seconds). `read` adds `body` (HTML when the mail has any, else plain text), `body_text` and `attachments` (`id`, `filename`, `mime_type`, `size`).

## The login

The OAuth client and a refresh token for the person's account (`gmail_account:` in `~/.heimai/me.md`), with the scopes `gmail.modify` and `calendar`. They live in Bitwarden:

| What | Bitwarden item |
|---|---|
| Client id (username) and client secret (password) | the item in `gmail_client_item:` in `~/.heimai/me.md` |
| Refresh token (field `refresh_token`) | the item in `gmail_token_item:` in `~/.heimai/me.md` |

The script reads the login, in order, from:

1. **The environment**, as `bw.ps1 run` gives it, for a person or an agent at the computer:

   ```powershell
   $bw = '<heim>/heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/bitwarden/bw.ps1'   # <heim> is heim_dev: in ~/.heimai/me.md
   & $bw run -Name '<gmail_token_item>#refresh_token;<gmail_client_item>' -Env 'GMAIL_REFRESH_TOKEN;GMAIL_CLIENT_SECRET' -UserEnv ';GMAIL_CLIENT_ID' -- python gmail.py status
   ```

2. **The device's own store**, `heim/gmail`: Windows Credential Manager (a generic credential) or, on a Mac, the login Keychain through the [keys tool](../keys/tool.md), for the rounds at 07 and 13, which run with nobody at the computer and cannot open the vault. It is encrypted with the Windows user's key (DPAPI) and kept on this computer only. On a Mac the same JSON lies in the Keychain; lighthouse-mac's `mac/ivonne-keys.zsh` (the Lighthouse project) puts it there with one unlock, after trying the vault's Google clients and tokens against Google. `store`, run once through the same `bw.ps1 run`, writes it after checking that the login works. Nothing is written to a file, and no secret is printed.

## Renewal

A Google refresh token lasts until it is revoked, or until it has not been used for six months. When Google refuses it, the script says `invalid_grant` and `gmail.py auth` signs in again: it opens Google's consent page in the browser on this computer, catches the answer on `127.0.0.1`, and saves the new token in Credential Manager. Then the new token is put into the Bitwarden item too. Not yet tried: it needs the OAuth client to allow a loopback redirect, which a Desktop client does and a Web client only does if `http://127.0.0.1` is listed.

## Limits

- The rounds read only: no replies, no labels, no read or unread (`mail-round.md`, Limits). `modify` exists for when the person decides otherwise.
- Gmail answers a rate limit with 429; the script backs off and tries again up to four times.
- Tested 2026-11-21 against the owner's account: search (41 messages in a day), read with a PDF attachment, the attachment's bytes, `call()`'s answers, and the calendar (18 events in a week); `watch.py status` and `pending` ran on it.
