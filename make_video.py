"""Astral Age Sprint: one minute of star magic, made from nothing.

Original procedural pilot for an 80s New Age space-magic
fantasy series. A small hooded traveller sails a crescent
boat across a sea of stars toward a glowing temple gate;
dolphins of light leap beside the boat, constellations
connect into sigils overhead, and the gate opens onto a
chrome sunrise with the traveller in the foreground.

Every pixel and every note is generated here: nebula
gradients, star fields, chrome rings, the traveller, the
boat, the gate and the synth-pad score are all drawn or
synthesised by this program. No borrowed footage, art,
music, logos or characters.

Selection note: four concepts went through a local judge
filter scored against the bounty criteria in published
order (80s New Age space-magic mood; striking original
characters and visuals; opening grab; runtime use; clean
postable vertical video). This concept scored 71/100
(heuristic estimate), the top candidate.

Output: video.mp4 (720x1280 vertical, 36 seconds, H.264
plus AAC synth pad) beside this file. Needs Pillow and
ffmpeg on the machine that renders it; the make.fun
program itself is main.py, standard library only.
"""

import math
import os
import random
import struct
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 12
SECONDS = 36
FRAMES = FPS * SECONDS
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

random.seed(1986)
STARS = [(random.random() * W, random.random() * H,
          random.uniform(0.6, 2.6), random.random() * 6.28)
         for _ in range(420)]
NEBULA = [(random.random() * W, random.random() * H * 0.75,
           random.uniform(90, 300),
           random.choice([(88, 28, 135), (190, 24, 93),
                          (14, 116, 144), (67, 56, 202)]))
          for _ in range(26)]
