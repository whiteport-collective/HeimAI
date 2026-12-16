# The recording page: cameras, browser recording, Resolve scripting, publishing

Research for the recording page in Viska Studio (agents-quarters story 4.3; Sam's *Floating heads videos*). Done 2026-11-30 by a research agent for Viska, from official docs first. Every fact is as of 2026-11-30 unless dated; check before money is spent or a build depends on it.

## 1. Sony ZV-E10 (the original) as a webcam

- **USB webcam mode (UVC/UAC) without a driver**, since launch in July 2021 ([press release](https://www.the-digital-picture.com/News/Just-Announced-Sony-ZV-E10-Interchangeable-Lens-Camera-for-Vloggers-and-Video-Creators)); latest firmware 2.03, 2026-07-22 ([Sony](https://www.sony.ca/en/electronics/support/e-mount-body-zv-e-series/zv-e10/downloads)).
- **Over USB at most 1280×720, 30 fps**, MJPEG, since the port is USB 2.0 ([RedShark](https://www.redsharknews.com/the-zv-e10-sony-unveils-e-mount-vlogging-camera?hs_amp=true), [FX30 help guide](https://helpguide.sony.net/ilc/2220/v1/en/contents/TP1000888924.html)). 1080p over USB only on the ZV-E10 II and FX30.
- **Audio over USB:** sister models send 48 kHz/16-bit with the camera's mic jack included ([α7R V help guide](https://helpguide.sony.net/ilc/2230/v1/en/contents/TP1000669419.html)); for the ZV-E10 an inference, to test.
- **Imaging Edge Webcam:** 1024×576, no camera mic ([Sony FAQ](https://www.sony.co.in/electronics/support/e-mount-body-zv-e-series/zv-e10/articles/00247038)). Not used.
- **1080p through clean HDMI into a USB capture card** ([B&H](https://www.bhphotovideo.com/c/product/1738754-REG/sony_zv_e10_mirrorless_camera_and.html)), audio over HDMI.
- **Power and heat:** USB-C power or the AC-PW20AM dummy battery, *Auto Power OFF Temp: High*; about 125 min of continuous video on a battery. Start USB streaming before plugging in the cable ([Sony](https://www.sony.ca/en/electronics/support/articles/00269532)).

**Verdict:** USB works at once at 720p30 with audio; 1080p needs clean HDMI into a capture card and the dummy battery.

## 2. A Samsung phone as a webcam

- **Windows connected camera (Phone Link):** Windows 11, Android 10+, wireless, about 720p in one test, sometimes needs a manual refresh ([Microsoft](https://support.microsoft.com/en-US/Windows/Apps/PhoneLink/use-your-mobile-device-s-camera)). Not for recording quality.
- **Samsung's USB webcam mode:** Galaxy S26 (March 2026), Fold 8 / Flip 8; S25 reports conflict ([Android Central](https://www.androidcentral.com/phones/samsung-galaxy/galaxy-s26-can-now-double-as-a-webcam)). Check her model.
- **Android USB webcam (Android 14 QPR1+):** UVC, MJPEG up to 1080p, **video only, no audio**, a USB 2.0 cable on a Mac ([AOSP](https://source.android.com/docs/core/camera/webcam)). Camo on a Mac otherwise.

**Verdict:** a wired USB webcam mode if her phone has one; audio always from its own mic.

## 3. Recording in the browser

- **Camera:** ask `{width:{exact:1920}, height:{exact:1080}, frameRate:{ideal:30}}`, read `getSettings()` and tell the person when the camera gives less.
- **Audio:** `echoCancellation:false, noiseSuppression:false, autoGainControl:false` ([Chrome](https://developer.chrome.com/blog/disabling-hardware-noise-suppression/)); **headphones**, or the clip bleeds into the mic.
- **Format:** Chrome records MP4 (H.264 + AAC) since 126 ([blink-dev](https://groups.google.com/a/chromium.org/g/blink-dev/c/p1OMVj1FrMI)); WebM as fallback; check with `MediaRecorder.isTypeSupported()`. `videoBitsPerSecond` about 8–12 Mbit/s for 1080p30 (default 2.5) ([addpipe](https://blog.addpipe.com/mediarecorder-video-bitrates/)).
- **Into Resolve:** Chrome's MP4 is fragmented with duration 0, WebM support in Resolve is uncertain, browser video can be variable frame rate. **Always transcode first** to constant frame rate (`ffmpeg -i in.webm -vf fps=30 -c:v libx264 -crf 16 -c:a pcm_s16le out.mov`, or DNxHR/ProRes).
- **Syncing the pause log:** the recorder's start can lag seconds and Chrome gives no first-frame time ([W3C](https://lists.w3.org/Archives/Public/public-webrtc-logs/2024Sep/0037.html)). Log the clip's `currentTime` with `performance.now()`, a countdown, and a beep at the clip's start that the mic picks up; aligning the beep gives about one frame.
- **Background removal live:** MediaPipe Image Segmenter runs in real time but its masks are 256×256: a preview only. The cut-out is made afterwards from the raw camera.

## 4. DaVinci Resolve Studio scripting (21.x)

21.1.1 shipped 2026-10-06; from 21.1, advanced scripting needs Studio and Python 2 is gone ([Newsshooter](https://www.newsshooter.com/2026/09/07/blackmagic-design-davinci-resolve-21-1/)). Method details from a community copy of the API docs ([bmd_doc](https://wheheohu.github.io/bmd_doc/ResolveAPI/resolve_api/TimelineItem)); check against the README Resolve ships.

| Need | Scriptable | How |
|---|---|---|
| Timeline from media with in and out | yes | `MediaPool.AppendToTimeline([{mediaPoolItem, startFrame, endFrame, recordFrame, trackIndex}])`; `SetLeftOffset`, `SetRightOffset`, `SetPosition` from 21.1.2 |
| Freeze where she paused | yes from 21.1.0 | `TimelineItem.SetSpeed({"Percentage": 0.0})`; in 20.x a still exported and appended for the comment's length |
| Magic Mask | fragile | `CreateMagicMask` needs a subject point already placed, in practice a saved grade applied first; not relied on |
| Position, zoom, rotation, tilt | yes | `SetProperty`: Pan, Tilt, ZoomX/Y, RotationAngle, Pitch/Yaw, Crop, Opacity ([list](https://resolvedevdoc.readthedocs.io/en/latest/API_timeline_items.html)); 9:16 with `Timeline.SetSettings`; no keyframes found |
| Fusion and templates | yes | `ImportFusionComp`, `LoadFusionCompByName`, `InsertFusionCompositionIntoTimeline`, `DuplicateTimeline`, `CreateCompoundClip`; `AddEffect` (a blur) from 21.1.2 |
| Render with a preset | yes | `LoadRenderPreset`, `SetRenderSettings`, `AddRenderJob`, `StartRendering`, `GetRenderJobStatus` |

**Verdict:** all of it can be scripted in Resolve Studio 21.1+. Build on a template timeline with a saved Fusion comp (blurred beach, tilted picture, head layer) that the script duplicates and fills, and a head cut-out made outside Resolve (segmentation or matting to ProRes 4444 with alpha), not on scripted Magic Mask.

## 5. Publishing

| Platform | What works | Approval |
|---|---|---|
| **YouTube Shorts** | `videos.insert` with `youtube.upload`; 100 uploads a day. **Since 2026-11-02 uploads from unverified projects are no longer forced private** ([revision history](https://developers.google.com/youtube/v3/revision_history)). Vertical or square up to 3 min is filed as a Short by itself | None needed: publish the app to production unverified, click through the warning once (tokens in *Testing* expire after 7 days) |
| **Instagram Reels** | Professional account, Instagram Login with `instagram_business_content_publish`; a `REELS` container from a `video_url`, then publish; 100 posts a day ([Meta](https://developers.facebook.com/docs/instagram-platform/content-publishing/)) | Standard Access for accounts we own or manage; the client's account gets a tester role. Days |
| **Facebook Page Reels** | `video_reels` start, upload, finish with `PUBLISHED`; 3–90 s, 9:16, 1080×1920, fixed 24–60 fps, AAC 48 kHz; 30 a day per Page ([Meta](https://developers.facebook.com/docs/video-api/guides/reels-publishing/)) | Standard Access for Pages we have a role on |
| **TikTok** | Unaudited direct posting is private only, and the audit rejects "a utility tool for uploading to accounts your team manages" ([guidelines](https://developers.tiktok.com/doc/content-sharing-guidelines)). What works: `video.upload` to her TikTok drafts; she taps the notice and posts in the app (31.8+), at most 5 pending a day | `video.upload` approval, several days to two weeks; or an audited scheduler |

## The recommended first version

1. Camera: the ZV-E10 over clean HDMI into a USB capture card on the dummy battery (1080p); USB mode at 720p as the fallback.
2. The page: `getUserMedia` 1080p30, audio processing off, headphones; MP4 H.264 at about 10 Mbit/s (WebM fallback), uploaded in chunks.
3. The pause log: clip time and `performance.now()` per event, a countdown, a beep at the clip's start.
4. Conversion on the Windows computer: ffmpeg to constant frame rate with PCM audio; a segmentation pass to ProRes 4444 with alpha for the head.
5. Resolve 21.1 Studio: duplicate the 1080×1920 template timeline, `AppendToTimeline` the pieces, `SetSpeed(0)` or a still at each pause, the head on top, render with a preset.
6. Publishing: YouTube and Meta directly when she presses *Publicera*; TikTok to her drafts, and the page says so.
7. Start now, since they take longest: the TikTok `video.upload` review and tester roles for the client's accounts on the Meta app.

## To test on the real hardware

- The ZV-E10 at 1080p over HDMI and 720p over USB in Chrome and Edge on Windows and macOS; USB audio; heat and power over 60 minutes.
- Her Samsung model's USB webcam option and real resolution in Chrome.
- What `MediaRecorder` actually delivers on her computer; duration, seeking and drift over 10+ minutes.
- The sync marker's accuracy in frames through the real camera chain (capture cards add latency).
- Resolve 21.x on the editing computer: `SetSpeed(0)`, the Fusion template, the ProRes 4444 head, a render of exactly 1080×1920 under 60 s.
- A test upload to each platform from the real accounts.
