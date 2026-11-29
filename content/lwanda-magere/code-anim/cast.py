"""Original cast for the Lwanda Magere test scene, drawn with kit.py.

Each function returns an SVG body string in its own local canvas.
Heads: one drawing per expression, same seeds so only the changed parts move.
"""
import numpy as np

from kit import (INK, INK_FINE, COBALT, COBALT_DK, SKIN, SKIN_SH, SKIN_LT, LILAC, GOLD, RED,
                 ink, ink_loop, blob, shape, ellipse_pts, ticks, dots, dash_rows, cracks,
                 sparkle, catmull, path_d)

HEAD_W, HEAD_H = 600, 760   # bride head canvas
LW_HEAD_W, LW_HEAD_H = 600, 880


# ============================================================ shared face parts
def eye(cx, cy, w, h, seed, mode="open", lid=0.45, look=(0, 0), pupil=0.34,
        wing=False, lash=5.0, bags=1, flip=False):
    """Small hooded eye: lilac white, heavy lid, thick lash line.

    mode: open | closed | squint | disc (shock) | narrow (anger)
    """
    s = -1 if flip else 1
    out = ""
    if mode == "closed":
        out += ink([(cx - w / 2, cy - h * .05), (cx, cy + h * .22), (cx + w / 2, cy - h * .05)],
                   lash, seed + ":lc", taper=(.25, .25))
        if wing:
            out += ink([(cx + s * w / 2 - s * 4, cy - h * .05), (cx + s * w * .78, cy - h * .38)],
                       lash * .8, seed + ":wc", taper=(.1, .9))
    else:
        if mode == "disc":
            r_ = max(w, h) * .55
            white = ellipse_pts(cx, cy, r_, r_ * .95, 18)
            out += shape(white, LILAC, seed + ":w", w=3.2, jit=.6)
            out += f'<circle cx="{cx + look[0] * 2:.1f}" cy="{cy + look[1] * 2:.1f}" r="{r_ * .12:.1f}" fill="{INK}"/>'
            return out
        hh = h * (0.55 if mode == "narrow" else 0.8 if mode == "squint" else 1.0)
        white = [(cx - w / 2, cy), (cx - w * .25, cy - hh * .5), (cx + w * .2, cy - hh * .55),
                 (cx + w / 2, cy - hh * .05), (cx + w * .2, cy + hh * .45), (cx - w * .25, cy + hh * .4)]
        out += blob(white, LILAC, seed + ":w", jit=.4)
        pr = h * pupil * (0.6 if mode == "narrow" else 1)
        out += f'<circle cx="{cx + look[0]:.1f}" cy="{cy + hh * .08 + look[1]:.1f}" r="{pr:.1f}" fill="{INK}"/>'
        out += f'<circle cx="{cx + look[0] - pr * .35:.1f}" cy="{cy + hh * .08 + look[1] - pr * .35:.1f}" r="{pr * .25:.1f}" fill="{LILAC}"/>'
        # heavy lid covering the top of the eye
        lf = lid if mode != "narrow" else 0.62
        ly = cy - hh * .55 + hh * 1.0 * lf
        lidp = [(cx - w * .62, cy - hh * .2), (cx - w * .3, cy - hh * .95), (cx + w * .3, cy - hh * 1.0),
                (cx + w * .62, cy - hh * .15), (cx + w * .45, ly), (cx, ly + hh * .06), (cx - w * .45, ly)]
        out += blob(lidp, SKIN_LT, seed + ":lid", jit=.3)
        out += ink([(cx - w * .55, ly - hh * .02), (cx - w * .1, ly + hh * .08), (cx + w * .3, ly + hh * .04),
                    (cx + w * .56, ly - hh * .1)], lash, seed + ":lash", taper=(.15, .3))
        out += ink([(cx - w * .45, cy - hh * .85), (cx, cy - hh * 1.02), (cx + w * .45, cy - hh * .8)],
                   2.0, seed + ":fold", color=INK_FINE, taper=(.4, .4))
        out += ink([(cx - w * .45, cy + hh * .38), (cx, cy + hh * .58), (cx + w * .42, cy + hh * .36)],
                   2.4, seed + ":low", taper=(.3, .3))
        if wing:
            out += ink([(cx + s * w * .5, ly - hh * .1), (cx + s * w * .85, ly - hh * .55)],
                       lash * .9, seed + ":wing", taper=(.05, .9))
    for b in range(bags):
        yy = cy + h * (0.75 + 0.28 * b)
        out += ink([(cx - w * .4, yy), (cx, yy + h * .18), (cx + w * .4, yy - h * .02)],
                   1.8, f"{seed}:bag{b}", color=INK_FINE, taper=(.4, .4), opacity=.85)
    return out


