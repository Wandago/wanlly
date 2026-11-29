"""Sets, built in depth layers for parallax. Each returns {layer: (w, h, svg_body)}."""
import numpy as np

from kit import (INK, INK_FINE, COBALT, COBALT_DK, SKIN_SH, SKIN_LT, LILAC, GOLD, RED, SALMON, SKY_DAY,
                 ink, ink_loop, blob, shape, ellipse_pts, ticks, dots, dash_rows, cracks, sparkle, rng)

SET_W, SET_H = 1400, 2400


def hut_night():
    W, H = SET_W, SET_H
    # ---- back: curved mud wall, lamp-light patch with hard diagonal edges, doorway with moon
    b = f'<rect width="{W}" height="{H}" fill="{COBALT}"/>'
    # doorway (left) - night sky, moon with soft halo, tree silhouette
    door = [(70, 760), (110, 560), (230, 470), (350, 560), (390, 760), (390, 1560), (70, 1560)]
    b += blob(door, COBALT_DK, "hut:door", jit=1.5)
    for r_, op in ((120, .10), (85, .16), (60, .22)):
        b += blob(ellipse_pts(250, 700, r_, r_, 18), LILAC, f"hut:halo{r_}", jit=1, opacity=op)
    b += shape(ellipse_pts(250, 700, 38, 38, 16), LILAC, "hut:moon", w=3)
    b += blob([(90, 1560), (110, 1100), (150, 1010), (200, 1080), (230, 980), (270, 1060), (300, 1000),
               (340, 1100), (380, 1560)], "#141c44", "hut:bush", jit=2)
    b += ink_loop(door, 5, "hut:doorline")
    # lamp-light patch on the wall: salmon, cut by hard diagonals
    lit = [(470, 520), (1400, 380), (1400, 1720), (560, 1600), (430, 1180)]
    b += blob(lit, SALMON, "hut:lit", jit=2, smooth=False)
    b += blob([(1400, 380), (1400, 760), (980, 640)], COBALT, "hut:litcut", jit=1, smooth=False)
    # mud plaster texture: ticks + plaster cracks
    b += ticks([(0, 400), (W, 400), (W, 1700), (0, 1700)], 260, "hut:mud", length=8, w=1.8,
               color=INK_FINE, angle=0, spread=.6)
    b += cracks((560, 1250), (.6, .4), 160, "hut:wc1", branches=2, w=2.4)
    b += cracks((1250, 900), (-.4, 1), 140, "hut:wc2", branches=2, w=2.2)
    # thatch roof band with radiating rafters
    roof = [(0, 0), (W, 0), (W, 420), (W * .5, 520), (0, 420)]
    b += blob(roof, "#26346f", "hut:roof", jit=1.5, smooth=False)
    b += dash_rows((0, 40), (W, 40), 17, 22, "hut:thatch", dash=12, step=26, w=2.6, color=COBALT)
    for i in range(9):
        x = -100 + i * 200
        ey = 420 + 100 * (1 - abs(x - W * .5) / (W * .5))
        b += ink([(W * .5, -260), (x, ey)], 12, f"hut:raft{i}", taper=(.02, .02), swell=.15)
        b += ticks([(W * .5 - 4, -200), (W * .5 + 4, -200), (x + 4, ey), (x - 4, ey)], 6, f"hut:rg{i}",
                   length=10, w=1.4, color=COBALT, spread=.1)
    b += ink([(0, 420), (W * .5, 522), (W, 420)], 6, "hut:eave", taper=(.02, .02))
    # floor line
    b += ink([(0, 1700), (W * .5, 1720), (W, 1700)], 5, "hut:floorline", taper=(.02, .02))

    # ---- mid: floor with woven mat and a clay pot
    m = f'<rect y="1700" width="{W}" height="{H - 1700}" fill="{COBALT_DK}"/>'
    m += blob([(560, 1700), (1400, 1700), (1400, 2400), (760, 2400)], "#2a3b86", "hut:floorlit", jit=2,
              smooth=False)
    mat = [(260, 1830), (1180, 1800), (1300, 2150), (160, 2190)]
    m += shape(mat, GOLD, "hut:mat", w=4.4, jit=1.5, smooth=False)
    m += blob([(260, 1830), (700, 1815), (620, 2170), (160, 2190)], "#b9781c", "hut:matsh", jit=1, smooth=False)
    for k in range(12):
        m += dash_rows((250 + k * 2, 1850 + k * 28), (1190 + k * 9, 1822 + k * 28), 1, 0, f"hut:weave{k}",
                       dash=12, step=24, w=2.2, color=INK_FINE)
    pot = [(1040, 1560), (1160, 1560), (1220, 1660), (1190, 1760), (1010, 1760), (980, 1660)]
    m += shape(pot, "#8a4a2a", "hut:pot", w=4.4)
    m += blob([(1045, 1570), (1090, 1570), (1060, 1700), (1000, 1680)], SKIN_LT, "hut:potlit", jit=.8)
    m += dash_rows((1000, 1640), (1200, 1640), 2, 14, "hut:potband", dash=7, step=14, w=2.2)
    return {"back": (W, H, b), "mid": (W, H, m)}


