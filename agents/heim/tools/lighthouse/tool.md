---
name: lighthouse
tool_slug: tool-lighthouse
source: heim
owner: idun
description: Send the person a Telegram message from any agent on any computer, through the Lighthouse and the person's own agent's bot, and get their answer to a question back.
type: script
used_by: [lighthouse]
version: "2"
---

# Lighthouse

The Lighthouse is the computer that is always reachable (OpenClaw, Paperclip, the person's own agent). This tool lets any agent tell the person something about its own work on Telegram: a finished video, a question it cannot go on without, a result.

Script: `notify.py` in this folder (`agents/heim/tools/lighthouse/notify.py` under the Heim's checkout, the folder in `heim_dev:` in `~/.heimai/me.md`). Python 3, no packages.

## Call

```powershell
$n = '<heim checkout>/agents/heim/tools/lighthouse/notify.py'

# On the Lighthouse (OpenClaw is installed): no key needed
python $n --from Mimir --text "The video is ready." --link "https://drive.google.com/…"

# On any other computer: the bot token through bw.ps1 run, for this run only
$bw = '<heim checkout>/agents/heim/tools/bitwarden/bw.ps1'
& $bw run -Name '<telegram_bot_item from ~/.heimai/me.md>' -Env TELEGRAM_BOT_TOKEN -- python $n --from Mimir --text "…"

# Test the other computers' way on the Lighthouse: $env:HEIM_NOTIFY_VIA = 'bot'
```

| Option | What |
|---|---|
| `--from` | The agent writing. The message starts with a header line, `A message from Mimir on <computer>:`, and the text comes on the next line. The computer is `computer:` in `~/.heimai/me.md`, else its host name |
| `--text` | The message, in the person's language |
| `--link` | A link on its own line (the video on Drive, a pull request, a page) |
| `--file` | A file attached as a document, uncompressed |
| `--silent` | Delivered without a sound |
| `--ask` | A question: the header becomes `A message from Mimir on <computer>, reply to this message within 30 min (#a3f2):`, and the question is saved in the Heim repo. Prints the id |
| `--within` | With `--ask`: the minutes named in the header (default 30, as `wait`) |
| `--where` | With `--ask`: where the work waits if no answer comes (the handover) |
| `--dry-run` | Shows what would be sent, sends nothing, saves no question |

## The way back

```powershell
python $n --from Mimir --text "30 or 60 seconds?" --ask --where "06-sessions/<user>/mimir/…md"
#   Sent through OpenClaw (Lighthouse). Question #a3f2: wait with `notify.py wait a3f2`.

python $n wait a3f2                      # waits up to 30 minutes; the answer on stdout, exit 0
python $n wait a3f2 --minutes 0          # look once (a resumed session)
#   no answer: exit 2, a line on stderr

# The person's own agent, when the person answers question #a3f2 in Telegram:
python $n answer a3f2 --text "60 seconds" --from <own agent>   # "--to Mimir" when there is no question file
python $n questions --minutes 30                                # the questions not yet answered, newest first
```

Questions and answers are files in the Heim repo: `.heim/lighthouse/questions/<id>.md` (who asked, when, from which computer, the question) and `.heim/lighthouse/answers/<id>.md` (the answer word for word, then the question). The tool reads and writes them through a bare clone of its own in `~/.heimai/lighthouse/<repo>.git`: each write is a commit built on the remote branch and pushed straight to it, retried if someone pushed in between. No working copy is touched, so it never disturbs the own agent's clone on the Lighthouse or the person's. `wait` fetches once a minute (`--interval`). Git needs push access to the Heim repo on the computer.

The person replies in Telegram with *reply*; OpenClaw gives the own agent the quoted message as a `[Replying to …]` block, so it sees the header with `(#a3f2)` and runs `answer`. That rule is in the own agent's SOUL in OpenClaw. Reading the bot's updates here instead would compete with OpenClaw's polling, which is why the answer goes through git.

## Setup per computer

`~/.heimai/me.md` holds who to send to, so no agent needs to know it:

```
telegram_chat: <the person's Telegram chat id>
telegram_bot_item: <the Bitwarden item with the bot token>   # only for computers other than the Lighthouse
lighthouse_repo: <git url of the Heim repo>                  # for --ask, wait, answer, questions
computer: <a name the person knows this computer by>         # in the header; else the host name
```

`TELEGRAM_CHAT` and `LIGHTHOUSE_REPO` in the environment override them.

## How it chooses

1. `openclaw` on the PATH: `openclaw message send --channel telegram`, on the bot's channel. OpenClaw holds the bot token in its own store.
   `HEIM_NOTIFY_VIA=bot` skips it, to test the other computers' way on the Lighthouse.
2. Otherwise Telegram's Bot API over HTTPS with the same bot, the token from `TELEGRAM_BOT_TOKEN`. Sending does not disturb OpenClaw, which reads the bot's updates; only sending happens here.

The token is never printed, not even in an error (the API's URL holds it).

## Next (not built)

Each agent its own chat: a Telegram group with one forum topic per agent, posted to with `--thread-id` (OpenClaw supports it), or a bot of its own per agent once the person has created them in BotFather.

## History

Built 2026-11-18 (Mårten, translated: "all agents should be able to communicate with the Lighthouse … In the first step everything may go through the bot"). First message sent from the Lighthouse through OpenClaw the same day, and a second through the Bot API with the token from Bitwarden.

Version 2, the same day, built on the branch `open-glass/quarters`: the way back (`--ask`, `wait`, `answer`, `questions`). the person asked, translated: "can we build it so I can answer back to the agent that asked the question?" Tested against a scratch repo, then live: Idun asked #5325 from the Lighthouse, the person replied in Telegram, the own agent routed the answer two minutes later and `wait` printed it. Brought onto main 2026-12-15 (HEI-24), with the paths of decision 61 (`~/.heimai/`) and the header and commit lines in English (they were Swedish on the branch).