def teeth_row(x0, x1, ytop, h, n, seed, down=True, gums=False):
    out = ""
    if gums:
        g = [(x0, ytop - h * .35), (x1, ytop - h * .35), (x1, ytop + 2), (x0, ytop + 2)]
        out += blob(g, RED, seed + ":gum", jit=.3)
    ws = (x1 - x0) / n
    for i in range(n):
        xa = x0 + i * ws
        mid = 1 - abs((i + .5) / n - .5) * .6
        hh = h * mid
        y2 = ytop + hh if down else ytop - hh
        pts = [(xa + 1, ytop), (xa + ws - 1, ytop), (xa + ws - 1.5, y2), (xa + ws / 2, y2 + (2 if down else -2)),
               (xa + 1.5, y2)]
        out += shape(pts, LILAC, f"{seed}:t{i}", w=1.8, jit=.25, smooth=False)
    return out


def open_mouth(cx, cy, w, h, seed, teeth_top=True, teeth_bot=True, tongue=True, lipcol=SKIN_SH):
    """Fully drawn open mouth: lip rim, dark interior, tongue, teeth one by one."""
    outer = ellipse_pts(cx, cy, w / 2, h / 2, 18)
    out = shape(outer, lipcol, seed + ":lip", w=3.6, jit=.6)
    inner = ellipse_pts(cx, cy + h * .04, w * .42, h * .38, 16)
    out += blob(inner, INK, seed + ":in", jit=.4)
    if tongue:
        tg = ellipse_pts(cx, cy + h * .25, w * .26, h * .15, 12)
        out += blob(tg, RED, seed + ":tg", jit=.4)
    if teeth_top:
        out += teeth_row(cx - w * .34, cx + w * .34, cy - h * .32, h * .2, 6, seed + ":tt", down=True)
    if teeth_bot:
        out += teeth_row(cx - w * .28, cx + w * .28, cy + h * .34, h * .14, 5, seed + ":tb", down=False)
    return out


