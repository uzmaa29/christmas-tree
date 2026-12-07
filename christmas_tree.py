"""
Christmas tree made of thousands of tiny characters (like the reel).
A 3D point cloud: textured pine, round white base, ribbon, ornaments, gifts, star.
It slowly rotates while snow falls.

Run:   pip install pygame
       python christmas_tree.py
Keys:  R = replay growth, SPACE = pause rotation, ESC = quit
"""
import math, random, sys
import pygame

W, H = 640, 860
FPS = 40
CHARS = "01#%&@*+=<>/\\|abcdeghkmnoqsuvxyzABCDEHKMNRSXZ$?!~"
FONT_SIZE = 15

rnd = random.Random(7)          # fixed seed -> same tree every run
pts = []                        # [x, y, z, (r,g,b), char, appear_time, kind]

def add(x, y, z, col, t, kind="t"):
    pts.append([x, y, z, col, rnd.choice(CHARS), t, kind])

def jitter(c, a=25):
    return tuple(max(0, min(255, v + rnd.randint(-a, a))) for v in c)

TREE_H = 400.0     # tree height (y up, 0 = ground)
BASE_Y = 0.0
R0 = 205.0         # radius at bottom of tree

# ---- tree body: tiers of drooping branches, appears bottom -> top
def radius_at(h):
    f = h / TREE_H
    r = R0 * (1 - f) ** 0.95
    tier = (h / 62.0) % 1.0                    # scalloped tiers
    return r * (0.80 + 0.30 * (1 - tier))
for _ in range(15000):
    h = TREE_H * rnd.random() ** 0.9
    ang = rnd.random() * math.tau
    rr = radius_at(h) * math.sqrt(rnd.random()) ** 0.6
    g = rnd.choice([(30, 120, 45), (40, 150, 55), (20, 95, 40), (60, 170, 70), (25, 110, 60)])
    # surface-biased: points near the outside look denser
    add(math.cos(ang) * rr, h + 60, math.sin(ang) * rr, jitter(g, 20), 1.0 + 4.0 * (h / TREE_H))

# trunk hint
for _ in range(120):
    a = rnd.random() * math.tau
    add(math.cos(a) * 14, 40 + rnd.random() * 40, math.sin(a) * 14, jitter((90, 60, 35), 15), 1.0)

# ---- round base (white / silver)
for _ in range(3800):
    a = rnd.random() * math.tau
    rr = 245 * math.sqrt(rnd.random())
    v = rnd.randint(150, 235)
    add(math.cos(a) * rr, 28 + (rnd.random() < .12) * 6, math.sin(a) * rr * 0.9, (v, v, min(255, v + 15)), 0.3 + rr / 245 * 1.5, "b")
for _ in range(900):  # rim
    a = rnd.random() * math.tau
    for dy in (20, 26):
        add(math.cos(a) * 248, dy + 8, math.sin(a) * 223, (200, 205, 215), 0.6, "b")

# ---- ribbon spiral (red) + gold lights
for i in range(1800):
    f = i / 1800.0
    h = 35 + f * (TREE_H - 35) + 60 - 60
    a = f * math.tau * 4.5
    rr = radius_at(h) * 1.02 + 6
    add(math.cos(a) * rr, h + 60, math.sin(a) * rr, jitter((205, 40, 40), 25), 5.0 + f * 3.0, "r")
for i in range(260):
    f = i / 260.0
    h = 40 + f * (TREE_H - 40)
    a = f * math.tau * 8 + 1.3
    rr = radius_at(h) * 1.05 + 5
    add(math.cos(a) * rr, h + 60, math.sin(a) * rr, (255, 225, 120), 6.0 + f * 3.0, "l")

# ---- star
def star_pt(u, outer=34, inner=15):
    k = int(u * 10) % 10
    f = u * 10 - int(u * 10)
    def v(i):
        a = math.pi / 2 + i * math.pi / 5
        r = outer if i % 2 == 0 else inner
        return math.cos(a) * r, math.sin(a) * r
    (x1, y1), (x2, y2) = v(k), v(k + 1)
    return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
for _ in range(500):
    x, y = star_pt(rnd.random())
    s = rnd.random() ** 0.5
    add(x * s, TREE_H + 60 + 28 + y * s, rnd.uniform(-5, 5), jitter((255, 205, 60), 20), 6.5, "s")

# ---- ornaments (small clusters of coloured chars)
ORN = [(220, 50, 50), (60, 110, 220), (240, 190, 50), (230, 120, 190), (240, 240, 240), (60, 190, 200), (240, 130, 40)]
for k in range(95):
    h = rnd.uniform(40, TREE_H - 40)
    a = rnd.random() * math.tau
    rr = radius_at(h) * 0.98
    cx, cy, cz = math.cos(a) * rr, h + 60, math.sin(a) * rr
    col = rnd.choice(ORN)
    t = 9.0 + rnd.random() * 4.5
    for _ in range(40):
        d = [rnd.gauss(0, 1) for _ in range(3)]
        n = math.sqrt(sum(x * x for x in d)) or 1
        rad = 12
        add(cx + d[0] / n * rad, cy + d[1] / n * rad, cz + d[2] / n * rad, jitter(col, 18), t, "o")

# ---- gifts: cubes with surface points + ribbon cross
GIFTS = [(-175, 95, 55, (160, 60, 190), (240, 200, 60)), (-110, 130, 62, (40, 140, 60), (230, 60, 60)),
         (120, 110, 50, (200, 45, 45), (240, 220, 120)), (175, -20, 58, (50, 100, 210), (240, 220, 120)),
         (20, 190, 46, (230, 160, 40), (60, 100, 210)), (-40, -190, 52, (70, 160, 200), (230, 60, 60)),
         (-195, -60, 44, (210, 80, 140), (250, 240, 240))]
