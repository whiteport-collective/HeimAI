---
checked: 2026-11-20
review_by: 2027-05-20
---

# Resolve's scripting API: notes

What the [resolve](../tool.md) scripts rely on, and what was learned using the API, by the version it was tested in. The API's own documentation is `$RESOLVE_SCRIPT_API/README.txt` on the computer, with `CHANGELOG.md` and the type file `DaVinciResolveScript.pyi` beside it: read it before a call is used the first time, and write here what works. Background and sources: [from-brief-to-film](../../../agents/viska/research/from-brief-to-film.md).

## Install

- **Studio or free:** the scripting API from outside Resolve needs **DaVinci Resolve Studio** from 21.1; in the free version no Python script runs, not even from the Workspace menu, and `scriptapp("Resolve")` returns nothing. The badge at the bottom left says "DaVinci Resolve Studio 21" or only "DaVinci Resolve 21".
- **Download** from Blackmagic's support page (choose *DaVinci Resolve Studio* for Windows or Mac). The person downloads it in their browser and types their own details there; an agent never fills in a person's name, address or phone on a download form.
- About 10 GB zipped for Windows and as much unpacked: reckon on 21 GB free. The installer is signed by Blackmagic Design Pty Ltd (`Get-AuthenticodeSignature` on Windows). It needs an administrator; a silent install (`/i /q /noreboot`) stops without the approval, so the person runs it. Studio does not install over the free version of the same version: uninstall the free one first (projects stay).
- **The licence** is the person's or the organization's own: the key lives in Bitwarden, never in a file. A Studio key covers two computers; move it with *Help > Deactivate License* on the one that leaves.
- **Resolve's built-in MCP server** (File > Setup AI Assistants) is not used: Heim runs no MCP servers in a session, and the Python API reaches the same.

## Environment

Resolve must be running, and *Preferences > System > General > External scripting using* set to **Local** (a new Studio install has it). `common.resolve_env()` sets the rest:

| | Windows | Mac |
|---|---|---|
| `RESOLVE_SCRIPT_API` | `%PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting` | `/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting` |
| `RESOLVE_SCRIPT_LIB` | `C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll` | `/Applications/DaVinci Resolve/DaVinci Resolve.app/Contents/Libraries/Fusion/fusionscript.so` |
| `PYTHONPATH` | add `$RESOLVE_SCRIPT_API\Modules` | add `$RESOLVE_SCRIPT_API/Modules` |

Resolve also ships its own Python (`ResolvePython.exe` on Windows) where `import DaVinciResolveScript` works without the variables, but without pip.

```python
import DaVinciResolveScript as dvr
resolve = dvr.scriptapp("Resolve")
pm = resolve.GetProjectManager()
project = pm.LoadProject("<project>") or pm.CreateProject("<project>")
mp = project.GetMediaPool()
mp.SetCurrentFolder(mp.AddSubFolder(mp.GetRootFolder(), "<recording>"))
mp.ImportMedia(["<path>", ...])
mp.ImportTimelineFromFile("<file>.fcpxml", {"timelineName": "<name>", "importSourceClips": True})
pm.ExportProject("<project>", "<path>/<project>.drp")
```

- **Use the dictionary forms;** the calls with several signatures are deprecated: `AppendToTimeline([{...}])`, `SetProperties({...})`, `SetMetadata({...})`, `ImportMedia([...])`. `common.set_props` uses `SetProperties` and falls back to `SetProperty`.
- **Resolve opens in the Project Manager**, so the person sees nothing of the film. Open the project and timeline by script (`LoadProject`, `SetCurrentTimeline`, `OpenPage("edit")`, playhead at the start), bring the window forward, and say which timeline is open.

## Without Studio: the free version

The agent prepares files the person opens: a timeline as FCP 7 XML (`timeline_xml.py`) or EDL (*File > Import > Timeline*; the media are found where they lie), a LUT (`.cube`) in Resolve's LUT folder, a project as `.drp` (*File > Import Project*). The timeline refers to files by absolute path under the client's drive; on another computer *Path Mapping* in the project settings translates the root.

## Calls in 21.1

From Blackmagic's own files (21.1.1, read 2026-10-25); what was tried says so.