# ============================================================ LWANDA
def lwanda_head(expr="neutral"):
    """Giant warrior: lumpy head, colossal jaw, features crowded in the middle,
    stone skin (granite speckle + branching cracks), single white plume."""
    drop = {"shock": 55, "anger": 18, "pain": 14, "joy": 22}.get(expr, 0)
    base = [(300, 112), (384, 116), (440, 150), (458, 230), (458, 320), (488, 400), (516, 480),
            (520, 570), (498, 640), (430, 690), (336, 708), (264, 708), (170, 690), (102, 640),
            (80, 570), (84, 480), (112, 400), (142, 320), (142, 230), (160, 150), (216, 116)]
    head = [(x, y + drop * max(0, (y - 430) / 248)) for x, y in base]
    jaw_y = 630 + drop * .7
    o = ""
    # ears
    for sx in (-1, 1):
        ex = 300 + sx * 168
        o += shape(ellipse_pts(ex, 385, 26, 40, 12), SKIN, f"lw:ear{sx}", w=4)
        o += ink([(ex - sx * 6, 365), (ex + sx * 6, 385), (ex - sx * 2, 405)], 2.2, f"lw:earin{sx}",
                 color=INK_FINE)
    o += blob(head, SKIN, "lw:head", jit=1.5)
    # light: lamp from the left - hard diagonal split
    lit = [(216, 122), (300, 116), (330, 122), (250, 330), (196, 480), (120, 640), (88, 570), (90, 480),
           (116, 400), (146, 320), (146, 230), (168, 160)]
    o += blob(lit, SKIN_LT, "lw:lit", jit=1.0)
    shade = [(488, 410), (516, 480), (520, 570), (498, 640), (430, 690), (350, 704), (440, 600), (476, 480)]
    shade = [(x, y + drop * max(0, (y - 430) / 248)) for x, y in shade]
    o += blob(shade, SKIN_SH, "lw:shade", jit=1.0)
    o += ink_loop(head, 5.0, "lw:outline")
    # scalp stubble + stone speckle + cracks
    o += dots([(230, 140), (370, 140), (420, 200), (180, 200)], 70, "lw:scalp", rad=1.4, color=INK_FINE)
    o += dots(head, 90, "lw:granite", rad=2.0, color=LILAC, opacity=.45)
    o += cracks((395, 190), (-.6, 1), 90, "lw:crk1", branches=2, w=2.4)
    o += cracks((165, 480), (.4, 1), 70, "lw:crk2", branches=2, w=2.2)
    o += cracks((420, 520), (-.3, 1), 60, "lw:crk3", branches=1, w=2.0)
    # forehead wrinkles follow the skull
    for i, yy in enumerate((230, 252)):
        o += ink([(245, yy + 6), (300, yy - 4), (355, yy + 6)], 2.0, f"lw:fw{i}", color=INK_FINE)
    # brows: one heavy black mass each, barbed
    by = {"anger": 302, "pain": 286, "shock": 262, "joy": 290}.get(expr, 292)
    tilt = {"anger": 16, "pain": -14, "shock": -4, "joy": -4}.get(expr, 4)
    for sx in (-1, 1):
        bx = 300 + sx * 46
        pts = [(bx - sx * 34, by - tilt), (bx, by - 10), (bx + sx * 36, by - 2 + (tilt * .2))]
        o += ink(pts, 24, f"lw:brow{sx}", taper=(.08, .3), swell=.2, wobble=.8)
        o += ticks([(bx - 38, by - 18), (bx + 38, by - 18), (bx + 38, by + 2), (bx - 38, by + 2)], 8,
                   f"lw:browt{sx}", length=7, w=2.4, angle=np.pi / 2 - sx * .5)
    # eyes - small, close together
    mode = {"blink": "closed", "shock": "disc", "anger": "narrow", "pain": "closed",
            "joy": "squint"}.get(expr, "open")
    for sx in (-1, 1):
        o += eye(300 + sx * 44, 328, 50, 26, f"lw:eye{sx}", mode=mode, lid=.5, bags=2,
                 look=(3, 0) if expr == "neutral" else (0, 0))
    if expr == "pain":  # squeeze lines
        for sx in (-1, 1):
            o += ink([(300 + sx * 74, 318), (300 + sx * 90, 312)], 2.4, f"lw:sq{sx}a")
            o += ink([(300 + sx * 74, 334), (300 + sx * 92, 340)], 2.4, f"lw:sq{sx}b")
    # nose: broad and flat; flare when angry
    fl = 10 if expr == "anger" else 0
    o += blob([(278, 348), (322, 348), (338 + fl, 392), (348 + fl, 410), (300, 418), (252 - fl, 410), (262 - fl, 392)],
              SKIN_LT, "lw:nosel", jit=.6)
    o += ink([(286, 350), (276, 392), (258 - fl, 404), (270 - fl, 418), (300, 412), (330 + fl, 418),
              (342 + fl, 404), (324, 392), (314, 352)], 4.2, "lw:nose", taper=(.3, .3))
    for sx in (-1, 1):
        o += blob(ellipse_pts(300 + sx * 18, 408, 7 + fl * .3, 4, 8), INK, f"lw:nost{sx}", jit=.3)
    # nose-to-jowl folds
    for sx in (-1, 1):
        o += ink([(300 + sx * 52, 402), (300 + sx * 72, 450), (300 + sx * 74, 500)], 3.0, f"lw:fold{sx}",
                 color=INK_FINE, taper=(.2, .6))
    # mouth
    my = 466 + drop * .45
    if expr in ("neutral", "blink"):
        o += blob([(256, my), (300, my - 6), (344, my), (330, my + 18), (300, my + 24), (270, my + 18)],
                  SKIN_SH, "lw:lips", jit=.4)
        o += ink([(252, my + 2), (280, my - 2), (300, my + 2), (322, my - 2), (348, my + 2)], 4.0, "lw:mline")
    elif expr == "shock":
        o += open_mouth(300, my + 26, 86, 92, "lw:m_shock")
    elif expr == "anger":
        o += blob([(244, my - 8), (356, my - 8), (350, my + 34), (250, my + 34)], INK, "lw:m_angr", jit=.5)
        o += teeth_row(252, 348, my - 6, 16, 7, "lw:at", down=True)
        o += teeth_row(256, 344, my + 32, 13, 6, "lw:ab", down=False)
        o += ink_loop([(244, my - 8), (356, my - 8), (350, my + 34), (250, my + 34)], 4.2, "lw:m_angr_o",
                      smooth=False)
    elif expr == "pain":
        pts = [(246, my + 10), (300, my - 10), (354, my + 10), (330, my + 30), (270, my + 30)]
        o += blob(pts, INK, "lw:m_pain", jit=.4)
        o += teeth_row(258, 342, my - 2, 14, 7, "lw:pt", down=True)
        o += ink_loop(pts, 4.0, "lw:m_pain_o")
    elif expr == "joy":
        pts = [(232, my - 12), (300, my - 4), (368, my - 12), (340, my + 34), (300, my + 46), (260, my + 34)]
        o += blob(pts, INK, "lw:m_joy", jit=.4)
        o += teeth_row(250, 350, my - 6, 18, 8, "lw:jt", down=True, gums=True)
        o += blob(ellipse_pts(300, my + 30, 28, 9, 10), RED, "lw:jtg", jit=.3)
        o += ink_loop(pts, 4.2, "lw:m_joy_o")
        for sx in (-1, 1):  # cheeks push up
            o += ink([(300 + sx * 78, my - 30), (300 + sx * 84, my - 6)], 3.0, f"lw:jc{sx}", color=INK_FINE)
    # stubble: bristles on the jaw
    jaw_poly = [(130, 520 + drop * .4), (470, 520 + drop * .4), (480, jaw_y + 10), (336, 698 + drop),
                (264, 698 + drop), (120, jaw_y + 10)]
    o += ticks(jaw_poly, 120, "lw:stub", length=6, w=1.9, angle=np.pi / 2, spread=.35)
    # pores on cheeks
    for sx in (-1, 1):
        o += dots(ellipse_pts(300 + sx * 110, 420, 40, 36, 10), 22, f"lw:pore{sx}", rad=1.3, color=INK_FINE)
    # plume
    o += plume(300, 118)
    return f'<g transform="translate(0,90)">{o}</g>'  # head canvas 600x880