for gi, (gx, gz, s, col, rib) in enumerate(GIFTS):
    t0 = 7.0 + gi * 0.4
    base = 40
    for _ in range(900):
        face = rnd.randint(0, 4)
        u, v = rnd.uniform(-s, s) / 2, rnd.uniform(-s, s) / 2
        hs = s / 2
        if face == 0:   x, y, z = u, s, v
        elif face == 1: x, y, z = hs, (v + hs), u
        elif face == 2: x, y, z = -hs, (v + hs), u
        elif face == 3: x, y, z = u, (v + hs), hs
        else:           x, y, z = u, (v + hs), -hs
        c = col
        if abs(u) < s * 0.09 or (face in (0,) and abs(v) < s * 0.09):
            c = rib
        add(gx + x, base + y, gz + z, jitter(c, 18), t0, "g")
    for _ in range(40):   # bow
        a = rnd.random() * math.tau
        add(gx + math.cos(a) * s * .18, base + s + 4 + rnd.random() * 10, math.sin(a) * s * .18 + gz, rib, t0 + .2, "g")

pts.sort(key=lambda p: p[5])

# ---- snow
snow = [[rnd.random() * W, rnd.random() * H, rnd.uniform(.4, 1.6), rnd.uniform(0, 6.28)] for _ in range(180)]

def main():
    pygame.init()
    shot_times = None
    if "--shots" in sys.argv:
        import os
        os.environ["SDL_VIDEODRIVER"] = "dummy"
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Christmas Tree")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("couriernew,menlo,consolas,dejavusansmono,monospace", FONT_SIZE, bold=True)
    cache = {}
    def glyph(ch, col):
        q = (ch, col[0] // 16, col[1] // 16, col[2] // 16)
        s = cache.get(q)
        if s is None:
            s = font.render(ch, True, (q[1] * 16 + 8, q[2] * 16 + 8, q[3] * 16 + 8)).convert_alpha()
            cache[q] = s
        return s

    def draw(t, rot):
        screen.fill((2, 3, 6))
        # snow
        for s in snow:
            y = (s[1] + t * 28 * s[2]) % H
            x = (s[0] + math.sin(t * .8 + s[3]) * 12) % W
            v = int(120 + 100 * s[2] / 1.6)
            pygame.draw.circle(screen, (v, v, v + 10), (int(x), int(y)), 1 if s[2] < 1.1 else 2)
        ca, sa = math.cos(rot), math.sin(rot)
        cx, cy = W / 2, H - 150
        tilt = 0.30       # look down a little so the round base shows
        ct, st = math.cos(tilt), math.sin(tilt)
        draw_list = []
        for x, y, z, col, ch, ta, kind in pts:
            age = t - ta
            if age < 0:
                continue
            grow = min(1.0, age / 1.2) if kind not in ("t",) else 1.0
            yy = y
            if kind == "t":
                # branches unfold: tree rises + widens over ~4s
                gp = min(1.0, t / 5.0)
                gp = 1 - (1 - gp) ** 3
                if y - 60 > gp * TREE_H + 10:
                    continue
            xr = x * ca + z * sa
            zr = -x * sa + z * ca
            y2 = yy * ct + zr * st
            z2 = -yy * st + zr * ct
            persp = 900.0 / (900.0 + z2)
            sx = cx + xr * persp
            sy = cy - y2 * persp
            if kind in ("o", "g") and age < 0.5:
                sy -= (0.5 - age) * 80          # pop in from above
            draw_list.append((z2, sx, sy, ch, col, kind, age))
        draw_list.sort(key=lambda d: -d[0])
        tw = t * 3
        for z2, sx, sy, ch, col, kind, age in draw_list:
            c = col
            if kind in ("l", "s", "o") and t > 10:
                k = 0.75 + 0.25 * math.sin(tw + sx * .13 + sy * .07)
                c = (int(col[0] * k), int(col[1] * k), int(col[2] * k))
            elif t > 6:
                pass
            shade = 0.72 + 0.28 * max(0.0, min(1.0, (-z2 + 250) / 500))
            c = (int(c[0] * shade), int(c[1] * shade), int(c[2] * shade))
            screen.blit(glyph(ch, c), (sx - 4, sy - 6))
        # star glow
        if t > 6.5:
            g = pygame.Surface((160, 160), pygame.SRCALPHA)
            a = int(40 + 20 * math.sin(t * 3))
            for rr_, aa in ((75, a // 4), (55, a // 3), (35, a // 2)):
                pygame.draw.circle(g, (255, 210, 90, aa), (80, 80), rr_)
            st_y = cy - ((TREE_H + 88) * ct) * 900 / (900 + (-(TREE_H + 88) * st))
            screen.blit(g, (cx - 80, st_y - 80))

    if "--shots" in sys.argv:
        for ts in (1.0, 2.5, 4.5, 6.0, 8.0, 10.0, 12.5, 15.5):
            draw(ts, 0.0 + ts * 0.25)
            pygame.image.save(screen, f"shot_{ts:04.1f}.png")
        return

    t0 = pygame.time.get_ticks() / 1000.0
    rot, paused, last = 0.0, False, t0
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                return
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                t0 = pygame.time.get_ticks() / 1000.0
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                paused = not paused
        now = pygame.time.get_ticks() / 1000.0
        if not paused:
            rot += (now - last) * 0.25
        last = now
        draw(now - t0 - 0.5, rot)
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
