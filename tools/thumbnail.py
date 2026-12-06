#!/usr/bin/env python3
"""Makes the thumbnail of a talk from one of its slides.

    python3 tools/thumbnail.py talks/2025-higgs-2025.pdf 5

renders page 5 into assets/img/talks/2025-higgs-2025.webp and records the page
in data/talks.json. Run tools/build.py afterwards. Needs pdftoppm (poppler)
and Pillow.
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make(pdf, page):
    base = os.path.splitext(os.path.basename(pdf))[0]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-scale-to-x", "960", "-scale-to-y", "-1",
                        "-png", "-singlefile", os.path.join(ROOT, pdf), os.path.join(tmp, "p")],
                       check=True, stderr=subprocess.DEVNULL)
        im = Image.open(os.path.join(tmp, "p.png")).convert("RGB")
    rel = f"assets/img/talks/{base}.webp"
    im.save(os.path.join(ROOT, rel), "WEBP", quality=78, method=6)
    path = os.path.join(ROOT, "data", "talks.json")
    talks = json.load(open(path, encoding="utf-8"))
    for t in talks:
        if t.get("file") == pdf:
            t["thumb"], t["thumb_page"] = rel, page
            t["thumb_w"], t["thumb_h"] = im.size
            break
    else:
        sys.exit(f"{pdf} is not listed in data/talks.json")
    json.dump(talks, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return rel


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(make(sys.argv[1], int(sys.argv[2])))