def plume(x, y):
    spine = [(x, y + 6), (x + 6, y - 60), (x + 30, y - 120), (x + 70, y - 160)]
    body = [(x - 6, y), (x - 22, y - 60), (x - 8, y - 120), (x + 40, y - 175), (x + 92, y - 170),
            (x + 60, y - 130), (x + 32, y - 70), (x + 14, y - 10)]
    o = shape(body, LILAC, "pl:body", w=3.4, jit=1.2)
    o += ink(spine, 2.4, "pl:spine", color=INK_FINE)
    c = catmull(spine)
    for i in range(4, len(c) - 2, 3):
        px, py = c[i]
        o += ink([(px, py), (px - 18, py - 4)], 1.6, f"pl:b{i}", color=INK_FINE, taper=(.1, .6))
        o += ink([(px, py), (px + 16, py + 6)], 1.6, f"pl:c{i}", color=INK_FINE, taper=(.1, .6))
    o += shape(ellipse_pts(x, y + 4, 12, 8, 10), GOLD, "pl:clip", w=2.4)
    return o


def lwanda_torso():
    """Bare-chested torso + arms, canvas 1000x1100, neck socket at (500, 120)."""
    o = ""
    neck = [(400, 60), (600, 60), (640, 190), (360, 190)]
    o += shape(neck, SKIN, "lt:neck", w=5)
    body = [(360, 170), (500, 185), (640, 170), (800, 210), (900, 300), (930, 420), (900, 520),
            (840, 560), (790, 760), (730, 940), (500, 980), (270, 940), (210, 760), (160, 560),
            (100, 520), (70, 420), (100, 300), (200, 210)]
    o += blob(body, SKIN, "lt:body", jit=2)
    lit = [(200, 215), (360, 180), (480, 190), (380, 360), (300, 560), (230, 760), (170, 560), (100, 510),
           (78, 420), (105, 305)]
    o += blob(lit, SKIN_LT, "lt:lit", jit=1.5)
    shade = [(840, 560), (790, 760), (730, 940), (620, 965), (720, 700), (780, 540), (900, 520)]
    o += blob(shade, SKIN_SH, "lt:shade", jit=1.5)
    o += ink_loop(body, 5.5, "lt:outline")
    o += blob([(400, 175), (600, 175), (590, 205), (500, 225), (410, 205)], SKIN_SH, "lt:neckshade", jit=.6)
    # pecs, sternum, belly - structure lines
    o += ink([(270, 300), (380, 270), (480, 300), (490, 420), (420, 470), (300, 450), (250, 380)], 4.0,
             "lt:pecL", taper=(.1, .4))
    o += ink([(730, 300), (620, 270), (520, 300), (510, 420), (580, 470), (700, 450), (750, 380)], 4.0,
             "lt:pecR", taper=(.1, .4))
    for i, yy in enumerate((560, 650, 740)):
        o += ink([(420, yy), (500, yy + 14), (580, yy)], 3.2, f"lt:abs{i}", color=INK_FINE)
    o += ink([(500, 480), (500, 820)], 3.0, "lt:linea", color=INK_FINE, taper=(.3, .3))
    # shoulder deltoids
    o += ink([(110, 320), (200, 250), (300, 240)], 3.4, "lt:deltL", color=INK_FINE)
    o += ink([(890, 320), (800, 250), (700, 240)], 3.4, "lt:deltR", color=INK_FINE)
    # stone: speckle + cracks across chest and shoulders
    o += dots(body, 260, "lt:granite", rad=2.2, color=LILAC, opacity=.45)
    o += ticks(body, 90, "lt:pores", length=5, w=1.7, color=INK_FINE)
    o += cracks((330, 300), (.4, 1), 170, "lt:c1", branches=3, w=3.0)
    o += cracks((690, 330), (-.3, 1), 150, "lt:c2", branches=3, w=2.8)
    o += cracks((160, 330), (.2, 1), 120, "lt:c3", branches=2, w=2.4)
    o += cracks((840, 330), (-.2, 1), 110, "lt:c4", branches=2, w=2.4)
    # wrap at waist (red), with dash-row pattern
    wrap = [(250, 900), (750, 900), (790, 1100), (210, 1100)]
    o += shape(wrap, RED, "lt:wrap", w=5)
    o += dash_rows((262, 935), (738, 935), 2, 18, "lt:wrapd", dash=9, step=16, w=2.6, color=INK)
    o += ink([(500, 905), (480, 1000), (510, 1095)], 3.0, "lt:wrapfold", color=INK_FINE)
    return o


