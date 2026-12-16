"""Which H.264 encoder and decoder this computer has: Intel Quick Sync, Apple VideoToolbox, or the processor.

HEIM_NO_HW=1 forces the processor (for a comparison, or when a driver misbehaves).
"""
import functools, os, subprocess, sys

MAC, WIN = sys.platform == "darwin", sys.platform == "win32"


@functools.cache
def _works(enc: str) -> bool:
    """Encodes one black frame with the encoder; True when it runs on this computer."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1", "-frames:v", "1",
                        "-c:v", enc, "-f", "null", "-"], capture_output=True)
    return r.returncode == 0


def hw_h264():
    if os.environ.get("HEIM_NO_HW"):
        return None
    return "h264_videotoolbox" if MAC and _works("h264_videotoolbox") else "h264_qsv" if _works("h264_qsv") else None


def h264(q=18):
    """H.264 flags for ffmpeg; q as libx264's crf (18 near lossless, 23 good, 26 for review)."""
    enc = hw_h264()
    if enc == "h264_videotoolbox":
        return ["-c:v", enc, "-q:v", str(max(1, min(100, round(100 - (q - 10) * 3)))), "-allow_sw", "1", "-pix_fmt", "yuv420p"]
    if enc == "h264_qsv":
        return ["-c:v", enc, "-global_quality", str(q), "-preset", "slower"]
    return ["-c:v", "libx264", "-preset", "medium", "-crf", str(q), "-pix_fmt", "yuv420p"]


def hw_decode():
    """Decodes the source on the graphics chip and hands the frames to the processor for crop and colour."""
    if os.environ.get("HEIM_NO_HW"):
        return []
    return ["-hwaccel", "videotoolbox"] if MAC else ["-hwaccel", "d3d11va"] if WIN and hw_h264() == "h264_qsv" else []


def pix_fmt():
    """Quick Sync encodes nv12; the others yuv420p."""
    return "nv12" if hw_h264() == "h264_qsv" else "yuv420p"
