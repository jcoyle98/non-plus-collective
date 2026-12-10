#!/usr/bin/env python3
"""Make the image sets for the flicker draft (templates/draft-flicker.html).

Every photo from the image gallery (tools/source/gallery/, credits in its
credits.json) plus the photos in EXTRAS, each in two sizes:

    static/images/flicker/l/NNN.jpg   1400 px on the long side, for big screens
    static/images/flicker/s/NNN.jpg    800 px, for phones

and static/flicker-images.js, the list the page cycles through, with each
image's credit. Requires Pillow. Run from the repo root:

    python3 tools/flicker.py
"""

import json
import shutil
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "tools" / "source" / "gallery"
OUT = ROOT / "static" / "images" / "flicker"
SIZES = {"l": (1400, 72), "s": (800, 65)}   # folder: (long side in px, JPEG quality)

# Photos in this repo that aren't in the gallery: (file, credit line)
EXTRAS = [
    ("static/images/720823156_18561111739067497_8469273870620942780_n.jpg", "Open-pit mine. Source and licence not recorded."),
    ("static/images/834437431_18596077765064071_3630667906937843086_n.jpg", "Refinery. Source and licence not recorded."),
]
# Plates of Roman stage masks from Francesco de' Ficoroni's book (Rome: Antonio de' Rossi, 1736), in tools/source/ficoroni/
FICORONI = "Roman stage mask. Francesco de' Ficoroni, printed in Rome by Antonio de' Rossi, 1736. Public domain"
EXTRAS += [(str(p.relative_to(ROOT)), FICORONI) for p in sorted((ROOT / "tools" / "source" / "ficoroni").glob("*.jpg"))]
# The scanned plates have an engraved frame, paper margins and dark scan edges, which the full-screen
# backgrounds would show as lines along the screen's edges: each is cut to just inside its frame
# (left, top, right, bottom, in px of the original scan; 30 px inside the rule, to allow for skew).
CROPS = {
    "ficoroni_01_scan250.jpg": (209, 190, 1191, 1518),
    "ficoroni_02_scan260.jpg": (152, 204, 1112, 1643),
    "ficoroni_03_scan278.jpg": (145, 196, 1106, 1626),
    "ficoroni_04_scan288.jpg": (174, 203, 1133, 1663),
    "ficoroni_05_scan290.jpg": (144, 212, 1114, 1674),
    "ficoroni_06_scan292.jpg": (98, 195, 1077, 1651),
    "ficoroni_07_scan296.jpg": (174, 187, 1130, 1636),
    "ficoroni_08_scan322.jpg": (109, 261, 1123, 1621),
    "ficoroni_09_scan340.jpg": (149, 195, 1119, 1642),
    "ficoroni_10_scan342.jpg": (156, 199, 1130, 1665),
    "ficoroni_11_scan344.jpg": (179, 196, 1120, 1616),
    "ficoroni_12_scan346.jpg": (108, 268, 1080, 1708),
    "ficoroni_13_scan356.jpg": (144, 217, 1106, 1660),
    "ficoroni_14_scan360.jpg": (35, 188, 1150, 1567),
    "ficoroni_15_scan376.jpg": (130, 204, 1066, 1634),
    "ficoroni_16_scan378.jpg": (171, 206, 1109, 1634),
    "ficoroni_17_scan402.jpg": (129, 249, 1139, 1675),
}


def credit(img):
    licence = img["licence"]
    by = f"{img['artist']}, {licence}" if img.get("artist") else licence
    return f"{img['title']}. {by}"


def main():
    catalog = json.loads((GALLERY / "credits.json").read_text(encoding="utf-8"))
    photos = [(GALLERY / img["file"], credit(img), img.get("source", "")) for img in catalog["images"]]
    photos += [(ROOT / f, text, "") for f, text in EXTRAS]

    if OUT.exists():
        shutil.rmtree(OUT)
    for folder in SIZES:
        (OUT / folder).mkdir(parents=True)

    entries = []
    for n, (path, text, source) in enumerate(photos, 1):
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        if path.name in CROPS:
            im = im.crop(CROPS[path.name])
        name = f"{n:03d}.jpg"
        for folder, (long_side, quality) in SIZES.items():
            copy = im.copy()
            copy.thumbnail((long_side, long_side), Image.LANCZOS)
            copy.save(OUT / folder / name, "JPEG", quality=quality, optimize=True, progressive=True)
        entries.append({"f": name, "credit": text, "source": source})

    js = ("// Made by tools/flicker.py: the photos the flicker draft cycles through, with their credits.\n"
          f"window.FLICKER_IMAGES = {json.dumps(entries, ensure_ascii=False, indent=0)};\n")
    (ROOT / "static" / "flicker-images.js").write_text(js, encoding="utf-8")
    print(f"{len(entries)} photos into {OUT.relative_to(ROOT)}/{{{','.join(SIZES)}}}")


if __name__ == "__main__":
    main()