def lwanda_arm(side=1):
    """Upper arm + forearm hanging, canvas 300x800, shoulder pivot at (150, 60)."""
    s = side
    o = ""
    arm = [(70, 40), (230, 40), (250, 300), (230, 520), (210, 640), (90, 640), (70, 520), (50, 300)]
    o += blob(arm, SKIN, f"la:{s}:arm", jit=1.5)
    lit = [(70, 40), (140, 40), (110, 300), (100, 600), (80, 600), (55, 300)] if s < 0 else \
          [(160, 40), (230, 40), (248, 300), (225, 600), (200, 600), (190, 300)]
    o += blob(lit, SKIN_LT, f"la:{s}:lit", jit=1)
    o += ink_loop(arm, 5, f"la:{s}:o")
    o += shape([(55, 230), (245, 230), (248, 262), (52, 262)], GOLD, f"la:{s}:band", w=3, smooth=False)
    o += dash_rows((62, 246), (240, 246), 1, 0, f"la:{s}:bandd", dash=5, step=12, w=2)
    o += ink([(150, 360), (140, 420), (150, 470)], 3, f"la:{s}:elb", color=INK_FINE)
    o += dots(arm, 60, f"la:{s}:gr", rad=2, color=LILAC, opacity=.45)
    o += cracks((150, 120), (s * .2, 1), 110, f"la:{s}:crk", branches=2, w=2.4)
    o += fist(150, 650, f"la:{s}:fist", lit=(s < 0))
    return o


def fist(cx, cy, seed, lit=True, ring=False):
    """Padded fist: knuckle bumps, crease ticks, short dark nails."""
    col = SKIN_LT if lit else SKIN
    o = ""
    pts = [(cx - 70, cy - 30), (cx + 70, cy - 30), (cx + 82, cy + 40), (cx + 60, cy + 95), (cx - 60, cy + 95),
           (cx - 82, cy + 40)]
    o += shape(pts, col, seed + ":palm", w=4.4)
    for i in range(4):
        fx = cx - 54 + i * 36
        knuck = ellipse_pts(fx, cy + 72, 19, 24, 10)
        o += shape(knuck, col, f"{seed}:k{i}", w=3.4, jit=.6)
        o += ink([(fx - 8, cy + 56), (fx - 2, cy + 62)], 2, f"{seed}:kc{i}", color=INK_FINE)
        o += blob(ellipse_pts(fx + 2, cy + 90, 8, 4, 8), INK_FINE, f"{seed}:n{i}", jit=.2)
    o += ink([(cx - 70, cy + 10), (cx - 30, cy + 36), (cx + 10, cy + 30)], 4, seed + ":thumb")
    if ring:
        o += shape([(cx - 3, cy + 48), (cx + 22, cy + 48), (cx + 22, cy + 60), (cx - 3, cy + 60)], GOLD,
                   seed + ":ring", w=2, smooth=False)
    return o


