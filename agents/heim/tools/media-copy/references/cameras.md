---
checked: 2026-11-01
review_by: 2027-11-01
---

# Cameras: where the settings are, and what a card looks like

What `media_copy.py check` asks the person to set, and where it is in the camera's menu. From the cameras' manuals, read 2026-11-01. Add a camera here the first time Viska meets it, after reading its manual.

## What matters, in order

1. **The clock and the time zone.** Viska sorts by time against the programme, and compares cameras on a shared moment. Set every camera against the phone's clock the same morning, with the time zone on.
2. **Photographer and copyright** (`Artist`, `Copyright`), so the right name follows the files. If they are wrong, the originals stay as they are; the right name is written into the exports.
3. **White balance on Auto** unless locked on purpose. RAW can be corrected; a JPEG has the colour baked in.
4. **Video in 10 bits** where the camera offers it, for grading.
5. **The project cannot be written in the camera.** Viska finds the project by the date: every project folder starts with the shoot's date.

## Panasonic Lumix S9

- **Settings → Copyright Information:** *Artist* (the photographer's name) and *Copyright Holder*, both on.
- **Clock Set** and **Time Zone** in the same menu.
- **Folder/File Settings → File Name Setting** can replace the file name's three digits with your own characters (capitals, digits, underscore), for example `ABC`.
- The card: photos and video both under `DCIM/`. The camera writes its lens correction into the RW2 file, which [photo-develop](../../photo-develop/tool.md) applies.

## Sony ZV-E10

- **MENU → Copyright Info:** *Write Copyright Info* on, *Set Photographer* and *Set Copyright*. Only a to z, digits and signs, at most 46: write names without accents. Applies to stills only; video gets the photographer from the folder `<person>-<camera>/`.
- **File/Folder Settings → File Name** replaces `DSC` with three characters of your own.
- The card: photos (ARW and JPG) in `DCIM/`, video in `PRIVATE/M4ROOT/CLIP/` (`C0001.MP4` with an XML beside it). `media_copy.py` takes the originals and skips the camera's thumbnails (`THMBNL/`) and proxy clips (`SUB/`). Sony's file names restart (`C0001`, `DSC00001`) and are unique only per camera, which the folder per person and camera handles.

## Phones

- No serial number in the files; a phone is told apart by model and by who handed in the material.
- Prefer RAW or ProRAW (DNG) for photos that will be developed; HEIC and JPEG are already developed and tolerate less correction.

## Cards on Windows and Mac

A card is a drive with `DCIM/` (or Sony's `PRIVATE/M4ROOT/`) at its root: a card in a card reader, or the camera in USB storage mode (*PC (Storage)*). On Windows it is a drive letter (`E:/`), on a Mac `/Volumes/<card name>`. The card is read, never written, and formatted in the camera only after the copy shows and checks on the client's drive.
