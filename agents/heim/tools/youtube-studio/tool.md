---
tool: youtube-studio
used_by: [viska]
skills: [youtube-publish, social-report]
needs: Claude in Chrome in the person's own Chrome, logged in to a Google account with owner, manager or editor access to the client's channel; for files over 10 MB, the person's hand (one drag) or the chrome-devtools tool
version: 0.1.0
status: tried 2026-11-29 on a 20-minute film up to publishing; the Tried table says what is confirmed
---

# youtube-studio

Uploads a video to a YouTube channel and fills in everything YouTube Studio offers, in the person's own Chrome: details, subtitles, translations, thumbnails to test, end screen, cards, playlist, visibility. The package it fills in comes from [youtube-publish](../../skills/youtube-publish/SKILL.md) (`youtube/youtube.md` beside the film).

**Why this route:** Claude in Chrome works in the person's everyday Chrome, where the Google login with access to the client's channel already is, and the person sees every step (Mårten, 2026-11-29: Chrome with Claude as far as it goes). The YouTube Data API would need an OAuth client per channel and a review by Google before uploads are public; it is not worth it for a few videos a month.

**The one limit:** Claude in Chrome's `file_upload` takes at most 10 MB per call, and a film is gigabytes. The video file goes through the [chrome-devtools](../chrome-devtools/tool.md) CLI, which uploads any size in its own profile where the person has logged in once; everything else (thumbnails, SRT, texts) goes through Claude in Chrome. The person can also drag the file in themselves.

## Steps

The labels are YouTube Studio's English interface.

1. `studio.youtube.com`: check the channel name top right is the client's (a person with several channels: *Switch account*).
2. **Create › Upload videos**, the person drags the file in. The dialog opens on *Details* while the file uploads; everything can be filled in during the upload.
3. **Details:** title, description (paste the whole block), thumbnail (*Upload file*, the first variant; *Test & compare* takes all three, see 6), playlist, audience, *Show more*: paid promotion, altered content, tags, language and caption certification, recording date and location, licence, embedding, comments and their moderation, category.
4. **Video elements:** *Add subtitles* (upload the SRT, *With timing*), *Add end screen* (*Import from video* if the channel has one, otherwise *Subscribe* + *Video*: a specific video), *Add cards*.
5. **Checks:** wait for copyright and ad suitability.
6. **Visibility:** Public, or Schedule with a date and time. Publish only when the HD version is processed (the dialog says *Processing HD* until then).
7. After publishing, in the video's page in Studio:
   - **Thumbnail › Test & compare:** the three variants.
   - **Subtitles › Add language:** each language, its title and description (*Translations*), and its SRT (*Upload file, With timing*).
   - **Comments:** write the pinned comment on the watch page, then *Pin*.

## Rules learned

From the first run, 2026-11-29 (a client's channel, the person as editor):

- **The video file goes through chrome-devtools,** the rest through Claude in Chrome. `chrome-devtools upload_file` on the dialog's *Välj filer / Select files* button took a 1.5 GB file in about 10 minutes. Start it with `start --headless false --isolated false` (without `--isolated false` it ran in a temporary profile without the login), and switch to the client's channel in its account menu (*Byt konto*). Closing the dialog after the upload, while HD is still processing, is safe: the draft stays.
- **Long text by a file, not by typing.** Create a hidden `<input type=file>` on the page with JavaScript, give it the text files with `file_upload`, read them with `File.text()`, and set each field with `document.execCommand('insertText')` after selecting its content. Typing 5,000 characters is slow, and the text never passes through the chat.
- **Check focus before typing.** When a search box in Studio's editors has no focus, typed letters are keyboard shortcuts (`?` opens the shortcut list, `k` plays, `j`/`l` jump). Click the field by its reference and check `document.activeElement` first.
- **Native file pickers:** never click *Continue* or *Upload file* buttons that open the system dialog; find the hidden file input (`find` lists it after *Upload file* is chosen) and give it the file. The newest input belongs to the open dialog; an older one may belong to another feature (*Upload manual*).
- **Tags:** the channel's default tags are added on upload and count toward the 500-character limit (a tag with a space costs two extra characters). Remove the defaults that do not fit the film before adding your own.
- **Cards:** the custom message is at most 30 characters, the teaser text 30.
- **As editor,** Studio lists the editor's own Google account's playlists, not the channel's, and *Search your videos* in end screens and cards may do the same. Use *Search videos from other channels* with the video's address, and leave playlists to the owner.
- **Translations:** *Languages › Add language* opens one dialog per language with title, description, thumbnail, audio and manual subtitles. A subtitle track's *Publish* button publishes only the track; the video stays private.
- **End screen** over the end card: set each element's start in the field (`mm:ss:ff`), and the video element to the specific video, not *Best for viewer*.
- **Paste, don't type,** long text, and one screenshot per step that changes something; check the watch page at the end, not only Studio.
- **Chapters** appear only when the description's first timestamp is 0:00 and there are at least three; they may take a while after publishing.
- **The description limit is 5,000 characters;** translations run longer than Swedish (en, fi, de, es, fr came to 5,200–5,900 in full), so write the source with room to spare.

## Auth, side effects

The person's own login; no keys. Uploading creates a private draft on the channel; *Publish* and *Schedule* are pressed only under [publish-approval](../../guardrails/publish-approval.md). Translations and subtitles can be changed after publishing; the title and thumbnail too, but a changed thumbnail resets *Test & compare*.
