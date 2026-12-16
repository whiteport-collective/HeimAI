"""Panasonic's own distortion correction from the RW2 file, so our RAW developments get the same geometry as the
camera's JPEG. LibRaw (rawpy) ignores it, and Lensfun has no profiles for the LUMIX S lenses.

The camera writes the correction in tag 0x0119 of the RW2 file's IFD0: 16 signed words (int16). The formula was
worked out by LightCraft (github.com/storytold/lightcraft, PR 262, tried on 13 camera bodies) and NegPy (PR 1311):
    on when (w7 & 0x0F) == 1
    rho = distance from the image centre / w12   (w12 = half the active area's diagonal)
    r_out = rho * (1 + k2*rho^2 + k4*rho^4 + k6*rho^6) / z,  k2 = w8/32768, k4 = w4/32768, k6 = w11/32768, z = 1 + w5/32768
Each output pixel is fetched from the source radius, looked up in a table of the monotonic function. The correction is
radial around the centre, and so the same after the image is turned 90 degrees.

Checked against the camera's embedded JPEG (ORB points and a similarity fit), five photos at 18 and 29 mm: without the
correction 1.3 to 2.2 px median error and the edges would not pair; with it under 1 px over the whole image. The map
is cached per lens setting; the remap itself takes a few hundredths of a second on the processor.

    python panasonic_lens.py <file.RW2>     prints the correction words, or that there is none
"""
import struct
import sys
from functools import lru_cache


def words(path):
    """The 16 words of tag 0x0119, or None (not an RW2, or the tag is missing)."""
    try:
        with open(path, "rb") as f:
            b = f.read(400000)
        if b[:2] != b"II":
            return None
        off = struct.unpack_from("<I", b, 4)[0]
        for i in range(struct.unpack_from("<H", b, off)[0]):
            tag, typ, cnt, val = struct.unpack_from("<HHII", b, off + 2 + 12 * i)
            if tag == 0x119 and cnt >= 32:
                return struct.unpack_from("<16h", b, val)
    except (OSError, struct.error):
        return None
    return None


@lru_cache(maxsize=16)
def maps(w, width, height):
    """Coordinate maps (x, y) for cv2.remap, or None when the camera did not correct the image."""
    import numpy as np
    if not w or (w[7] & 0x0F) != 1 or not w[12]:
        return None
    k2, k4, k6, z = w[8] / 32768, w[4] / 32768, w[11] / 32768, 1 + w[5] / 32768
    if not 0.75 < z < 1.25:
        return None
    rho = np.linspace(0, 1.6, 8000)
    r_out = rho * (1 + k2 * rho ** 2 + k4 * rho ** 4 + k6 * rho ** 6) / z
    if np.any(np.diff(r_out) <= 0):                        # a curve that folds back: do not trust it
        return None
    cx, cy = (width - 1) / 2, (height - 1) / 2
    half = np.hypot(width / 2, height / 2)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    R = np.hypot(dx, dy) / half
    s = (np.interp(R, r_out, rho) / np.maximum(R, 1e-6)).astype(np.float32)
    s[R < 1e-6] = z
    return cx + dx * s, cy + dy * s


def correct(img, path):
    """The image (H x W x 3, uint8 or uint16) with the camera's distortion correction, and whether it was applied."""
    m = maps(words(path), img.shape[1], img.shape[0])
    if m is None:
        return img, False
    import cv2
    return cv2.remap(img, m[0], m[1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), True


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if len(sys.argv) == 2 else 2)
    w = words(sys.argv[1])
    print(f"correction words: {list(w)}" if w else "no Panasonic distortion correction in this file")
