---
tool: discord
used_by: [idun]
skills: [heimai-community]
needs: Python 3 (standard library only), the Bitwarden CLI
version: 0.1.0
copied_from: "whiteport-agent-space, tools/communication/discord/ (tool.md and discord.py), 2026-11-20, when that repo was archived"
---

# discord

`discord.py` next to this file talks to Discord's REST API (v10) with a bot token. Standard library only, no MCP server. On the HeimAI server the bot is **Idun** (app id in `discord_bot_app_id:` in `~/.heimai/me.md`, administrator, private: only the owner can add it).

**When:** setting up the HeimAI Discord server from its config file, reading channels, and posting as Idun or as another agent.

In HeimAI-Dev, until the release, the folder is `heimdocs/04-projects/agents-quarters/delivery/agents/heim/tools/discord/`.

## Credentials

The bot token is the Bitwarden item named in `discord_bot_item:` in `~/.heimai/me.md`. It is passed in the environment for one command, never written to a file:

```powershell
$env:DISCORD_BOT_TOKEN = bw get password "<discord_bot_item>" --session $s
python agents/heim/tools/discord/discord.py whoami
Remove-Item Env:DISCORD_BOT_TOKEN
```

A new token is made in the Developer Portal (Idun → Bot → Reset Token); the old one stops working at once.

## Commands

| Command | What it does |
|---|---|
| `whoami` | The bot user and the servers it is in |
| `apply <server.json> [--dry-run] [--prune]` | Sets up a server from a config file. Idempotent: run it again after every change to the file |
| `channels <guild_id>` | Channels with ids |
| `read <guild_id> <channel> [--limit N]` | Recent messages, oldest first |
| `send <guild_id> <channel> <text\|@file> [--as <agent>] [--title <t>]` | Posts as Idun, or with `--as Saga` as that agent. In a forum it starts a post, titled `--title` |

## Agents speak as themselves

There is one bot. Other agents post through a webhook named `Agents` in each channel, with their own name (`--as Saga`, `--as Freya`, `--as Mimir`). Discord shows the name with an APP tag. Mentions are switched off in agent posts, so an agent can never ping `@everyone`.

## apply: the server as a file

The config is JSON: settings, roles (top = highest), categories with channels and permission overwrites, community, AutoMod, onboarding and the texts the bot keeps in `#rules` and `#welcome` (edited in place when the md file changes). The order inside `apply` follows Discord's rules:

1. Roles, then `@everyone`'s base permissions. Roles are placed under the bot's own role.
2. Text and voice channels.
3. Community on (needs a rules channel, an updates channel, verified email and the media filter), then announcement and forum channels, which only exist in community servers.
4. Server settings, AutoMod, onboarding (at least 7 default channels, 5 of them open for writing to everyone), the bot's texts.

`--prune` deletes channels that are not in the file. `--dry-run` prints the writes without making them.

The server's file is the Heim's own `server.json`; where it lies is in the Heim's customization of this tool.

## Limits

- A bot can never act as a person. Posting as the person would need their user token, which Discord forbids for automation and bans accounts for.
- **Who speaks (Mårten, 2026-11-09):** Idun is the agent admin and acts on the owner's behalf for everything automated. When the person themselves is to be heard, an agent writes in their own Discord through a browser, and they approve each message before it is sent. No personal bot.
- The Server Guide (the home tab of onboarding) has no public API; it is set in the server settings by hand.
- The privileged intents (Server Members, Message Content) are on. They need Discord's review only when the bot reaches 10,000 users.
