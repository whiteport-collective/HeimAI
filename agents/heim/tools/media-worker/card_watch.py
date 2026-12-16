"""The card watcher: when a memory card or a camera with DCIM is connected, everything on it is copied into the
active project's inbox, checked against the card. The card is never touched.

    python card_watch.py --inbox "<media>/projects/<project>/inbox" --person <person>     # watches until stopped
    python card_watch.py --once [--inbox ... --person ...]                                 # the cards in now, then stops
    python card_watch.py --list                                                            # which cards are in now

Without --inbox and --person, the settings come from ~/.heimai/media.json on this computer:
    {"person": "<person>", "inbox": "<media>/projects/<project>/inbox"}
Change project by changing the line. Everything lands in <inbox>/<person>/, and Viska sorts it from there
(media-ingest). The copy goes through media-copy: checked with sha256, nothing overwritten, the card only read.
Each copy is logged in ~/.heimai/card_watch.log, and the computer shows a notice when it is done.
Exit codes: 0 done, 2 no settings or bad arguments; with --once, media-copy's code for the last card.
"""
import argparse, datetime as dt, json, string, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEDIA_COPY = HERE.parent / "media-copy" / "media_copy.py"
CONFIG = Path.home() / ".heimai" / "media.json"
LOG = Path.home() / ".heimai" / "card_watch.log"
MAC, WIN = sys.platform == "darwin", sys.platform == "win32"


def cards():
    """Drives with DCIM at the root (a card in a reader, or a camera in storage mode): D: to Z: on Windows,
    /Volumes/* on a Mac, /media/<user>/* on Linux. Sony puts video in PRIVATE/M4ROOT beside DCIM; media-copy finds it."""
    if WIN:
        roots = [Path(f"{l}:/") for l in string.ascii_uppercase[3:]]
    elif MAC:
        roots = sorted(Path("/Volumes").glob("*"))
    else:
        roots = sorted(Path("/media").glob("*/*"))
    found = []
    for root in roots:
        try:
            if (root / "DCIM").is_dir() or (root / "PRIVATE" / "M4ROOT").is_dir():
                found.append(root)
        except OSError:
            pass
    return found


def notify(title, text):
    if MAC:
        q = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
        subprocess.Popen(["osascript", "-e", f'display notification "{q(text)}" with title "{q(title)}"'])
    elif WIN:
        q = lambda s: s.replace("'", "''")
        ps = ("Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
              "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true; "
              f"$n.ShowBalloonTip(10000, '{q(title)}', '{q(text)}', 'Info'); Start-Sleep 11; $n.Dispose()")
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])


def log(text):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {text}\n")
    print(text, flush=True)


def copy(card: Path, inbox: Path, person: str):
    dest = inbox / person
    log(f"Card {card} found, copying to {dest}")
    r = subprocess.run([sys.executable, str(MEDIA_COPY), "copy", str(card), str(dest), "--yes"],
                       capture_output=True, text=True, encoding="utf-8")
    log(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-300:])
    if r.returncode == 0:
        notify("The card is copied", f"Everything from {card} is in the inbox. Format the card in the camera once the drive has synced.")
    elif r.returncode == 2:
        notify("The card is copied, with collisions", "Some files collided and were not copied. Do not format the card; Viska will look at it.")
    else:
        notify("The copy stopped", f"Something went wrong. Do not format the card. See {LOG}.")
    return r.returncode


def settings(a):
    if a.inbox and a.person:
        return Path(a.inbox), a.person
    if not CONFIG.exists():
        print(f"No --inbox and --person, and no {CONFIG}. Write it as "
              '{"person": "<person>", "inbox": "<media>/projects/<project>/inbox"}')
        sys.exit(2)
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    return Path(a.inbox or cfg["inbox"]), a.person or cfg["person"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inbox", help="the project's inbox in the media folder")
    ap.add_argument("--person", help="whose card it is; the folder under the inbox")
    ap.add_argument("--once", action="store_true", help="copy the cards in now, then stop")
    ap.add_argument("--list", action="store_true", help="only list the cards in now")
    ap.add_argument("--every", type=int, default=10, help="seconds between looks")
    a = ap.parse_args()
    if a.list:
        for c in cards():
            print(c)
        return 0
    inbox, person = settings(a)
    seen = set() if a.once else set(cards())   # cards already in at start are not copied on their own
    code = 0
    while True:
        now = set(cards())
        for card in sorted(now) if a.once else sorted(now - seen):
            code = copy(card, inbox, person)
        seen = now
        if a.once:
            return code
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
