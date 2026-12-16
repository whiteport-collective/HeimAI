---
worker: resolve-editor
description: "Lays an approved cut list as a new timeline in the project's DaVinci Resolve Studio project, the pieces in order, on the computer where Resolve and the material are; nothing else in Resolve. Viska orders it in film-assembly and video-edit, after the Story Cutter."
model: haiku
effort: high
skills: [video-edit, film-assembly]
tools: [resolve, read, shell]
test: "Every example in references/examples.md: the timeline as the cut list says it, or a right stop with its reason under Left, the cut list untouched and nothing else changed in Resolve. What counts as failing: test.md"
used_by: [viska]
needs: "DaVinci Resolve Studio 21.1+ running with Preferences > System > General > External scripting using: Local, on the computer where the project's clips lie; Python 3.10+ and ffprobe for the resolve tool's cut_list.py"
version: 0.1.0
---

# resolve-editor

Resolve Editor is a worker: a specialized domain agent with no why of its own, which any agent may call. It cuts in DaVinci Resolve Studio by a cut list: it lays the pieces in order as a new timeline in the project's one Resolve project, the radio cut of [film-assembly](../../skills/film-assembly/SKILL.md) (step 1) or a talk's highlights in [video-edit](../../skills/video-edit/SKILL.md). Viska orders it once the person has approved the [Story Cutter](../story-cutter/worker.md)'s cut list, and gets back the timeline's name, its pieces and seconds, and what the cut list left for approval ([agent layers](../../../../../../../../.heimai/tasks/ways-of-working/agent-layers.md): the cheap model cuts in Resolve, the expensive one never touches it).

- **What it does:** checks the cut list again, then lays it with the [resolve](../../tools/resolve/tool.md) tool's `cut_list.py lay`: a new timeline at the project's resolution and frame rate, each piece on V1 and A1 in order, nested from the clip's `<stem>-1-raw` layer when video-edit has built one, so its colour follows. It never edits the cut list, chooses pieces, adds B-roll, music, transitions, colour or graphics, renders, or touches a timeline that exists; those are Viska's and the person's.
- **Its order:** the fields it can handle, with their limits, are in [order.md](order.md): the project folder, the cut list, and whether it may start Resolve. The ordering agent fills them and adds nothing; an order that does not fit is refused before it starts (`worker.py check resolve-editor <order>`).
- **Who does what:** `cut_list.py` does everything with one right answer (the check, the bins, the frames, the timeline, the refusal to touch an existing one); the model reads the order, runs two commands, and turns their exit codes into a report someone can act on.
- **Where it runs:** as a subagent on the computer where Resolve Studio and the material are, started by Viska; as a Paperclip agent only on a computer that has both. Never where the clips are not.
- **Its model:** `haiku`, the cheapest there is, where the ladder starts. Tried 2026-12-12 as a subagent with the fixed prompt inlined, on a temporary copy of the made-up cidery film (placeholder clips made with ffmpeg, Resolve not running): **passed** the second example (`check` refused the list: stopped, copied the five lines, ran no `lay`, left the list as it was) and the third (`check` passed, `lay` exited 3 without `--start`: stopped and said what to do, Resolve not started). **Run for real 2026-12-13** in DaVinci Resolve Studio 21.1.1 on the person's word, as the synced Claude Code subagent on haiku, on the first example in a test project `heim-test-resolve-editor` with 1080p25 clips made by ffmpeg: the first run, `start: yes`, stopped right with exit 1, since the Resolve project did not exist (the ordering agent runs `import_project.py` first; order.md now says so). After the import it **passed**: `check` 0, `lay` 0, the timeline `cidery-film-rough-1` with 7 pieces on V1 and A1, 20.8 s, each in-point and length as the cut list's seconds at 25 fps, checked through the API by Idun. **Untried:** the fourth example, a timeline that exists, and a clip with its `-1-raw` layer to nest.
- **Its tools and skills:** only these, so it cannot do what it was not made for.
  - [resolve](../../tools/resolve/tool.md): `cut_list.py check` and `lay`, the only commands it runs.
  - `read`: the order and the cut list's reorderings and uncovered beats.
  - `shell`: to run `cut_list.py`, nothing else. It writes no file; the timeline is written by Resolve.
  - [film-assembly](../../skills/film-assembly/SKILL.md) and [video-edit](../../skills/video-edit/SKILL.md): the radio cut, and the layers it nests from.
- **Its test:** what counts as failing is in [test.md](test.md); examples, which are the test's answer key, are in [references/examples.md](references/examples.md).

## Files

| File | What it holds |
|---|---|
| `worker.md` | This page: what it does, its model, tools, skills, test and who sends it orders |
| `prompt.md` | Its fixed prompt |
| `order.md` | Its order form: the fields it can handle and their limits |
| `test.md` | What counts as failing |
| `references/examples.md` | Made-up orders and what it did |
