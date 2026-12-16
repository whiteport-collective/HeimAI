---
tool: chrome-devtools
used_by: [viska]
skills: [social-publish, social-report]
needs: Node 20+ and the chrome-devtools CLI (npm i -g chrome-devtools-mcp), Google Chrome; Windows and Mac
version: 0.1.0
copied_from: "northwind-kommunikation, agents/northwind/tools/chrome-devtools.md, and whiteport-agent-space, tools/dev/chrome-devtools/tool.md (2026-11-20), merged: the visible start, the upload route and the input lessons from the first; the wider command set and the recovery steps from the second"
---

# chrome-devtools

Drives a Chrome from the terminal with Google's `chrome-devtools` CLI (the npm package `chrome-devtools-mcp`, Apache-2.0): open pages, read a text snapshot of the page, click, type, press keys, upload files of any size, take screenshots, read the console and network, emulate a phone. Heim uses it as a **CLI, not an MCP server**: the same commands work for Claude, Copilot and Codex, and nothing is added to the session. It is the transport for [linkedin-browser](../linkedin-browser/tool.md) and [meta-business-suite](../meta-business-suite/tool.md).

**When:** publishing and statistics exports in social media, and any web task that needs a real logged-in browser. **Not for** checking a page against its spec ([browser-check](../browser-check/tool.md)), or for looking at the agent's own web work in the editor ([vscode-browser](../vscode-browser/tool.md)).

**Why this route for publishing:** it is the one route where films upload. `upload_file` takes a path with no size limit; Claude in Chrome refuses files over 10 MB per call (a reel is 10 to 40 MB) and works only in Claude; vscode-browser has no upload.

## Set up, once per computer

```bash
npm i -g chrome-devtools-mcp        # gives the command chrome-devtools
```

The tool's Chrome has its own profile, `~/.cache/chrome-devtools-mcp/chrome-profile/`, separate from the person's everyday Chrome. **The person logs in themselves** the first time (Meta Business Suite, LinkedIn, TikTok Studio) in the visible window; the login then stays in the profile. The agent never types a password or a code.

## Start, visibly

```bash
chrome-devtools start --headless false --usageStatistics false --performanceCrux false
```

The default is invisible (`--headless true`). For anything in the person's accounts, start with `--headless false` so the person sees every step; `chrome-devtools stop` first if it already runs invisibly. `--usageStatistics false` turns off Google's usage statistics and `--performanceCrux false` the calls to CrUX. Otherwise the background server starts by itself on the first command; do not run `start`, `status` or `stop` before every call. Saving files outside the temp folder needs `start --allowUnrestrictedPaths=true`.

## Commands

```bash
chrome-devtools new_page "https://example.com"          # opens and selects the page
chrome-devtools list_pages                              # pages and their numbers
chrome-devtools select_page 2                           # only select_page and close_page take a page number
chrome-devtools navigate_page --url "https://example.com"
chrome-devtools take_snapshot --filePath <file.txt>     # text tree with a uid per element; large, so save it and search it
chrome-devtools click "<uid>" [--includeSnapshot true]
chrome-devtools type_text "text"                        # types into the focused element: click its uid first; for contenteditable boxes
chrome-devtools fill "<uid>" "text"                     # ordinary inputs, text areas and selects only
chrome-devtools wait_for "text" [--timeout 10000]       # wait for a text to appear (an upload's preview, a confirmation)
chrome-devtools press_key "Control+A"                   # Mac: Meta+A
chrome-devtools upload_file "<uid>" "<path>"            # a file input, or the button that opens the file chooser
chrome-devtools take_screenshot [--fullPage true] --filePath <file.png>
chrome-devtools emulate --viewport "390x844"
chrome-devtools list_network_requests
chrome-devtools get_network_request --reqid 34 --requestFilePath <file.txt>
chrome-devtools close_page 2
```

Every command except `select_page` and `close_page` acts on the selected page; there is no page argument. `--output-format=json` gives JSON, and `--help` works on every command (`chrome-devtools <command> --help`).

**From version 1.13 the page is named in the command** (checked 2026-11-21, `chrome-devtools --version` 1.13.0): the page's number from `list_pages` comes first, `navigate_page 3 --url "…"`, `take_screenshot 3 --filePath <file.png>`, `list_console_messages 3`, `get_console_message 3 <msgid>`, `emulate 3 --viewport "1440x900x1"`, and `evaluate_script "<function>" --pageId 3`. Without it the command stops with *Not enough non-option arguments*. Run `--help` on a command before its first use.

## Rules learned

- **A new snapshot before every click.** A uid is valid only until the page redraws.
- **Text:** click the box, then `type_text`, never `fill`, in contenteditable boxes; `fill` breaks their rendering. A field that already has a value: click, `Control+A`, type. (Older notes write `type_text <uid> <text>`; the current CLI takes the text only, checked with `--help` 2026-11-20.)
- **Dates:** click the field, then the day in the calendar. Typing a date does nothing.
- **Times:** click, `Control+A`, type; otherwise the digits are added after the old ones.
- **Check with the eye:** a screenshot after every step that changes something, never only the command's answer or an HTTP status.

## Errors

**"The browser is already running for …chrome-profile".** The tool's Chrome is still alive but the connection broke, and the profile is locked, often by its helper processes (crashpad, gpu, renderer). Kill only the processes whose command line contains `chrome-profile`, never `chrome.exe` by name (the person's own Chrome runs dozens of them), then call `list_pages`: Chrome restarts with the same profile and the logins survive.

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*chrome-profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
```

```bash
pkill -f chrome-profile      # Mac
```

**No browser tools in the session** does not mean there is no browser. Try the CLI before saying a restart is needed: `chrome-devtools status` ("daemon is not running" is fine), then `chrome-devtools list_pages`, which starts it.

**Not logged in:** say so in one line ("Log in to LinkedIn in the window") and wait.

## Auth, side effects, safe to retry

Auth is the person's own login in the tool's profile; no keys. Reading commands (`list_pages`, `take_snapshot`, `take_screenshot`, `list_*`) are safe to repeat. Clicks, typing and uploads act on live pages as the person; in social media the last button is pressed only under [publish-approval](../../guardrails/publish-approval.md). Opening pages may set cookies in the tool's profile.

## Tried on

Windows: uploads and scheduling on LinkedIn and in Meta Business Suite, and statistics exports from both. `--help` checked 2026-11-20. Mac: not tried; the first time, write here what differed.
