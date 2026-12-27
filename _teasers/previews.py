#!/usr/bin/env python3
"""Turn teasers into the light files that the site shows. Needs Pillow.

Usage: python3 _teasers/previews.py assets/img/publication_preview/NAME.png ...   (or .jpg, .gif, .webp)

A still picture becomes NAME.webp in its own size. A moving one becomes three files:

  NAME.webp        its own size and timing, for phones and for the enlarged view (a WebP is kept as it is)
  NAME_small.webp  480 px wide, for the list on wider screens, where the teasers are 150 px wide
  NAME_still.webp  its first picture, which stands in until the moving one comes near the screen

Write preview={NAME.webp} in the .bib file. The page takes a teaser for a moving one when NAME_small.webp exists.
"""

import sys
from pathlib import Path

from PIL import Image, ImageSequence

SMALL, STILL = 480, 640  # px


def opaque(picture):
    """The picture without its alpha channel, unless something in it is transparent."""
    picture = picture.convert("RGBA")
    return picture if picture.getextrema()[3][0] < 255 else picture.convert("RGB")


def at_width(picture, width):
    if picture.width <= width:
        return picture
    return picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)


def read(source):
    """The different pictures of a moving teaser, and how many milliseconds each one stays."""
    pictures, times, last = [], [], None
    with Image.open(source) as movie:
        for frame in ImageSequence.Iterator(movie):
            picture = opaque(frame)  # reads the frame, and only then is its duration known
            time, data = frame.info.get("duration", 100), picture.tobytes()
            if data == last:
                times[-1] += time
            else:
                pictures.append(picture)
                times.append(time)
                last = data
    return pictures, times


def save_moving(pictures, times, target, quality):
    pictures[0].save(
        target,
        save_all=True,
        append_images=pictures[1:],
        duration=times,
        loop=0,
        quality=quality,
        allow_mixed=True,
        minimize_size=True,
        method=6,
    )


def convert(source):
    source, made = Path(source), []
    large, small, still = (source.with_name(source.stem + end) for end in (".webp", "_small.webp", "_still.webp"))
    with Image.open(source) as picture:
        moving = getattr(picture, "n_frames", 1) > 1
        if not moving:
            if source == large:
                sys.exit(f"{source} is a still WebP: nothing to do")
            opaque(picture).save(large, quality=85, method=6)
            made = [large]
    if moving:
        pictures, times = read(source)
        if source != large:
            save_moving(pictures, times, large, quality=80)
            made.append(large)
        save_moving([at_width(p, SMALL) for p in pictures], times, small, quality=70)
        at_width(pictures[0], STILL).save(still, quality=75, method=6)
        made += [small, still]
    print(source, f"{source.stat().st_size / 1e6:.2f} MB ->", ", ".join(f"{f.name} {f.stat().st_size / 1e6:.2f} MB" for f in made))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for name in sys.argv[1:]:
        convert(name)