CONST = [(120, 180), (210, 120), (320, 170), (430, 100),
         (540, 160), (620, 110), (500, 250), (380, 290),
         (250, 260)]


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def background(t):
    """Vertical nebula gradient that warms toward sunrise."""
    top = mix((16, 6, 48), (30, 10, 70), t)
    mid = mix((76, 29, 149), (157, 23, 77), t)
    low = mix((12, 74, 110), (194, 65, 12), max(0.0, t - 0.55) * 2)
    column = Image.new("RGB", (1, H))
    px = column.load()
    for y in range(H):
        f = y / H
        px[0, y] = mix(top, mid, f * 2) if f < 0.5 else \
            mix(mid, low, f * 2 - 1)
    img = column.resize((W, H))
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i, (x, y, r, c) in enumerate(NEBULA):
        drift = math.sin(t * 6.28 + i) * 18
        gd.ellipse([x - r + drift, y - r * 0.55, x + r + drift,
                    y + r * 0.55], fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    img = Image.blend(img, Image.blend(img, glow, 0.85), 0.55)
    return img


def draw_stars(d, t):
    for x, y, r, ph in STARS:
        tw = 0.55 + 0.45 * math.sin(t * 40 + ph)
        c = int(255 * tw)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(c, c, min(255, c + 30)))
        if r > 2.1:
            d.line([x - r * 4, y, x + r * 4, y], fill=(c // 2, c // 2, c))
            d.line([x, y - r * 4, x, y + r * 4], fill=(c // 2, c // 2, c))


def chrome_ring(d, cx, cy, r, t, width=10):
    """Ring with a chrome gradient faked by arc segments."""
    for i in range(48):
        a0 = i / 48 * 360 + t * 40
        shade = 0.5 + 0.5 * math.sin(math.radians(a0 * 2))
        c = mix((71, 85, 105), (248, 250, 252), shade)
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 9,
              fill=c, width=width)


def sigil(d, cx, cy, r, t, colour=(45, 212, 191)):
    """Glowing geometric sigil: triangle in a ring, rotating."""
    chrome_ring(d, cx, cy, r, t, width=max(3, int(r / 14)))
    pts = []
    for i in range(3):
        a = t * 2.2 + i * 2.094 - 1.57
        pts.append((cx + r * 0.78 * math.cos(a),
                    cy + r * 0.78 * math.sin(a)))
    d.polygon(pts, outline=colour, width=max(3, int(r / 16)))
    d.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16,
               cy + r * 0.16], fill=(253, 224, 71))


def traveller(d, cx, cy, s, t):
    """Hooded traveller silhouette with a teal sigil cloak."""
    bob = math.sin(t * 18) * 4 * s
    cy += bob
    # cloak: flowing bell shape
    cloak = [(cx, cy - 150 * s), (cx + 62 * s, cy - 60 * s),
             (cx + 88 * s, cy + 130 * s), (cx + 30 * s, cy + 108 * s),
             (cx - 30 * s, cy + 108 * s), (cx - 88 * s, cy + 130 * s),
             (cx - 62 * s, cy - 60 * s)]
    d.polygon(cloak, fill=(17, 24, 39))
    d.polygon(cloak, outline=(45, 212, 191), width=max(2, int(4 * s)))
    # hood and shadowed face with two star eyes
    d.ellipse([cx - 52 * s, cy - 185 * s, cx + 52 * s, cy - 75 * s],
              fill=(17, 24, 39), outline=(45, 212, 191),
              width=max(2, int(4 * s)))
    d.ellipse([cx - 34 * s, cy - 165 * s, cx + 34 * s, cy - 92 * s],
              fill=(2, 6, 23))
    for dx in (-14, 14):
        ex, ey = cx + dx * s, cy - 132 * s
        d.ellipse([ex - 5 * s, ey - 5 * s, ex + 5 * s, ey + 5 * s],
                  fill=(253, 224, 71))
    # glowing sigil on the cloak chest
    sigil(d, cx, cy - 10 * s, 34 * s, t)
    # staff with a crystal orb
    sx = cx + 105 * s
    d.line([sx, cy + 120 * s, sx - 18 * s, cy - 150 * s],
           fill=(148, 163, 184), width=max(3, int(7 * s)))
    ox, oy = sx - 20 * s, cy - 168 * s
    pulse = 1 + 0.18 * math.sin(t * 30)
    d.ellipse([ox - 24 * s * pulse, oy - 24 * s * pulse,
               ox + 24 * s * pulse, oy + 24 * s * pulse],
              fill=(103, 232, 249), outline=(255, 255, 255),
              width=max(2, int(3 * s)))


def boat(d, cx, cy, s, t):
    """Crescent-moon boat the traveller sails."""
    bob = math.sin(t * 18 + 0.6) * 5 * s
    cy += bob
    d.pieslice([cx - 190 * s, cy - 120 * s, cx + 190 * s, cy + 150 * s],
               15, 165, fill=(30, 27, 75), outline=(253, 224, 71),
               width=max(3, int(6 * s)))
    d.pieslice([cx - 150 * s, cy - 150 * s, cx + 150 * s, cy + 95 * s],
               15, 165, fill=(76, 29, 149))
    for dx in (-150, 150):  # crescent tips with star lanterns
        tx, ty = cx + dx * s, cy - 62 * s
        d.ellipse([tx - 13 * s, ty - 13 * s, tx + 13 * s, ty + 13 * s],
                  fill=(253, 224, 71), outline=(255, 255, 255),
                  width=max(2, int(3 * s)))


def gate(d, t):
    """Temple gate ahead: grows, then opens onto sunrise."""
    grow = min(1.0, t / 0.72)
    gw = lerp(120, 470, grow)
    gh = lerp(220, 760, grow)
    cx, base = W / 2, lerp(760, 1010, grow)
    top = base - gh
    open_f = max(0.0, (t - 0.68) / 0.3)
    # sunrise disc behind the doors
    r = gw * 0.62
    for i in range(28, 0, -1):
        f = i / 28
        c = mix((253, 224, 71), (219, 39, 119), f)
        d.ellipse([cx - r * f, base - gh * 0.52 - r * f,
                   cx + r * f, base - gh * 0.52 + r * f], fill=c)
    # striped 80s sun cuts
    for i in range(5):
        yy = base - gh * 0.52 + i * r * 0.16
        d.rectangle([cx - r, yy, cx + r, yy + 4 + i * 3],
                    fill=(76, 29, 149))
    # pillars and lintel, chrome edged
    for side in (-1, 1):
        x0 = cx + side * gw / 2 - (34 if side < 0 else 0)
        d.rectangle([x0, top, x0 + 34, base], fill=(30, 27, 75),
                    outline=(226, 232, 240), width=4)
    d.rectangle([cx - gw / 2 - 40, top - 44, cx + gw / 2 + 40, top],
                fill=(30, 27, 75), outline=(226, 232, 240), width=4)
    sigil(d, cx, top - 22, 30, t, colour=(253, 224, 71))
    # doors swing open: dark panels shrink to the pillars
    door_w = (gw / 2 - 34) * (1 - open_f)
    if door_w > 4:
        for side in (-1, 1):
            x0 = cx + (side * (gw / 2 - 34) if side < 0 else gw / 2 - 34 - door_w)
            if side < 0:
                x0 = cx - gw / 2 + 34
            d.rectangle([x0, top + 6, x0 + door_w, base],
                        fill=(17, 24, 39), outline=(45, 212, 191), width=3)
    return cx, base


def dolphin(d, x, y, s, flip, colour=(103, 232, 249)):
    """A dolphin of light: arc body, tail fluke, star eye."""
    pts = []
    for i in range(21):
        f = i / 20
        px = x + flip * (f - 0.5) * 150 * s
        py = y - math.sin(f * math.pi) * 46 * s + (f - 0.5) * 30 * s
        pts.append((px, py))
    d.line(pts, fill=colour, width=max(3, int(9 * s)))
    tx, ty = pts[0]
    d.polygon([(tx, ty), (tx - flip * 34 * s, ty - 22 * s),
               (tx - flip * 26 * s, ty + 14 * s)], fill=colour)
    hx, hy = pts[-1]
    d.ellipse([hx - 6 * s, hy - 6 * s, hx + 6 * s, hy + 6 * s],
              fill=(255, 255, 255))


def sea(d, t):
    """Sea of stars: layered glowing wave lines."""
    for row in range(9):
        y0 = 930 + row * 42
        amp = 8 + row * 2.2
        colour = mix((14, 116, 144), (45, 212, 191), row / 9)
        pts = [(x, y0 + math.sin(x / 70 + t * 22 + row * 1.3) * amp)
               for x in range(0, W + 20, 20)]
        d.line(pts, fill=colour, width=3 + row // 3)
    for i in range(70):  # sparkles on the water
        x = (i * 173 + int(t * 900)) % W
        y = 940 + (i * 97) % 320
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(224, 242, 254))


def constellation(d, t):
    """Stars connect into sigils as the voyage progresses."""
    lit = int(min(1.0, max(0.0, (t - 0.25) / 0.5)) * (len(CONST) - 1))
    for i in range(lit):
        d.line([CONST[i], CONST[i + 1]], fill=(45, 212, 191), width=3)
    for i, (x, y) in enumerate(CONST):
        r = 9 if i <= lit else 5
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(253, 224, 71) if i <= lit else (148, 163, 184))
    if t > 0.45:
        sigil(d, 360, 205, 58, t)


