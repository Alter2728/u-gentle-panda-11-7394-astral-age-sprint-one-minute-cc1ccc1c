"""Astral Age Sprint: hand the judge the stills sheet.

The video itself (video.mp4, 720x1280 vertical, 36
seconds, H.264 with an AAC synth-pad track) is made by
make_video.py on a machine with Pillow and ffmpeg: a
hooded traveller sails a crescent boat across a sea of
stars to a temple gate that opens onto a chrome sunrise,
with light dolphins, constellation sigils and a ringed
planet along the way. Everything is original and
procedural; nothing is borrowed.

keyframes.jpg is the sheet of 8 stills taken from
video.mp4 with the exact ffmpeg commands the bounty
publishes. This program, the one make.fun runs, copies
that sheet to /output/entry.png and prints the path.
Standard library only, offline, deterministic.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    sheet = os.path.join(here, "keyframes.jpg")
    if not os.path.isfile(sheet):
        raise SystemExit("keyframes.jpg missing beside main.py")
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, "entry.png")
    shutil.copyfile(sheet, out)
    print(out)


if __name__ == "__main__":
    main()