| Call | What |
|---|---|
| `TimelineItem.AddTransition({...})` | A transition at a clip's start or end. **Tried (21.1.2):** it is created (`"alignment": "left"`, `"duration": 15` gives 15 frames; `"center"` on speed-changed clips gives 2), but Resolve does not extend the next clip under it, so the picture dips to black. For a real dissolve: every other clip on track 2 with `d` frames of overlap and `SetFades({"FadeIn": d, "FadeOut": d})`. Removed with `Timeline.DeleteClips([...])` |
| `TimelineItem.SetSpeed({...})` | A fixed speed in percent, with pitch correction; 0 freezes. Speed curves still cannot be made |
| `TimelineItem.SetFades({...})` | Fade in and out in frames, picture and sound |
| `MediaPoolItem.TranscribeAudio(...)`, `GetTranscription()` | Transcript with time per word and speaker; compare with [transcribe](../../transcribe/tool.md) before trusting it in a smaller language |
| `Timeline.CreateSubtitlesFromAudio({...})` | Subtitles from the sound; the animated caption templates cannot be applied from a script |
| `Timeline.NormalizeAudioLevel(items, {...})` | Level towards a LUFS target; not tried |
| `CreateMulticamClip`, `PerformMulticamSmartSwitch`, `Timeline.AutoAlignClips` | Multicam and angle choice by who speaks |
| `Timeline.InsertFusionTitleIntoTimeline(name)` | A Text+ title at the playhead, with the default length the API cannot shorten; set text with `GetFusionCompByIndex(1)` and `SetInput("StyledText", ...)`. Use a short alpha `.mov` for text of an exact length until that works |
| `Project.GenerateSpeech({...})` | Speech from text, at most 350 characters a call; for animatics only |
| `AnalyzeForIntellisearch`, `DetectSceneCuts`, `CreateMagicMask`, `TimelineItem.Stabilize()` | Search by content, split at cuts, masks, stabilization. `Stabilize()` takes only part of the shake on handheld clips; pick the calmest stretch, or use `steady.py` |

**Still not from a script:** keyframes on the Edit page's properties, speed curves, audio automation, the animated caption templates, the Audio Assistant, Music Editor and Remixer. Keyframes and speed changes come in through FCPXML or Fusion, or are rendered with ffmpeg.

## Timelines, layers and archives

- **A timeline is a clip in the media pool** (`GetClipProperty("Type") == "Timeline"`) and can be laid in another timeline with `AppendToTimeline([{"mediaPoolItem": tl_clip, "startFrame": a, "endFrame": b}])`: nested pieces with the right offset (`GetLeftOffset()`). This is how the clean layer cuts filler from the raw layer (21.1.1).
- **`endFrame` is exclusive** in `AppendToTimeline`: `b - 1` makes every piece a frame short and leaves a black frame.
- **Set the frame rate first:** the project's `timelineFrameRate` before the first timeline, or lengths come out wrong. A timeline with its own rate and size in a project with another: right after `CreateEmptyTimeline`, before anything is added, `SetSetting` with `useCustomSettings` `1`, `timelineFrameRate`, `timelineResolutionWidth` and `Height` (21.1.2).
- **A nested timeline is cropped** to the outer timeline's size before Pan applies, so an upright version with a framing cannot be nested: it is built from the raw clip with the same pieces and LUTs.
- **Pan is not in pixels of the scaled image.** A landscape 4K clip in a 1080x1920 timeline with `scaleToCrop` fills the height and becomes 3413 px wide; a shift of x px is `x * 1080 / 3413`. For a framing round `cx` (0 to 1): `Pan = -(cx - 0.5) * 1080`, at most `(1 - 1080/3413) / 2 * 1080` (21.1.1).
- `TimelineItem` has no `GetMediaType`; take the video pieces with `GetItemListInTrack("video", 1)`.
- `Timeline.Export(file, resolve.EXPORT_DRT)` writes a `.drt` holding the timeline and its nested timelines, not the media.
- **25p in a 30p timeline** repeats every sixth frame (a judder in a gliding shot); `SetProperty("RetimeProcess", resolve.RETIME_OPTICAL_FLOW)` and `SetProperty("MotionEstimation", resolve.MOTION_EST_ENHANCED_BETTER)` smooth it. `AppendToTimeline` rounds lengths down there: lay each clip where the previous ends.
- **Stills** (PNG) get Resolve's default length of five seconds regardless of `endFrame`; make graphics of an exact length a short ProRes 4444 clip with alpha (`ffmpeg -loop 1 -framerate <fps> -i x.png -frames:v N -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`).
- **Blend modes** from a script work: `SetProperty("CompositeMode", resolve.COMPOSITE_SCREEN)`. Light, glitter and haze rendered on black go on their own tracks in Screen.
- **Change the picture, keep the sound:** the same clip twice in `AppendToTimeline`, the picture to a frame (`mediaType: 1`, `recordFrame`) and the whole sound (`mediaType: 2`) from the timeline's start.
- **Fading out a film in layers:** `SetFades` on each layer turns people see-through before black; lay a black plate with alpha 0 to 1 on top instead.
- Portrait clips with rotation in their metadata (3840x2160, `rotation=-90`) read correctly as 2160x3840.