def battle_day():
    W, H = SET_W, SET_H
    s = f'<rect width="{W}" height="{H}" fill="{SKY_DAY}"/>'
    for i, (cx, cy, rx) in enumerate(((300, 520, 160), (1050, 380, 210), (800, 760, 120))):
        cl = [(cx - rx, cy), (cx - rx * .6, cy - 60), (cx - rx * .1, cy - 90), (cx + rx * .4, cy - 70),
              (cx + rx, cy), (cx + rx * .5, cy + 30), (cx - rx * .5, cy + 30)]
        s += shape(cl, LILAC, f"bd:cloud{i}", w=3.4, jit=2)
        s += blob([(cx - rx * .8, cy + 5), (cx + rx * .9, cy + 5), (cx + rx * .5, cy + 28), (cx - rx * .5, cy + 28)],
                  "#c7b8dc", f"bd:cloudsh{i}", jit=1)
    hills = [(0, 1250), (200, 1120), (420, 1180), (640, 1060), (900, 1150), (1150, 1050), (1400, 1140),
             (1400, 1500), (0, 1500)]
    h = blob(hills, COBALT, "bd:hills", jit=2)
    h += blob([(0, 1250), (200, 1120), (300, 1150), (180, 1250)], "#5b74c4", "bd:hillslit", jit=1, smooth=False)
    h += ink_loop(hills, 4, "bd:hillsline")
    # acacia
    h += ink([(1150, 1300), (1160, 1180), (1140, 1100)], 12, "bd:trunk", taper=(0, .5))
    h += blob([(1000, 1110), (1100, 1060), (1260, 1060), (1320, 1110), (1180, 1125), (1060, 1125)], "#1d2a66",
              "bd:canopy", jit=2)
    g = blob([(0, 1400), (W, 1360), (W, H), (0, H)], GOLD, "bd:ground", jit=2, smooth=False)
    g += blob([(700, 1380), (W, 1360), (W, H), (1000, H)], "#c98a24", "bd:groundsh", jit=2, smooth=False)
    g += ticks([(0, 1420), (W, 1380), (W, H), (0, H)], 220, "bd:grass", length=12, w=2.2,
               angle=-np.pi / 2, spread=.35, color=INK_FINE)
    # dust clouds
    for i, (cx, cy) in enumerate(((240, 1500), (1180, 1540))):
        g += blob(ellipse_pts(cx, cy, 190, 70, 14), "#f1d9a6", f"bd:dust{i}", jit=4, opacity=.7)
    return {"sky": (W, H, s), "hills": (W, H, h), "ground": (W, H, g)}
