---
tool: cloud-storage
used_by: [idun, saga, freya, mimir, viska]
skills: [media-ingest]
needs: Python 3.9+ (standard library only)
version: 0.1.0
---

# cloud-storage

Large files live in cloud storage, and the ones used often are kept on the computer ([decision 28](../../../../../../00-decisions.md)). This tool lets an agent see what is kept locally before it opens, plays or copies a large file, so the network is not loaded by surprise. One backend per provider and system; the per-computer file says which one this person has.

## Backends

| Provider | System | See what is local | Keep local |
|---|---|---|---|
| Google Drive for desktop | Windows, macOS | `gdrive.py` (below) | Windows: `shell-menu.ps1` (below) clicks Explorer's Offline access > Available offline or Online only. Drive has no command of its own for it, and Google's Workspace CLI (`gwscli`) reaches only the Drive API, not the computer's copy |
| OneDrive, Dropbox | Windows | `attrib <path>` (P = kept, U = online only) | `attrib +P -U <path>`; free with `attrib -P +U <path>` |
| iCloud Drive | macOS | `brctl status` | `brctl download <path>` |
| Any, as a fallback | any | rclone | `rclone copy` into a local folder |

Only the Google Drive backend is written and tested (2026-11-11). The rows below it are what each system is known to offer, not yet tried here and still to be written as scripts.

## Google Drive: `gdrive.py`

```bash
python agents/heim/tools/cloud-storage/gdrive.py pinned
python agents/heim/tools/cloud-storage/gdrive.py status "G:\My Drive\Photos\IMG_0001.jpg"
python agents/heim/tools/cloud-storage/gdrive.py accounts
```

- **pinned** lists the folders made available offline, with their Explorer paths. Folders on shared drives the account no longer has mounted are shown as such.
- **status** gives each path one word: `offline` (kept, never evicted), `cached` (a copy is on the computer now and may be evicted), `online only` (opening it downloads it), `not offline` (a folder that is not kept), or `not found in Drive`.

It reads Drive for desktop's own metadata database (`%LOCALAPPDATA%\Google\DriveFS\<account>\metadata_sqlite_db`, on macOS under `~/Library/Application Support/Google/DriveFS/`) read-only, and writes nothing. It takes about three seconds on a large Drive.

**Why not Drive's own MCP server:** Drive for desktop ships `dfd_mcp_server.exe`, but Google keeps it switched off for most accounts (`enable_mcp_ipc_server: false` in Drive's feature config), it has no tool for offline access, and Heim runs no MCP servers in sessions.

## Google Drive on Windows: keep or free a folder, `shell-menu.ps1`

```powershell
powershell -NoProfile -STA -ExecutionPolicy Bypass -File agents/heim/tools/cloud-storage/shell-menu.ps1 -Path "G:\Shared drives\Team\Old events" -Item "Online only"
powershell -NoProfile -STA -ExecutionPolicy Bypass -File agents/heim/tools/cloud-storage/shell-menu.ps1 -Path "G:\My Drive\Thumbnails" -Item "Available offline"
powershell -NoProfile -STA -ExecutionPolicy Bypass -File agents/heim/tools/cloud-storage/shell-menu.ps1 -Path "G:\My Drive\Thumbnails" -List
```

It finds the entry in the path's Explorer context menu, submenus included, and invokes it as a right-click would (Mårten, 2026-12-08, when C: ran full: "Google Drive has a CLI, look closer"; there is none for this). `-List` prints the whole menu, with `(checked)` on the state the item has now, which is how to verify: Drive applies the change at once, while `gdrive.py`'s database catches up only later. The entry's text follows Windows's display language (`Online only`, `Available offline` in English). Never free a folder an agent or app is reading; a file freed is still there and is downloaded when opened. Tried 2026-12-08: 18 offline folders set to Online only.

**Undocumented:** the database is Drive's internal format and can change with an update. If the script fails after a Drive update, it says so; check the keys `pinned`, `explicitly-pinned-folder`, `content-entry` and `td-active` in the `item_properties` table first.

## What a session keeps on the computer: `offline.py` (HEI-52)

Mårten, 2026-12-08, translated: "What do you think of an agent writing in its session file whether it needs files checked out? Then we can keep track of which are needed"; "Small files from Drive can be downloaded and cached when they are needed, but for video editing it is better to set them offline" (C: had run full with 22 GB kept offline for no running work). The rule is in the [session lines](../../templates/handover/session-lines.md) and the [handover skill](../../skills/handover/SKILL.md); this is the how.

A session whose work is heavy (video, a batch, a render) lists the cloud folders it keeps on the computer under `offline:` in its session file, one per line:

```yaml
offline:
  - G:\My Drive\Clients\Acme\Video
```

Small files are never listed; Drive fetches them when they are opened.

```bash
python agents/heim/tools/cloud-storage/offline.py need <session file> <folder> [...]
python agents/heim/tools/cloud-storage/offline.py release <session file> [--yes]
python agents/heim/tools/cloud-storage/offline.py round [--yes]
python agents/heim/tools/cloud-storage/offline.py list
```

- **need** (on taking heavy work): says each folder's state with `gdrive.py`, makes the ones not offline available offline with `shell-menu.ps1`, and writes them under `offline:`. On macOS, where Drive has no command either, it names the folder to set in Finder and lists it.
- **release** (at the wrap, before `handover.py new --from`): frees each listed folder that no other active session lists, or lies under or over one that does, and takes it off the list; without `--yes` it only prints. The handover tool drops `offline:` from the handover and says which folders were still listed. The agent also removes the temporary folders it made (scratch copies, work folders, exports already moved).
- **round** (the Lighthouse's round, [paperclip](../paperclip/tool.md)): frees every offline folder no active session lists, except the Heim's keep list; without `--yes` it prints only. **The keep list** is `offline_keep:` in the floor plan, a short list of small, often-read folders (thumbnails); it is read from `.heimai/heimai.yaml` or `heim.yaml`.
- **An active session** is a `*-active.md` file with `status: active`, found under the Heim's folder (or each `--sessions` folder). One untouched for three days is a session that died and holds nothing, so a crash does not keep 20 GB offline for ever.
- **list** shows what each active session lists, the keep list and what the round would free.

Tests: `python -m unittest discover -s agents/heim/tools/cloud-storage`. Windows is the only place the freeing is tried (the menu script, 2026-12-08); the parts that decide what to free are tested on any system.