## FCPXML

- Resolve 21 imports `fcpxml version="1.9"` (tested) and 1.10; the `.fcpxmld` bundle is reported not to import; 1.11 is untested. Write 1.9.
- **`importSourceClips: True` is required;** with False the pieces are Media Offline and the render red.
- **Times are rational:** `443/25s`, 29.97 as `30000/1001`; never `25.0`, which Resolve reads as one frame.
- `adjust-transform` with `keyframeAnimation` on `position` becomes real keyframes (Pan); the value is percent of the image's height.
- A `transition` (Cross Dissolve) imports as an object of its own on the track: filter it out (`GetMediaPoolItem()` is `None`) before setting LUTs on the clips.
- A clip not already in the media pool becomes a compound clip on import, and `MediaPoolItem.ReplaceClip` fails on it.

## Colour and LUTs

- `SetLUT(node, path)` takes only LUTs inside Resolve's own LUT folder, by a path relative to it with forward slashes; `RefreshLUTList()` after copying. LUTs a script put there are not inside a `.drp`: on another computer, make them again with the same script and set them again, or the frame shows the LUT's name.
- `TimelineItem.SetCDL({...})` works on stills.
- **The Photo page:** a photo album is a kind of timeline, but the API sees only a `Photo Album` item in the media pool: it cannot create albums, add images or grade them. Grades on album stills apply at the source and are shared between albums. Stars are `MediaPoolItem.SetMetadata({"Rating": "1".."5"})`; the API reaches only the stars, not favourite, reject or colour labels. RAW stills from some cameras show on the Photo page but turn black on an ordinary timeline.

## Rendering

```python
project.SetCurrentRenderFormatAndCodec("mp4", "H264")
project.SetRenderSettings({"SelectAllFrames": True, "TargetDir": "<folder>", "CustomName": "<name>",
                           "FormatWidth": 1080, "FormatHeight": 1920})
job = project.AddRenderJob(); project.StartRendering([job])
while project.IsRenderingInProgress(): time.sleep(1)
project.GetRenderJobStatus(job)   # JobStatus, TimeTakenToRenderInMs
```

- A timeline with sound only does not render (`AddRenderJob` returns nothing): put a picture on V1.
- A render can end on a black frame; trim with `-t <length - 0.08>`.
- Resolve remembers a media file's old length when a file with the same name is replaced, and the render fails where the timeline wants more frames. Give every new music, speech or graphics file a new name.
- `Project.ExportCurrentFrameAsStill` drops frames when the playhead moves quickly; render stills and make a contact sheet of the files.
- Rendering and a cloud drive's cache need room on the system disk; under about a gigabyte free the render hangs at 0 %. Resolve's cache can live on another disk (the machine's settings).

## Pitfalls

- **Media Offline although the files exist** and Resolve says Online: Resolve lost its handle on the disk (unplugged and replugged while running). Check `GetClipProperty("File Path")` and the LUTs, then `SaveProject`, `CloseProject`, `LoadProject` and choose the timeline again.
- **A Windows project opened on a Mac:** neither the paths nor the LUTs follow. Relink with `MediaPoolItem.ReplaceClip(<new path>)`.
- After a crash Resolve can start with the Software Update dialog, which blocks `LoadProject` until it is closed.
- An import fails while Resolve renders; a job hung on a full disk needs a restart.
- **Heavy playback of 4K originals:** ask the person for *Playback > Timeline Proxy Resolution > Quarter* or *Render Cache > Smart*; it lowers only the viewer, not the render. Proxies (`proxies.py`) help more.
- **Too little graphics memory** (an integrated chip with many videos open in a browser): black thumbnails and viewers, `CL_OUT_OF_RESOURCES` in `ResolveDebug.txt`. Close the pages that play video, save, `resolve.Quit()`, check no old Resolve process is left, start again.
- Screenshots: the system's screenshot tool may not see Resolve's interface (drawn by the graphics card); ffmpeg's `ddagrab` on Windows does.

## Open questions

- Importing a ProRes 4444 overlay from [hyperframes](../../hyperframes/tool.md) on V2 is expected to keep its alpha (clip attributes, Alpha Mode: Straight); not yet tried.
- `NormalizeAudioLevel`, `GetTranscription` in smaller languages, FCPXML 1.11 and OTIO with transitions and speed: not yet tried.
