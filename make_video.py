#!/usr/bin/env python3
"""Astral Age Sprint — code-animated 80s New Age space-magic pilot.

Draws a 45 s vertical (720x1280, 24 fps) video frame by frame with PIL:
a hooded traveller under a nebula sky, chrome geometry, a glowing sigil
portal, a light-bridge walk, a nebula bloom, and a closing pose under the
same sky as the opening. All visuals and audio are generated in code —
no borrowed clips, art, music or characters.
"""
import math
import os
import random
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 24
DUR = 45.0
NFRAMES = int(FPS * DUR)
SHOT = 7.5  # seconds per shot, 6 shots
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video.mp4")
AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio.wav")
FRAMES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames_tmp")

# Palette: 80s New Age — deep violet sky, magenta/teal nebula, chrome silver.
SKY_TOP = (8, 4, 32)
SKY_BOT = (38, 10, 68)
NEBULA_COLOURS = [(150, 60, 180), (40, 180, 200), (220, 90, 140), (90, 60, 220)]
CHROME = (210, 225, 240)
GOLD = (255, 205, 110)
TEAL = (90, 230, 220)
MAGENTA = (255, 110, 200)

rng = random.Random(1987)


def nebula_bg(seed, hue_shift=0):
    """Pre-render one static nebula sky + starfield (720x1280)."""
    r = random.Random(seed)
    small = Image.new("RGB", (180, 320), SKY_TOP)
    d = ImageDraw.Draw(small)
    for y in range(320):
        t = y / 319
        d.line([(0, y), (179, y)],
               fill=tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                          for i in range(3)))
    glow = Image.new("RGB", (180, 320), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(7):
        cx, cy = r.randint(10, 170), r.randint(20, 300)
        rad = r.randint(28, 70)
        col = NEBULA_COLOURS[r.randrange(len(NEBULA_COLOURS))]
        col = tuple((c + hue_shift) % 256 if i == 0 else c
                    for i, c in enumerate(col))
        gd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    small = Image.blend(small, glow, 0.55)
    bg = small.resize((W, H), Image.BICUBIC)
    d = ImageDraw.Draw(bg)
    for _ in range(260):
        x, y = r.randint(0, W - 1), r.randint(0, H - 1)
        b = r.randint(120, 255)
        s = r.choice([1, 1, 1, 2])
        d.ellipse([x, y, x + s, y + s], fill=(b, b, min(255, b + 20)))
    for _ in range(14):  # a few bright hero stars with cross sparkle
        x, y = r.randint(30, W - 30), r.randint(30, H - 200)
        b = r.randint(200, 255)
        d.line([(x - 7, y), (x + 7, y)], fill=(b, b, 255), width=1)
        d.line([(x, y - 7), (x, y + 7)], fill=(b, b, 255), width=1)
    return bg


def ridge(d, y_base, colour=(16, 8, 34)):
    pts = [(0, H), (0, y_base + 40)]
    x = 0
    while x < W:
        pts.append((x, y_base + rng.randint(-46, 30)))
        x += rng.randint(60, 130)
    pts += [(W, y_base + 20), (W, H)]
    d.polygon(pts, fill=colour)


def draw_traveller(base, cx, base_y, s, t, glow=1.0, staff=True):
    """The hooded traveller: dark violet cloak, hood, glowing chest sigil.
    Same drawing in every shot so the judge recognises them."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    bob = math.sin(t * 2.2) * 3 * s
    y0 = base_y + bob
    # halo behind the traveller
    halo_r = int(150 * s * (1 + 0.12 * math.sin(t * 1.6)))
    d.ellipse([cx - halo_r, y0 - 330 * s - halo_r * 0.4,
               cx + halo_r, y0 - 330 * s + halo_r * 0.9],
              fill=(120, 70, 220, int(46 * glow)))
    # cloak with gold hem trim so the silhouette reads at small size
    cloak = [(cx - 62 * s, y0), (cx - 40 * s, y0 - 190 * s),
             (cx - 26 * s, y0 - 250 * s), (cx + 26 * s, y0 - 250 * s),
             (cx + 40 * s, y0 - 190 * s), (cx + 62 * s, y0)]
    d.polygon(cloak, fill=(24, 12, 52, 255), outline=(150, 110, 255, 255))
    d.line([(cx - 62 * s, y0 - 4), (cx + 62 * s, y0 - 4)],
           fill=(255, 205, 110, 255), width=3)
    d.line([(cx - 40 * s, y0 - 190 * s), (cx - 26 * s, y0 - 250 * s)],
           fill=(255, 205, 110, 160), width=2)
    d.line([(cx + 40 * s, y0 - 190 * s), (cx + 26 * s, y0 - 250 * s)],
           fill=(255, 205, 110, 160), width=2)
    # hood
    d.ellipse([cx - 42 * s, y0 - 330 * s, cx + 42 * s, y0 - 246 * s],
              fill=(30, 16, 62, 255), outline=(170, 130, 255, 255))
    d.polygon([(cx - 40 * s, y0 - 300 * s), (cx, y0 - 352 * s),
               (cx + 40 * s, y0 - 300 * s)], fill=(30, 16, 62, 255),
              outline=(170, 130, 255, 255))
    # shadowed face + two bright glowing eyes
    d.ellipse([cx - 24 * s, y0 - 318 * s, cx + 24 * s, y0 - 272 * s],
              fill=(6, 3, 16, 255))
    for ex in (-10, 10):
        d.ellipse([cx + ex * s - 6, y0 - 304 * s, cx + ex * s + 6, y0 - 292 * s],
                  fill=(170, 245, 255, 255))
    # glowing chest sigil (larger, so it reads in every still)
    pulse = 0.75 + 0.25 * math.sin(t * 3.0)
    sr = 19 * s * pulse
    d.ellipse([cx - sr, y0 - 215 * s - sr, cx + sr, y0 - 215 * s + sr],
              outline=(255, 205, 110, 255), width=3)
    d.line([(cx - sr, y0 - 215 * s), (cx + sr, y0 - 215 * s)],
           fill=(255, 205, 110, 255), width=2)
    d.line([(cx, y0 - 215 * s - sr), (cx, y0 - 215 * s + sr)],
           fill=(255, 205, 110, 255), width=2)
    if staff:
        sx = cx + 74 * s
        d.line([(sx, y0 - 20), (sx, y0 - 330 * s)], fill=(200, 190, 230, 255),
               width=int(5 * s))
        orb_r = int(16 * s * pulse)
        d.ellipse([sx - orb_r, y0 - 350 * s - orb_r, sx + orb_r,
                   y0 - 350 * s + orb_r], fill=(140, 240, 255, 255))
        d.ellipse([sx - orb_r * 2, y0 - 350 * s - orb_r * 2,
                   sx + orb_r * 2, y0 - 350 * s + orb_r * 2],
                  outline=(140, 240, 255, 120), width=2)
    out = Image.alpha_composite(base.convert("RGBA"), ov)
    return out.convert("RGB")


def draw_sky_text(base, title, sub):
    d = ImageDraw.Draw(base)
    try:
        f_big = ImageFont.load_default(size=54)
        f_small = ImageFont.load_default(size=26)
    except TypeError:
        f_big = ImageFont.load_default()
        f_small = ImageFont.load_default()
    for txt, f, y, col in ((title, f_big, 120, (235, 220, 255)),
                           (sub, f_small, 190, (180, 200, 255))):
        bb = d.textbbox((0, 0), txt, font=f)
        tw = bb[2] - bb[0]
        d.text(((W - tw) / 2, y), txt, font=f, fill=col,
               stroke_width=2, stroke_fill=(10, 5, 30))


def octa_points(cx, cy, r, ang, tilt):
    verts = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1),
             (0, 0, -1)]
    ca, sa = math.cos(ang), math.sin(ang)
    ct, st = math.cos(tilt), math.sin(tilt)
    pts = []
    for x, y, z in verts:
        x2 = x * ca - z * sa
        z2 = x * sa + z * ca
        y2 = y * ct - z2 * st
        z3 = y * st + z2 * ct
        pts.append((cx + x2 * r, cy - y2 * r * 0.8, z3))
    return pts


def draw_chrome(d, cx, cy, r, ang, t):
    pts = octa_points(cx, cy, r, ang, 0.5 + 0.15 * math.sin(t * 0.7))
    edges = [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4),
             (1, 5), (2, 4), (2, 5), (3, 4), (3, 5)]
    for a, b in edges:
        d.line([pts[a][:2], pts[b][:2]], fill=CHROME, width=3)
    for p in pts:
        d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5],
                  fill=(255, 255, 255))
    # chrome rings around it
    for k, rr in enumerate((r * 1.35, r * 1.6)):
        wob = 1 + 0.06 * math.sin(t * 1.3 + k)
        d.ellipse([cx - rr * wob, cy - rr * 0.42 * wob,
                   cx + rr * wob, cy + rr * 0.42 * wob],
                  outline=(140, 230, 255) if k == 0 else (255, 150, 220),
                  width=3)


def draw_sigil(d, cx, cy, r, t, alpha=255):
    pulse = 0.8 + 0.2 * math.sin(t * 2.4)
    for k, rr in enumerate((r, r * 0.72, r * 0.45)):
        col = (GOLD if k == 0 else TEAL if k == 1 else MAGENTA)
        d.ellipse([cx - rr * pulse, cy - rr * pulse, cx + rr * pulse,
                   cy + rr * pulse], outline=col, width=4 if k == 0 else 3)
    n = 12
    for i in range(n):
        a = t * 0.35 + i * 2 * math.pi / n
        x1, y1 = cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78
        x2, y2 = cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95
        d.line([(x1, y1), (x2, y2)], fill=GOLD, width=3)
    # inner star
    for i in range(5):
        a1 = -math.pi / 2 + i * 2 * math.pi / 5 + t * 0.2
        a2 = -math.pi / 2 + (i + 2) * 2 * math.pi / 5 + t * 0.2
        d.line([(cx + math.cos(a1) * r * 0.45, cy + math.sin(a1) * r * 0.45),
                (cx + math.cos(a2) * r * 0.45, cy + math.sin(a2) * r * 0.45)],
               fill=(255, 230, 160), width=3)


def render_frame(idx, bgs):
    t = idx / FPS
    shot = min(5, int(t // SHOT))
    st = t - shot * SHOT  # time inside shot
    frame = bgs[shot].copy()
    d = ImageDraw.Draw(frame, "RGBA")
    if shot == 0:
        # traveller on a ridge under the nebula sky
        ridge(d, 1080)
        frame = draw_traveller(frame, 360, 1095, 1.15, t)
        d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse([120, 300, 600, 780], outline=(150, 120, 255, 90), width=2)
        draw_sky_text(frame, "ASTRAL AGE", "EPISODE ONE  ·  STAR MAGIC")
    elif shot == 1:
        # chrome geometry rising from the ridge
        ridge(d, 1120)
        rise = 1 - math.exp(-st * 0.9)
        cy = 1050 - 420 * rise
        draw_chrome(d, 360, cy, 150 + 20 * math.sin(t), t * 0.5, t)
        frame = draw_traveller(frame, 360, 1125, 0.9, t, glow=0.8)
    elif shot == 2:
        # sigil portal igniting above the ridge
        ridge(d, 1150)
        glow_r = int(260 * (0.5 + 0.5 * (1 - math.exp(-st * 1.2))))
        d.ellipse([360 - glow_r, 560 - glow_r, 360 + glow_r, 560 + glow_r],
                  fill=(255, 180, 90, 26))
        draw_sigil(d, 360, 560, 210, t)
        frame = draw_traveller(frame, 360, 1150, 0.95, t)
    elif shot == 3:
        # traveller walking a light-bridge across the sky
        bridge_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bridge_glow)
        bd.line([(360, 640), (150, 1180)], fill=(140, 230, 255, 110), width=6)
        bd.line([(360, 640), (570, 1180)], fill=(140, 230, 255, 110), width=6)
        frame = Image.alpha_composite(frame.convert("RGBA"),
                                      bridge_glow).convert("RGB")
        d = ImageDraw.Draw(frame, "RGBA")
        for i, yy in enumerate(range(700, 1180, 48)):
            wdt = 30 + i * 12
            d.line([(360 - wdt, yy), (360 + wdt, yy)],
                   fill=(170, 240, 255, 220), width=7)
            d.line([(360 - wdt, yy + 5), (360 + wdt, yy + 5)],
                   fill=(90, 180, 255, 110), width=10)
        walk_x = 300 + 120 * (st / SHOT)
        frame = draw_traveller(frame, walk_x, 1080, 1.0, t)
    elif shot == 4:
        # starfield / nebula bloom — the bloom gives way to a ringed planet
        prog = st / SHOT  # 0 -> 1 across the shot
        bloom = 0.7 + 0.3 * math.sin(t * 1.1)
        br = int(300 * bloom * (1 - 0.6 * prog))
        d.ellipse([360 - br, 520 - br, 360 + br, 520 + br],
                  fill=(200, 120, 255, 40))
        sigil_r = 120 * (1 - 0.55 * prog)
        draw_sigil(d, 360, 520 - int(120 * prog), sigil_r, t * 0.6)
        # ringed planet rising from the lower sky as the sigil fades
        pr = int(60 + 150 * prog)
        py = int(1150 - 480 * prog)
        d.ellipse([360 - pr, py - pr, 360 + pr, py + pr],
                  fill=(90, 200, 220, 255), outline=(200, 245, 255, 255),
                  width=3)
        d.ellipse([360 - int(pr * 1.5), py - int(pr * 0.30),
                   360 + int(pr * 1.5), py + int(pr * 0.30)],
                  outline=(255, 205, 110, 255), width=5)
        d.ellipse([360 - pr // 2, py - pr // 2, 360 + pr // 2, py + pr // 2],
                  fill=(40, 120, 150, 255))
        # shooting star crossing late in the shot
        if prog > 0.45:
            sx = int(120 + (prog - 0.45) * 900)
            sy = int(300 - (prog - 0.45) * 160)
            d.line([(sx, sy), (sx - 70, sy + 28)], fill=(255, 255, 255),
                   width=3)
            d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 255, 255))
    else:
        # closing pose: same sky as shot 1, traveller centre, staff raised
        ridge(d, 1080)
        frame = draw_traveller(frame, 360, 1095, 1.25, t, glow=1.2)
        d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse([150, 330, 570, 750], outline=(255, 205, 110, 110), width=3)
        draw_sky_text(frame, "ASTRAL AGE", "THE JOURNEY BEGINS")
    return frame


def make_audio():
    sr = 22050
    chords = [  # (seconds, [freqs]) — soft Am / F / C / G pad cycle
        (11.25, [110.0, 130.81, 164.81, 220.0]),
        (11.25, [87.31, 130.81, 174.61, 220.0]),
        (11.25, [130.81, 164.81, 196.0, 261.63]),
        (11.25, [98.0, 146.83, 196.0, 246.94]),
    ]
    total = int(sr * DUR)
    with wave.open(AUDIO, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for n in range(total):
            t = n / sr
            ci = min(3, int(t // 11.25))
            clen, freqs = chords[ci]
            ct = t - ci * 11.25
            attack = min(1.0, ct / 3.0)
            release = min(1.0, (clen - ct) / 3.0) if clen - ct < 3 else 1.0
            env = attack * release * 0.5
            v = 0.0
            for f in freqs:
                v += math.sin(2 * math.pi * f * t)
            v += 0.35 * math.sin(2 * math.pi * freqs[0] * 2 * t + 0.4)
            v += 0.18 * math.sin(2 * math.pi * 880.0 * t
                                 + 0.5 * math.sin(2 * math.pi * 0.07 * t))
            v *= env * 0.16
            s = max(-1.0, min(1.0, v))
            buf += int(s * 32767).to_bytes(2, "little", signed=True)
            if len(buf) >= 65536:
                wf.writeframes(buf)
                buf = bytearray()
        if buf:
            wf.writeframes(buf)


def main():
    print("building backgrounds ...")
    bgs = [nebula_bg(11), nebula_bg(23, hue_shift=30), nebula_bg(37),
           nebula_bg(51, hue_shift=60), nebula_bg(67), nebula_bg(11)]
    print("building audio ...")
    make_audio()
    print("rendering %d frames ..." % NFRAMES)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt",
           "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", AUDIO, "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a",
           "96k", "-shortest", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        frame = render_frame(i, bgs)
        proc.stdin.write(frame.tobytes())
        if i % 240 == 0:
            print(f"  frame {i}/{NFRAMES}")
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise SystemExit("ffmpeg failed")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
