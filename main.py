#!/usr/bin/env python3
"""The Penguin on the Night Shift at the Tiny Lighthouse.

Pure standard library. Draws a 1024x1024 PNG by hand (zlib + struct):
a sleepy penguin in a nightcap and scarf, coffee in one flipper and a
lantern in the other, keeping a tiny striped lighthouse lit so a very
sleepy little boat can find its way home.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
PIX = bytearray(W * H * 3)


def blend(x, y, rgb, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            PIX[i:i + 3] = bytes(rgb)
        elif a > 0:
            inv = 255 - a
            PIX[i] = (rgb[0] * a + PIX[i] * inv) // 255
            PIX[i + 1] = (rgb[1] * a + PIX[i + 1] * inv) // 255
            PIX[i + 2] = (rgb[2] * a + PIX[i + 2] * inv) // 255


def hline(x0, x1, y, rgb, a=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    if a >= 255:
        i = (y * W + x0) * 3
        PIX[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            blend(x, y, rgb, a)


def rect(x0, y0, x1, y1, rgb, a=255):
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        hline(x0, x1, y, rgb, a)


def ellipse(cx, cy, rx, ry, rgb, a=255):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        hline(cx - dx, cx + dx, y, rgb, a)


def ring(cx, cy, rx, ry, thick, rgb, a=255):
    for y in range(max(0, int(cy - ry - thick)), min(H, int(cy + ry + thick) + 1)):
        for x in range(max(0, int(cx - rx - thick)), min(W, int(cx + rx + thick) + 1)):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick / 2:
                blend(x, y, rgb, a)


def polygon(points, rgb, a=255):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            hline(nodes[i], nodes[i + 1], y, rgb, a)


def capsule(x1, y1, x2, y2, r, rgb, a=255):
    """Thick round-ended line segment."""
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for y in range(max(0, int(min(y1, y2) - r)), min(H, int(max(y1, y2) + r) + 1)):
        for x in range(max(0, int(min(x1, x2) - r)), min(W, int(max(x1, x2) + r) + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                blend(x, y, rgb, a)


def polyline(points, r, rgb, a=255):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], r, rgb, a)


def arc(cx, cy, rx, ry, a0, a1, r, rgb, alpha=255):
    steps = max(12, int(abs(a1 - a0) * 40))
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    polyline(pts, r, rgb, alpha)


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


# ---------------------------------------------------------------- scene
def background(rng):
    # sky gradient, deep indigo to a teal hush at the horizon
    top, mid, low = (13, 22, 58), (29, 52, 96), (43, 96, 118)
    for y in range(0, 712):
        t = y / 711
        rgb = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, low, (t - 0.5) * 2)
        hline(0, W - 1, y, rgb)
    # sea gradient
    for y in range(712, H):
        rgb = lerp((24, 74, 102), (10, 34, 66), (y - 712) / (H - 712))
        hline(0, W - 1, y, rgb)
    # stars
    for _ in range(340):
        x, y = rng.randrange(W), rng.randrange(0, 640)
        b = rng.randrange(90, 256)
        blend(x, y, (b, b, min(255, b + 20)))
        if rng.random() < 0.10:
            blend(x - 1, y, (b // 2,) * 3); blend(x + 1, y, (b // 2,) * 3)
            blend(x, y - 1, (b // 2,) * 3); blend(x, y + 1, (b // 2,) * 3)
    # crescent moon, top left, with a sleepy closed eye
    for r in range(128, 58, -6):           # many faint steps: a soft halo, no rings
        ellipse(150, 138, r, r, (255, 236, 180), 7)
    ellipse(150, 138, 58, 58, (252, 231, 168))
    ellipse(178, 118, 50, 50, (20, 34, 74))
    arc(126, 150, 15, 9, 0.15 * math.pi, 0.85 * math.pi, 3, (176, 142, 84))
    # soft clouds drifting past
    for cx, cy, s in ((330, 120, 1.0), (860, 92, 0.8), (560, 205, 0.62)):
        for ox, oy, rx, ry in ((-70, 8, 78, 24), (0, -8, 96, 32), (74, 10, 72, 22)):
            ellipse(cx + ox * s, cy + oy * s, rx * s, ry * s, (58, 82, 128), 120)
            ellipse(cx + ox * s, cy + oy * s - 6 * s, rx * s * 0.82, ry * s * 0.8,
                    (84, 112, 158), 90)


def beam_and_sea(rng):
    # lighthouse beam sweeping left, tapering down to the sleepy boat
    polygon([(716, 240), (26, 596), (26, 748), (716, 298)], (255, 214, 110), 34)
    polygon([(716, 254), (26, 640), (26, 722), (716, 286)], (255, 226, 140), 46)
    polygon([(716, 265), (26, 674), (26, 700), (716, 277)], (255, 240, 180), 62)
    # a second, fainter beam off to the right
    polygon([(748, 248), (1024, 168), (1024, 306), (748, 290)], (255, 214, 110), 26)
    # wave sparkles
    for _ in range(150):
        x = rng.randrange(10, W - 40)
        y = rng.randrange(726, H - 14)
        ln = rng.randrange(10, 44)
        warm = x < 640 and 690 < y < 900
        rgb = (255, 214, 130) if warm and rng.random() < 0.6 else (140, 196, 220)
        hline(x, x + ln, y, rgb, rng.randrange(50, 150))
    # moon glitter path
    for _ in range(60):
        x = rng.randrange(90, 240)
        y = rng.randrange(726, 1000)
        hline(x, x + rng.randrange(8, 30), y, (250, 232, 175), rng.randrange(40, 120))


def sleepy_boat():
    # kept clear of the penguin so the whole gag reads: hull, sail, Zzz
    polygon([(38, 786), (252, 786), (222, 838), (74, 838)], (146, 84, 52))
    polygon([(38, 786), (252, 786), (242, 804), (50, 804)], (178, 108, 66))
    rect(38, 774, 252, 788, (104, 58, 38))
    capsule(145, 780, 145, 618, 6, (96, 62, 40))
    polygon([(153, 626), (153, 766), (238, 766)], (246, 238, 220))
    polygon([(153, 626), (153, 766), (238, 766)], (214, 196, 168), 60)
    polygon([(137, 642), (137, 766), (66, 766)], (232, 220, 196))
    arc(184, 696, 16, 9, 0.1 * math.pi, 0.9 * math.pi, 4, (90, 74, 60))
    arc(184, 718, 10, 6, 0.15 * math.pi, 0.85 * math.pi, 3, (90, 74, 60))
    ellipse(163, 712, 10, 6, (244, 168, 150), 160)
    ellipse(207, 712, 10, 6, (244, 168, 150), 160)
    polygon([(145, 618), (182, 628), (145, 642)], (214, 84, 84))
    for x in (92, 145, 198):
        ellipse(x, 815, 10, 10, (255, 204, 110))
        ring(x, 815, 10, 10, 4, (90, 52, 34))
    for i, (x, y, ln) in enumerate(((24, 854, 84), (58, 874, 120), (120, 894, 84))):
        hline(x, x + ln, y, (170, 216, 236), 130 - i * 30)
    for cx, cy, s in ((256, 614, 12), (280, 566, 16), (300, 510, 20)):
        polyline([(cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s), (cx + s, cy + s)],
                 max(3, s // 5), (205, 228, 250), 235)


def island():
    # rocky island the lighthouse and penguin share
    polygon([(300, 1024), (330, 884), (430, 822), (610, 800), (820, 822),
             (940, 900), (980, 1024)], (44, 54, 78))
    polygon([(330, 884), (430, 822), (610, 800), (820, 822), (900, 872),
             (700, 900), (460, 906), (360, 920)], (62, 76, 104))
    # snowy cap where the penguin stands: overlapping drifts, not a plate
    for cx, cy, rx, ry, rgb in ((420, 862, 150, 30, (226, 238, 250)),
                                (600, 856, 170, 32, (232, 242, 252)),
                                (780, 852, 150, 28, (220, 234, 248)),
                                (500, 850, 150, 24, (243, 249, 255)),
                                (700, 846, 130, 20, (240, 248, 255))):
        ellipse(cx, cy, rx, ry, rgb)
    # rock shading + foam lapping the waterline
    for cx, cy, rx, ry in ((400, 950, 90, 34), (660, 968, 120, 38), (880, 940, 80, 30)):
        ellipse(cx, cy, rx, ry, (34, 42, 64), 160)
    for cx, cy, rx in ((300, 918, 54), (948, 908, 48)):
        arc(cx, cy, rx, 14, 0.08 * math.pi, 0.92 * math.pi, 4, (190, 224, 240), 90)


def lighthouse():
    cx = 732
    # warm halo around the lamp, feathered in many faint steps
    for r in range(200, 54, -7):
        ellipse(cx, 268, r, r, (255, 214, 120), 8)
    # tapered tower in red / cream stripes
    top_y, bot_y = 330, 846
    stripes = [(214, 84, 84), (250, 240, 222), (214, 84, 84),
               (250, 240, 222), (214, 84, 84), (250, 240, 222)]
    band = (bot_y - top_y) / len(stripes)
    for i, rgb in enumerate(stripes):
        y0, y1 = top_y + i * band, top_y + (i + 1) * band
        w0 = 58 + (y0 - top_y) / (bot_y - top_y) * 34
        w1 = 58 + (y1 - top_y) / (bot_y - top_y) * 34
        polygon([(cx - w0, y0), (cx + w0, y0), (cx + w1, y1), (cx - w1, y1)], rgb)
        # soft shading on the right flank
        polygon([(cx + w0 * 0.45, y0), (cx + w0, y0), (cx + w1, y1), (cx + w1 * 0.45, y1)],
                (30, 30, 60), 46)
    # gallery deck + railing
    rect(cx - 84, 312, cx + 84, 332, (52, 58, 84))
    rect(cx - 84, 312, cx + 84, 318, (84, 94, 124))
    for x in range(cx - 78, cx + 80, 18):
        rect(x, 286, x + 4, 314, (40, 46, 70))
    rect(cx - 84, 282, cx + 84, 288, (40, 46, 70))
    # lamp room: glowing glass, mullions, and the lamp itself
    rect(cx - 46, 224, cx + 46, 312, (255, 206, 102))
    rect(cx - 46, 224, cx + 46, 244, (255, 228, 150))
    ellipse(cx, 268, 27, 34, (255, 246, 205))
    ellipse(cx, 268, 15, 20, (255, 255, 240))
    for x in (cx - 46, cx - 16, cx + 14, cx + 42):
        rect(x, 224, x + 5, 312, (52, 58, 84))
    rect(cx - 50, 218, cx + 50, 226, (52, 58, 84))
    # roof cone + finial
    polygon([(cx - 66, 220), (cx + 66, 220), (cx, 150)], (178, 62, 66))
    polygon([(cx, 150), (cx + 66, 220), (cx + 18, 220)], (140, 44, 52))
    capsule(cx, 150, cx, 128, 4, (52, 58, 84))
    ellipse(cx, 122, 9, 9, (255, 206, 102))
    # arched door + two lit windows down the tower
    polygon([(cx - 26, 846), (cx - 26, 776), (cx, 750), (cx + 26, 776), (cx + 26, 846)],
            (74, 48, 40))
    ellipse(cx + 15, 806, 4, 4, (255, 206, 102))
    for wy in (430, 590):
        ellipse(cx, wy, 17, 23, (255, 214, 120))
        ring(cx, wy, 17, 23, 5, (90, 60, 52))
        rect(cx - 2, wy - 23, cx + 2, wy + 23, (90, 60, 52))
    # a rope from the gallery down to the penguin's flipper (he winds the lamp)
    polyline([(cx - 80, 320), (620, 470), (556, 612)], 3, (222, 200, 160), 200)


def penguin():
    cx, cy = 452, 648          # body centre; feet near y=858 on the snow
    ink = (38, 46, 72)
    ink_dark = (28, 34, 56)
    cream = (250, 244, 230)
    # tail shadow + feet first
    ellipse(cx, 862, 150, 24, (150, 178, 208), 140)
    ellipse(cx - 62, 852, 52, 17, (244, 140, 52))
    ellipse(cx + 62, 852, 52, 17, (244, 140, 52))
    ellipse(cx - 62, 846, 46, 13, (252, 164, 76))
    ellipse(cx + 62, 846, 46, 13, (252, 164, 76))
    # flippers behind the body: left one down holding coffee, right one up
    capsule(cx - 108, cy - 30, cx - 178, cy + 96, 34, ink_dark)
    capsule(cx + 104, cy - 46, cx + 168, cy - 128, 33, ink_dark)
    # body and belly
    ellipse(cx, cy, 138, 196, ink)
    ellipse(cx - 34, cy - 60, 92, 140, (54, 64, 96), 110)   # moonlit sheen
    ellipse(cx, cy + 66, 94, 128, cream)
    ellipse(cx, cy + 92, 76, 100, (255, 250, 240))
    # face patch
    ellipse(cx, cy - 128, 86, 74, cream)
    ellipse(cx - 44, cy - 150, 40, 44, cream)
    ellipse(cx + 44, cy - 150, 40, 44, cream)
    # sleepy half-mast eyes, looking up at his lamp
    for ex in (cx - 40, cx + 40):
        ellipse(ex, cy - 140, 13, 16, (24, 26, 40))
        ellipse(ex + 4, cy - 147, 5, 6, (255, 255, 255))
        ellipse(ex, cy - 152, 15, 9, cream)          # heavy eyelid, half-mast
        arc(ex, cy - 148, 15, 8, 0.08 * math.pi, 0.92 * math.pi, 4, ink)
        arc(ex, cy - 118, 13, 6, 0.15 * math.pi, 0.85 * math.pi, 3, (196, 170, 150))
    # a big yawn of a beak
    polygon([(cx - 30, cy - 104), (cx + 30, cy - 104), (cx, cy - 66)], (244, 140, 52))
    ellipse(cx, cy - 88, 17, 13, (150, 62, 52))
    ellipse(cx, cy - 82, 11, 7, (226, 120, 110))
    # blush
    ellipse(cx - 70, cy - 102, 17, 10, (244, 160, 148), 170)
    ellipse(cx + 70, cy - 102, 17, 10, (244, 160, 148), 170)
    # striped nightcap, flopping over, pompom at the end
    polygon([(cx - 88, cy - 182), (cx + 88, cy - 182), (cx + 60, cy - 252),
             (cx - 6, cy - 286), (cx - 66, cy - 248)], (92, 120, 196))
    polygon([(cx - 70, cy - 214), (cx + 76, cy - 214), (cx + 62, cy - 246),
             (cx - 40, cy - 258)], (214, 84, 84), 200)
    capsule(cx - 6, cy - 282, cx - 118, cy - 238, 26, (92, 120, 196))
    capsule(cx - 60, cy - 268, cx - 104, cy - 246, 26, (214, 84, 84))
    ellipse(cx - 132, cy - 232, 27, 27, (250, 240, 222))
    ellipse(cx - 140, cy - 240, 15, 15, (255, 250, 240))
    rect(cx - 92, cy - 196, cx + 92, cy - 172, (250, 240, 222))
    for x in range(cx - 92, cx + 92, 24):
        rect(x, cy - 196, x + 10, cy - 172, (214, 84, 84), 150)
    # chunky red scarf, worn low so the yawn shows; tail flying in the breeze
    polygon([(cx + 70, cy - 34), (cx + 178, cy + 6), (cx + 184, cy + 58),
             (cx + 84, cy + 34)], (214, 84, 84))
    for i in range(4):
        capsule(cx + 178 + i * 3, cy + 40 + i * 5, cx + 202 + i * 3, cy + 54 + i * 5,
                4, (178, 62, 66))
    ellipse(cx, cy - 26, 104, 32, (222, 96, 92))
    ellipse(cx, cy - 34, 104, 26, (232, 112, 104))
    for x in range(cx - 96, cx + 100, 26):
        capsule(x, cy - 54, x + 6, cy - 4, 5, (178, 62, 66), 160)
    # right flipper tip gripping the lamp rope, with a little crank wheel
    ring(cx + 176, cy - 140, 34, 34, 9, (150, 104, 62))
    capsule(cx + 176, cy - 174, cx + 176, cy - 106, 5, (150, 104, 62))
    capsule(cx + 142, cy - 140, cx + 210, cy - 140, 5, (150, 104, 62))
    ellipse(cx + 176, cy - 140, 10, 10, (104, 70, 42))
    # left flipper: a mug of something hot, steam curling
    mx, my = cx - 196, cy + 118
    rect(mx - 34, my - 30, mx + 34, my + 36, (214, 84, 84))
    rect(mx - 34, my - 30, mx + 34, my - 16, (232, 112, 104))
    ellipse(mx, my - 30, 34, 10, (104, 66, 44))
    arc(mx + 44, my + 2, 18, 22, -0.45 * math.pi, 0.45 * math.pi, 7, (178, 62, 66))
    ellipse(mx, my + 6, 13, 13, (250, 240, 222))       # tiny moon on the mug
    ellipse(mx + 6, my + 2, 11, 11, (214, 84, 84))
    for sx in (mx - 14, mx + 12):                     # wavy steam ribbons
        pts = [(sx + 10 * math.sin(i / 3.2), my - 44 - i * 4) for i in range(13)]
        polyline(pts, 3, (220, 236, 250), 170)
    # lantern planted in the snow by his feet, second shift light
    lx, ly = cx + 196, 800
    for r, a in ((86, 26), (56, 40)):
        ellipse(lx, ly, r, r, (255, 206, 110), a)
    polygon([(lx - 30, ly - 44), (lx + 30, ly - 44), (lx + 20, ly - 66), (lx - 20, ly - 66)],
            (52, 58, 84))
    rect(lx - 28, ly - 44, lx + 28, ly + 40, (255, 214, 120))
    ellipse(lx, ly - 2, 13, 20, (255, 248, 214))
    for x in (lx - 28, lx - 4, lx + 22):
        rect(x, ly - 44, x + 6, ly + 40, (52, 58, 84))
    rect(lx - 34, ly + 40, lx + 34, ly + 52, (52, 58, 84))
    arc(lx, ly - 72, 18, 14, math.pi, 2 * math.pi, 4, (52, 58, 84))
    # footprints trailing off through the snow: he has done his rounds
    for i, (fx, fy) in enumerate(((300, 884), (352, 900), (300, 918), (356, 934))):
        ellipse(fx, fy, 17, 8, (176, 200, 226), 200)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += PIX[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return png


def main():
    rng = random.Random(20261227)
    background(rng)
    beam_and_sea(rng)
    sleepy_boat()
    island()
    lighthouse()
    penguin()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = write_png(path)

    # self-check: signature, IHDR dimensions, size cap, readback
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w, h = struct.unpack(">II", png[16:24])
    assert (w, h) == (1024, 1024), f"dimensions {w}x{h}, want 1024x1024"
    assert 0 < len(png) <= 1048576, f"size {len(png)} over the 1 MiB gate"
    with open(path, "rb") as f:
        assert f.read() == png, "readback mismatch"
    print(f"wrote {path}: {w}x{h} PNG, {len(png)} bytes")


if __name__ == "__main__":
    main()