# ============================================================ THE BRIDE
def bride_head(expr="neutral"):
    """Lang'o bride: tall oval head, cropped hair cap, beaded headband, coil earrings,
    winged lash line. Canvas 600x760, neck socket at (300, 700)."""
    drop = {"shock": 34, "fear": 14}.get(expr, 0)
    base = [(300, 150), (380, 162), (432, 220), (448, 310), (446, 400), (430, 480), (398, 560),
            (350, 620), (300, 640), (250, 620), (202, 560), (170, 480), (154, 400), (152, 310),
            (168, 220), (220, 162)]
    head = [(x, y + drop * max(0, (y - 480) / 160)) for x, y in base]
    o = ""
    # earrings behind? no - ears then coils over
    for sx in (-1, 1):
        ex = 300 + sx * 150
        o += shape(ellipse_pts(ex, 410, 18, 30, 10), SKIN, f"br:ear{sx}", w=3.4)
    o += blob(head, SKIN, "br:head", jit=1.0)
    lit = [(220, 165), (300, 152), (320, 160), (250, 330), (215, 470), (178, 470), (158, 400), (160, 300), (176, 225)]
    o += blob(lit, SKIN_LT, "br:lit", jit=.8)
    sh = [(440, 400), (430, 480), (400, 560), (352, 618), (330, 626), (390, 520), (420, 420)]
    o += blob([(x, y + drop * max(0, (y - 480) / 160)) for x, y in sh], SKIN_SH, "br:sh", jit=.8)
    o += ink_loop(head, 4.2, "br:outline")
    # cropped hair cap
    hair = [(160, 300), (166, 220), (218, 156), (300, 138), (382, 156), (434, 220), (440, 300),
            (420, 270), (380, 236), (300, 224), (220, 236), (180, 270)]
    o += shape(hair, INK, "br:hair", w=3)
    o += ticks(hair, 60, "br:hairt", length=6, w=1.6, angle=np.pi / 2, spread=.3, color=COBALT)
    # beaded headband
    band_y = 250
    for i in range(13):
        t = i / 12
        bx = 178 + t * 244
        by = band_y - 26 * np.sin(np.pi * t) + 8
        col = GOLD if i % 2 == 0 else COBALT
        o += shape(ellipse_pts(bx, by, 9, 8, 8), col, f"br:bead{i}", w=2, jit=.3)
    # cheekbones (light catches)
    for sx in (-1, 1):
        o += blob(ellipse_pts(300 + sx * 92, 430, 34, 14, 10, rot=-sx * .4), SKIN_LT, f"br:cheek{sx}", jit=.5)
        o += ink([(300 + sx * 120, 452), (300 + sx * 84, 470)], 2.2, f"br:cheekl{sx}", color=INK_FINE)
    # brows
    tilt = {"smug": (8, -10), "cold": (10, 10), "shock": (-14, -14), "fear": (-14, -14)}.get(expr, (0, 0))
    for j, sx in enumerate((-1, 1)):
        bx = 300 + sx * 62
        tl = tilt[j]
        o += ink([(bx - sx * 30, 318 - tl * .3), (bx, 306 - (tl if sx < 0 else 0) * .5), (bx + sx * 34, 312 + tl)],
                 6.5, f"br:brow{sx}", taper=(.2, .6))
    mode = {"blink": "closed", "shock": "disc", "fear": "disc", "cold": "narrow", "smug": "squint"}.get(expr, "open")
    for sx in (-1, 1):
        o += eye(300 + sx * 58, 352, 62, 30, f"br:eye{sx}", mode=mode, lid=.42, wing=True, lash=6.5,
                 bags=1, flip=(sx < 0), look=(-4, 0) if expr in ("smug", "cold") else (0, 0))
    # nose: narrow, small
    o += ink([(296, 372), (288, 430), (280, 446), (300, 452), (320, 446)], 3.4, "br:nose", taper=(.3, .3))
    o += blob(ellipse_pts(290, 446, 5, 3, 6), INK, "br:nos1", jit=.2)
    o += blob(ellipse_pts(312, 446, 5, 3, 6), INK, "br:nos2", jit=.2)
    # mouth
    my = 506 + drop * .4
    if expr in ("neutral", "blink"):
        up = [(258, my), (284, my - 10), (300, my - 5), (316, my - 10), (342, my), (300, my + 6)]
        lo = [(262, my + 2), (338, my + 2), (322, my + 22), (300, my + 26), (278, my + 22)]
        o += shape(lo, SKIN_SH, "br:lipl", w=2.6, jit=.3)
        o += shape(up, SKIN_SH, "br:lipu", w=2.6, jit=.3)
        o += blob(ellipse_pts(296, my + 12, 12, 4, 8), SKIN_LT, "br:liphl", jit=.2)
    elif expr == "smug":
        o += shape([(262, my + 4), (300, my - 2), (346, my - 12), (330, my + 14), (300, my + 20), (276, my + 16)],
                   SKIN_SH, "br:smug", w=2.8, jit=.3)
        o += ink([(258, my + 6), (300, my + 4), (350, my - 14)], 3.6, "br:smugl")
        o += ink([(352, my - 16), (360, my - 24)], 2.6, "br:dimple", color=INK_FINE)
    elif expr == "cold":
        o += shape([(266, my), (334, my), (322, my + 16), (278, my + 16)], SKIN_SH, "br:cold", w=2.6, jit=.3)
        o += ink([(262, my + 2), (338, my + 2)], 3.8, "br:coldl")
    elif expr in ("shock", "fear"):
        o += open_mouth(300, my + 18, 52 if expr == "fear" else 64, 54 if expr == "fear" else 74,
                        f"br:m_{expr}", teeth_bot=False)
    # pores, light freckle ticks
    o += dots(ellipse_pts(300, 450, 120, 50, 10), 30, "br:pores", rad=1.1, color=INK_FINE, opacity=.8)
    # coil earrings
    for sx in (-1, 1):
        ex = 300 + sx * 156
        for k in range(4):
            o += ink_loop(ellipse_pts(ex, 452 + k * 16, 16, 7, 12), 4.2, f"br:coil{sx}{k}", color=GOLD)
            o += ink([(ex - 16, 452 + k * 16), (ex + 16, 452 + k * 16 + 2)], 1.6, f"br:coilk{sx}{k}", color=INK)
    return o


