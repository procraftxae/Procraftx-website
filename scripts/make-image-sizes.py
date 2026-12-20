"""Make phone-sized copies of the large photos. Run after adding or replacing one:

    python scripts/make-image-sizes.py   (needs Pillow)

It records a fingerprint of each source photo. The build only uses the small
copies while that fingerprint still matches, so a replaced photo can never be
shown to phones in its old version; it just falls back to the full size.
"""
import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
MIN_SOURCE_WIDTH = 1100
WIDTHS = (800, 1080)

manifest = {}
for jpg in sorted((ROOT / "assets" / "images").glob("*.jpg")):
    webp = jpg.with_suffix(".webp")
    if not webp.exists():
        continue
    with Image.open(jpg) as im:
        full_w, full_h = im.size
        if full_w < MIN_SOURCE_WIDTH:
            continue
        full_size = webp.stat().st_size
        widths = []
        for w in WIDTHS:
            out = jpg.with_name(f"{jpg.stem}-{w}w.webp")
            small = im.convert("RGB").resize((w, round(full_h * w / full_w)), Image.LANCZOS)
            small.save(out, "WEBP", quality=80, method=6)
            # keep a copy only if it actually saves bytes
            if out.stat().st_size < full_size:
                widths.append(w)
            else:
                out.unlink()
    manifest[jpg.relative_to(ROOT).as_posix()] = {
        "sha1": hashlib.sha1(jpg.read_bytes()).hexdigest(),
        "full": full_w,
        "widths": widths,
    }

target = ROOT / "scripts" / "image-sizes.json"
target.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
print(f"{len(manifest)} photos listed in {target.name}")