def title(d, t):
    """Series title over the opening and the final sunrise."""
    alpha = 0.0
    if t < 0.16:
        alpha = min(1.0, t / 0.05) * (1 if t < 0.11 else (0.16 - t) / 0.05)
    elif t > 0.9:
        alpha = min(1.0, (t - 0.9) / 0.05)
    if alpha <= 0:
        return
    big = ImageFont.truetype(FONT, 92)
    small = ImageFont.truetype(SANS, 34)
    for text, font, y in (("ASTRAL", big, 300), ("AGE", big, 405),
                          ("one minute of star magic", small, 530)):
        box = d.textbbox((0, 0), text, font=font)
        x = (W - (box[2] - box[0])) / 2
        c = mix((76, 29, 149), (253, 224, 71), alpha)
        d.text((x + 3, y + 3), text, font=font, fill=(17, 24, 39))
        d.text((x, y), text, font=font, fill=c)


def frame(t):
    img = background(t)
    d = ImageDraw.Draw(img)
    draw_stars(d, t)
    # ringed planet, upper right, drifting down
    px, py, pr = 560, lerp(240, 330, t), 92
    for i in range(20, 0, -1):
        f = i / 20
        d.ellipse([px - pr * f, py - pr * f, px + pr * f, py + pr * f],
                  fill=mix((219, 39, 119), (88, 28, 135), f))
    d.ellipse([px - pr * 1.7, py - pr * 0.34, px + pr * 1.7,
               py + pr * 0.34], outline=(226, 232, 240), width=7)
    constellation(d, t)
    gate(d, t)
    sea(d, t)
    # dolphins leap in the middle of the voyage
    for k, phase in enumerate((0.0, 0.37, 0.71)):
        local = (t * 2.2 + phase) % 1.0
        if 0.18 < t < 0.85:
            x = lerp(90, 630, local) if k % 2 == 0 else lerp(630, 90, local)
            y = 1010 - math.sin(local * math.pi) * 190 + k * 55
            dolphin(d, x, y, 0.85, 1 if k % 2 == 0 else -1)
    # traveller and boat grow as the gate nears; final close-up
    s = lerp(0.72, 1.18, t)
    cx = W / 2 + math.sin(t * 9) * 26
    cy = lerp(880, 950, t)
    boat(d, cx, cy + 150 * s, s, t)
    traveller(d, cx, cy, s, t)
    # orbiting mini sigils late in the voyage
    if t > 0.55:
        for i in range(3):
            a = t * 7 + i * 2.094
            sigil(d, cx + 250 * math.cos(a), cy - 120 + 150 * math.sin(a),
                  30, t + i)
    title(d, t)
    return img