def bride_body():
    """Full body standing, canvas 700x1500. Neck socket at (350, 120). Right arm separate."""
    o = ""
    neck = [(318, 40), (382, 40), (392, 190), (308, 190)]
    o += shape(neck, SKIN, "bb:neck", w=4)
    o += blob([(318, 50), (345, 48), (330, 190), (310, 190)], SKIN_LT, "bb:neckl", jit=.5)
    # left arm (hanging, lit side)
    arm = [(222, 205), (272, 215), (262, 520), (246, 760), (200, 760), (198, 520)]
    o += shape(arm, SKIN_LT, "bb:armL", w=4)
    for k in range(3):
        o += ink_loop(ellipse_pts(226, 640 + k * 14, 30, 8, 12), 4, f"bb:bang{k}", color=GOLD)
    o += hand_open(222, 790, "bb:handL", lit=True)
    armR = [(430, 215), (480, 205), (502, 520), (500, 760), (455, 760), (440, 520)]
    o += shape(armR, SKIN, "bb:armR", w=4)
    o += hand_open(478, 790, "bb:handR", lit=False)
    # wrap dress, saffron, draped over one shoulder, to the ankles with a slit
    dress = [(225, 205), (300, 190), (470, 200), (500, 260), (480, 520), (520, 900), (560, 1360),
             (420, 1380), (380, 980), (350, 1000), (320, 1380), (160, 1360), (200, 900), (230, 520)]
    o += shape(dress, GOLD, "bb:dress", w=4.6, jit=1.2)
    # cobalt shadow folds with hard diagonal edges
    o += blob([(470, 260), (480, 520), (520, 900), (556, 1355), (470, 1370), (440, 900), (420, 520)],
              "#b9781c", "bb:dsh", jit=1)
    for i, (a, b) in enumerate((((300, 300), (420, 640)), ((260, 640), (300, 1300)), ((420, 700), (470, 1300)))):
        o += ink([a, ((a[0] + b[0]) / 2 + 12, (a[1] + b[1]) / 2), b], 3, f"bb:fold{i}", color=INK_FINE)
    # medallion pattern on the cloth
    for i, (mx, my) in enumerate(((290, 760), (430, 820), (270, 1060), (450, 1120), (300, 1260))):
        o += ink_loop(ellipse_pts(mx, my, 22, 22, 12), 3, f"bb:med{i}", color=RED)
        o += dash_rows((mx - 12, my), (mx + 12, my), 1, 0, f"bb:medd{i}", dash=4, step=8, w=2, color=RED)
    # slit leg
    o += shape([(352, 1000), (380, 985), (400, 1380), (330, 1380)], SKIN, "bb:leg", w=4)
    # beaded waist belt
    o += shape([(228, 500), (482, 500), (484, 530), (226, 530)], RED, "bb:belt", w=3.2, smooth=False)
    o += dash_rows((236, 515), (476, 515), 1, 0, "bb:beltd", dash=5, step=11, w=2.4, color=GOLD)
    # broad beaded collar (cobalt, rows of dashes)
    col = [(250, 190), (450, 190), (468, 250), (420, 300), (350, 318), (280, 300), (232, 250)]
    o += shape(col, COBALT, "bb:collar", w=4)
    for k in range(4):
        o += dash_rows((250 + k * 6, 214 + k * 22), (450 - k * 6, 214 + k * 22), 1, 0, f"bb:colr{k}",
                       dash=5, step=11, w=2.2, color=LILAC, bend=10)
    # feet
    o += shape([(320, 1378), (400, 1378), (420, 1420), (300, 1420)], SKIN, "bb:feet", w=4)
    return o


def hand_open(cx, cy, seed, lit=True):
    col = SKIN_LT if lit else SKIN
    o = shape([(cx - 30, cy - 40), (cx + 30, cy - 40), (cx + 34, cy + 20), (cx - 34, cy + 20)], col, seed + ":p", w=3.6)
    for i in range(4):
        fx = cx - 24 + i * 16
        f = [(fx - 7, cy + 10), (fx + 7, cy + 10), (fx + 6, cy + 62 - abs(i - 1.5) * 8), (fx - 6, cy + 62 - abs(i - 1.5) * 8)]
        o += shape(f, col, f"{seed}:f{i}", w=2.8, jit=.3)
        o += blob(ellipse_pts(fx, cy + 56 - abs(i - 1.5) * 8, 4, 3, 6), INK_FINE, f"{seed}:nl{i}", jit=.1)
        o += ink([(fx - 4, cy + 32), (fx + 3, cy + 33)], 1.5, f"{seed}:cr{i}", color=INK_FINE)
    return o


def bride_arm_blade():
    """Forearm + hand gripping a blade, canvas 900x400, elbow pivot at (60, 200).
    The blade tip is at roughly (860, 175)."""
    o = ""
    arm = [(20, 160), (420, 150), (470, 175), (470, 245), (420, 260), (20, 250)]
    o += shape(arm, SKIN, "ab:arm", w=4.4)
    o += blob([(20, 162), (420, 152), (466, 176), (400, 190), (20, 190)], SKIN_LT, "ab:lit", jit=.6)
    for k in range(3):
        o += ink_loop(ellipse_pts(330 + k * 18, 205, 9, 50, 12), 4, f"ab:bang{k}", color=GOLD)
    # blade (iron) - cobalt-dark with lilac edge + sparkle
    blade = [(560, 168), (840, 160), (880, 175), (840, 190), (560, 192)]
    o += shape(blade, COBALT_DK, "ab:blade", w=3.2, jit=.3, smooth=False)
    o += ink([(570, 168), (850, 162)], 3, "ab:edge", color=LILAC, taper=(.1, .5))
    o += shape([(500, 150), (570, 150), (570, 210), (500, 210)], "#5c3a1e", "ab:handle", w=3.6, smooth=False)
    o += ticks([(505, 155), (565, 155), (565, 205), (505, 205)], 12, "ab:grain", length=8, w=1.6,
               angle=0, spread=.1, color=INK_FINE)
    # gripping fist (in shade - lamp is behind her)
    o += fist(520, 150, "ab:fist", lit=False, ring=True)
    o += sparkle(815, 163, 16, "ab:spk")
    return o


