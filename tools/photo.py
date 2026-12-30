#!/usr/bin/env python3
"""The photo of /about/ (row PF-35): `python3 tools/photo.py <file>` writes design/about/pedro.jpg and pedro-phone.jpg from it.

The whole picture, never cut: only its size changes. The files carry no data of the camera (an original can hold the
place where it was taken). Needs Pillow; the build does not, it copies the two files as they are.
"""
import io
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "design" / "about"
FILES = (("pedro.jpg", (1280, 1800), 85),         # twice the column of the desktop, twice the height of the bio
         ("pedro-phone.jpg", (780, 1600), 70))    # twice the text of a phone


def main(source):
    from PIL import Image, ImageCms, ImageOps
    with Image.open(source) as opened:
        photo = ImageOps.exif_transpose(opened)
        if photo.mode not in ("L", "LA", "P", "RGB", "RGBA", "CMYK"):   # Pillow turns 16 bits a pixel white
            sys.exit(f"{source}: mode {photo.mode}; save it with 8 bits a channel first")
        grey, profile = photo.mode in ("L", "LA"), opened.info.get("icc_profile")
        photo = photo.convert({"LA": "L", "P": "RGB", "RGBA": "RGB"}.get(photo.mode, photo.mode))
        if profile:   # its tones as sRGB: the files carry no profile
            photo = ImageCms.profileToProfile(photo, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile("sRGB"), outputMode="RGB")
        photo = photo.convert("L" if grey else "RGB")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, box, quality in FILES:
        small = photo.copy()
        small.thumbnail(box, Image.Resampling.LANCZOS)   # never larger than the source
        small.info.clear()
        small.save(OUT / name, quality=quality, optimize=True, progressive=True)
        print(f"{name}: {small.width} x {small.height}, {(OUT / name).stat().st_size // 1000} kB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