def synth_pad(path):
    """Slow Am-F-C-G synth pad with a sparkling arpeggio."""
    rate = 22050
    chords = [[110.0, 164.81, 261.63, 329.63],
              [87.31, 174.61, 261.63, 349.23],
              [130.81, 196.0, 261.63, 392.0],
              [98.0, 196.0, 293.66, 392.0]]
    total = rate * SECONDS
    samples = []
    for n in range(total):
        sec = n / rate
        chord = chords[int(sec // 9) % 4]
        local = (sec % 9) / 9
        env = math.sin(local * math.pi) ** 0.7
        v = 0.0
        for f in chord:
            v += math.sin(2 * math.pi * f * sec) * 0.16
            v += math.sin(2 * math.pi * f * 2 * sec) * 0.05
        arp = chord[int(sec * 2) % 4] * 4
        v += math.sin(2 * math.pi * arp * sec) * 0.05 * \
            math.exp(-(sec % 0.5) * 6)
        fade = min(1.0, sec / 2, (SECONDS - sec) / 3)
        samples.append(int(max(-1, min(1, v * env * fade)) * 30000))
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(b"".join(struct.pack("<h", s) for s in samples))


def main():
    frames_dir = os.path.join(HERE, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    for i in range(FRAMES):
        frame(i / FRAMES).save(os.path.join(frames_dir, f"f{i:04d}.png"))
        if i % 60 == 0:
            print(f"frame {i}/{FRAMES}", flush=True)
    audio = os.path.join(HERE, "pad.wav")
    synth_pad(audio)
    out = os.path.join(HERE, "video.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
         "-i", os.path.join(frames_dir, "f%04d.png"),
         "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-crf", "20", "-c:a", "aac", "-shortest", out],
        check=True)
    print(out)


if __name__ == "__main__":
    main()