# ============================================================ PROPS
def spear(broken=False):
    """Canvas 1200x120; tip at right."""
    o = ""
    if not broken:
        o += shape([(20, 52), (980, 50), (980, 68), (20, 70)], "#6b4424", "sp:shaft", w=3.4, smooth=False)
        o += ticks([(30, 54), (970, 54), (970, 66), (30, 66)], 40, "sp:grain", length=10, w=1.5, angle=0,
                   spread=.05, color=INK_FINE)
        o += shape([(970, 40), (1150, 59), (970, 80), (990, 59)], COBALT_DK, "sp:tip", w=3.4, smooth=False)
        o += ink([(990, 56), (1130, 59)], 2.4, "sp:tipe", color=LILAC)
        o += shape([(950, 44), (990, 44), (990, 76), (950, 76)], GOLD, "sp:binding", w=2.6, smooth=False)
        o += dash_rows((952, 50), (952, 74), 3, -12, "sp:bind", dash=4, step=6, w=1.6)
    else:
        o += shape([(20, 52), (560, 50), (590, 40), (575, 60), (598, 72), (560, 70), (20, 70)], "#6b4424",
                   "sp:broken", w=3.4, smooth=False)
        o += ticks([(30, 54), (550, 54), (550, 66), (30, 66)], 22, "sp:bgrain", length=10, w=1.5, angle=0,
                   spread=.05, color=INK_FINE)
    return o


def oil_lamp():
    """Clay oil lamp with flame, canvas 300x300, flame tip ~ (150, 40)."""
    o = ""
    glow = ellipse_pts(150, 120, 120, 120, 20)
    o += blob(glow, GOLD, "lamp:glow", jit=2, opacity=.25)
    o += shape([(60, 200), (240, 200), (270, 230), (230, 270), (70, 270), (30, 230)], "#8a4a2a", "lamp:body", w=4)
    o += blob([(70, 205), (150, 205), (120, 230), (60, 240)], SKIN_LT, "lamp:lit", jit=.6)
    o += ticks([(60, 210), (240, 210), (230, 265), (70, 265)], 20, "lamp:tex", length=6, w=1.6, color=INK_FINE)
    o += shape([(140, 120), (165, 150), (160, 196), (138, 196), (132, 150)], GOLD, "lamp:flame", w=3)
    o += blob([(146, 150), (156, 165), (152, 192), (144, 192)], LILAC, "lamp:core", jit=.3)
    o += sparkle(178, 118, 18, "lamp:spk")
    return o


def shadow_profile():
    """Lwanda's shadow on the wall: head + shoulder in profile (facing left).
    Canvas 900x1100. Chest line for the cut ~ y 700."""
    pts = [(520, 120), (610, 130), (680, 190), (700, 290), (690, 380), (700, 470), (680, 560),
           (720, 610), (860, 680), (900, 760), (900, 1100), (180, 1100), (200, 820), (300, 700),
           (380, 640), (360, 600), (330, 560), (338, 540), (318, 520), (330, 500), (300, 470), (330, 440),
           (310, 418), (350, 380), (390, 340), (400, 280), (420, 190), (460, 140)]
    o = blob(pts, COBALT_DK, "shd:body", jit=1.5)
    # plume shadow
    o += blob([(540, 130), (520, 60), (560, 0), (620, -10), (590, 40), (575, 120)], COBALT_DK, "shd:plume", jit=1)
    return o


def blood_cut(progress=1.0, drip=1.0):
    """The cut across the shadow + drips. Canvas 900x1100, cut from (250,720) to (760,700)."""
    p0, p1 = np.array([250, 730]), np.array([760, 700])
    end = p0 + (p1 - p0) * progress
    o = ""
    if progress > .02:
        o += ink([p0, (p0 + end) / 2 + [0, 6], end], 9, "cut:line", color=RED, taper=(.05, .25), wobble=.4)
    xs = [320, 430, 540, 650]
    lens = [180, 260, 140, 220]
    for i, (x, L) in enumerate(zip(xs, lens)):
        tx = (x - p0[0]) / (p1[0] - p0[0])
        if progress < tx or drip <= 0:
            continue
        y0 = p0[1] + (p1[1] - p0[1]) * tx + 4
        l = L * min(1, drip * (1.2 - i * .1))
        if l < 4:
            continue
        o += ink([(x, y0), (x + 2, y0 + l * .5), (x - 1, y0 + l)], 8, f"cut:d{i}", color=RED, taper=(.05, .1))
        o += f'<circle cx="{x - 1}" cy="{y0 + l}" r="7" fill="{RED}"/>'
    return o
