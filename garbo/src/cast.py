"""Original cast for 'Garbo'.  Each lead is a cut-out rig:
   head_<expr>, body, arm poses.  Every part has a pivot.
Head coords: neck pivot at (0,0), head grows upward (negative y).
"""
from kit import *
from kit import _normals, _noise1

EXPR = {
    'neutral': dict(eye='neutral', bang=0.05, by=0, mouth='neutral', drop=0, flare=0, look=(0.2, 0)),
    'blink':   dict(eye='blink', bang=0.05, by=2, mouth='neutral', drop=0, flare=0, look=(0, 0)),
    'anger':   dict(eye='anger', bang=0.5, by=10, mouth='anger', drop=26, flare=1, look=(0, 0.2)),
    'smug':    dict(eye='smug', bang=-0.15, by=-4, mouth='smug', drop=0, flare=0, look=(0.6, 0), brow_raise=True),
    'joy':     dict(eye='smug', bang=-0.2, by=-8, mouth='joy', drop=34, flare=0, look=(0, 0)),
    'shock':   dict(eye='shock', bang=-0.25, by=-24, mouth='shock', drop=52, flare=0, look=(0, 0)),
    'fear':    dict(eye='fear', bang=-0.45, by=-14, mouth='grim', drop=0, flare=0, look=(-0.4, 0)),
    'grief':   dict(eye='sad', bang=-0.5, by=-6, mouth='grim', drop=0, flare=0, look=(0, 0.8)),
}


def jaw_warp(pts, mouth_y, chin_y, drop):
    out = []
    for x, y in pts:
        if y > mouth_y and drop:
            k = min(1.0, (y - mouth_y) / max(1, chin_y - mouth_y))
            out.append((x, y + drop * k))
        else:
            out.append((x, y))
    return out


def light_split(doc, poly, side=1, cut=0.0, color=None, ang=0.35):
    """Hard-edged shade on one side of a form (light from the other side)."""
    color = color or PAL['skin_d']
    poly = np.asarray(poly)
    cx = poly[:, 0].mean() + cut
    y0, y1 = poly[:, 1].min() - 50, poly[:, 1].max() + 50
    dx = (y1 - y0) * math.tan(ang)
    if side > 0:
        sh = [(cx + dx / 2, y0), (cx + 2000, y0), (cx + 2000, y1), (cx - dx / 2, y1)]
    else:
        sh = [(cx - dx / 2, y0), (cx - 2000, y0), (cx - 2000, y1), (cx + dx / 2, y1)]
    doc.group(lambda: doc.poly(np.array(sh), color), clip_pts=poly)


def wrinkle_lines(doc, ys, x0, x1, curve=6, w=1.9):
    for y in ys:
        fine(doc, [(x0, y + curve), ((x0 + x1) / 2, y), (x1, y + curve)], w=w)


def barbed(doc, pts, fill, line=3.0, barb=7, n=None, lc=INK):
    """Solid hair/moustache shape with barbed (spiky) edges."""
    c = catmull(pts, closed=True, step=3)
    nr = _normals(c)
    idx = range(0, len(c), max(2, len(c) // (n or 22)))
    sp = []
    for i in range(len(c)):
        sp.append(c[i])
        if i in idx:
            sp.append(c[i] - nr[i] * barb * rnd(0.5, 1.2) + gauss(1.5))
    sp = np.array(sp)
    doc.poly(sp, fill)
    if line:
        outline_pts(doc, sp, line, lc)
    return sp


# ===================================================================== JUAN
# The double agent. Thin. Tall egg-dome bald head, slick black side hair,
# big ears, pencil moustache.  Cream trench coat.

def juan_head(expr='neutral', turn=0.0):
    e = EXPR[expr]
    seed('juan_head')
    d = Doc(560, 620, 2.0)
    T = lambda pts: [(x + 280, y + 560) for x, y in pts]   # neck at (280,560)
    drop = e['drop']
    mouth_y, chin_y = -92, -18
    skull = [(0, -16), (-52, -40), (-92, -100), (-112, -180), (-122, -280), (-104, -380), (-56, -432), (0, -448),
             (58, -432), (106, -380), (124, -280), (114, -180), (94, -100), (54, -40)]
    skull = jaw_warp(skull, mouth_y, chin_y, drop)
    ox = turn * 18
    # neck
    seed('juan_neck')
    neck = T([(-36, -60), (36, -60), (40, 40), (-40, 40)])
    shape(d, neck, PAL['skin'], line=3.0)
    d.poly(np.array(T([(-36, -40), (36, -40), (40, 40), (-40, 40)])), PAL['skin_d'])
    # ears
    for s in (-1, 1):
        seed(f'juan_ear{s}')
        ear = T([(s * 108, -230), (s * 140, -244), (s * 150, -200), (s * 140, -160), (s * 112, -150)])
        shape(d, ear, PAL['skin'], line=3.2)
        fine(d, T([(s * 120, -222), (s * 136, -212), (s * 132, -175)]), w=2.2)
    # back hair (slick, solid black, barbed) on both sides
    for s in (-1, 1):
        seed(f'juan_hair{s}')
        hp = T([(s * 92, -330), (s * 126, -300), (s * 132, -240), (s * 122, -186), (s * 104, -196), (s * 108, -260), (s * 96, -300)])
        barbed(d, hp, PAL['black'], line=2.6, barb=5, n=10)
    seed('juan_skull')
    sk = shape(d, T(skull), PAL['skin'], line=4.0, jit=1.2)
    # hard light split: shade on his left (screen right)
    seed('juan_shade')
    light_split(d, sk, side=1, cut=62 + ox, ang=0.22)
    # dome shine
    d.poly(np.array(T(ellipse_pts(-40 + ox, -380, 34, 22, 10, rot=-0.5))), PAL['skin_l'])
    d.poly(np.array(T(ellipse_pts(-70 + ox, -340, 10, 7, 8, rot=-0.6))), PAL['skin_l'])
    # forehead wrinkles that follow the skull
    seed('juan_wr')
    wrinkle_lines(d, [T([(0, y)])[0][1] for y in (-322, -300, -280)], 280 - 70 + ox, 280 + 70 + ox, curve=10)
    # pores / ticks
    seed('juan_pores')
    skin_pores(d, np.array(T([(-80, -260), (80, -260), (70, -120), (-70, -120)])), 18)
    # cheekbone light
    d.poly(np.array(T(ellipse_pts(-70 + ox, -150, 18, 9, 8, rot=0.3))), PAL['skin_l'])
    # eyes
    look = e['look']
    for s in (-1, 1):
        seed(f'juan_eye{s}')
        ex, ey = 280 + s * 34 + ox, 560 - 178
        eye(d, ex, ey, rx=19, ry=13, mode=e['eye'], look=look, side=s, bags=2, lash=6.0)
    # brows
    for s in (-1, 1):
        seed(f'juan_brow{s}')
        ang = e['bang']
        by = -210 + e['by']
        if e.get('brow_raise') and s == 1:
            by -= 14
            ang = -0.35
        brow(d, 280 + s * 36 + ox, 560 + by, ln=34, ang=ang, thick=6.5, side=s)
    # long nose
    seed('juan_nose')
    nose(d, 280 + 4 + ox, 560 - 118, ln=58, wdt=22, kind='long', flare=e['flare'], side=1)
    # nose-to-jowl folds
    seed('juan_folds')
    for s in (-1, 1):
        fine(d, T([(s * 30 + ox, -130), (s * 44 + ox, -100), (s * 46 + ox, -72 + drop * 0.6)]), w=2.4)
    # mouth (jaw drops with it)
    seed('juan_mouth')
    mouth(d, 280 + ox, 560 + mouth_y + 6, w=52, mode=e['mouth'], drop=drop, side=1)
    # pencil moustache - thin solid black, two halves
    seed('juan_mous')
    my = 560 + mouth_y - 4
    lift = -6 if e['mouth'] in ('joy', 'smug') else 0
    for s in (-1, 1):
        pts = [(280 + ox + s * 3, my - 2), (280 + ox + s * 30, my - 5 + lift), (280 + ox + s * 44, my + 1 + lift * 1.4),
               (280 + ox + s * 30, my + 1 + lift), (280 + ox + s * 3, my + 3)]
        d.poly(catmull(pts, closed=True, n=4), PAL['black'])
    # chin cleft + stubble bristles
    seed('juan_chin')
    fine(d, T([(ox - 4, -34 + drop), (ox, -26 + drop)]), w=2.0)
    for _ in range(14):
        x = rnd(-50, 50)
        y = rnd(-70, -30) + drop
        tick(d, 280 + x + ox, 560 + y, -1.4 + gauss(0.2), 4, 1.4, INKR, 0.75)
    return d.render(), (280 * 2, 560 * 2)


def juan_body(view='bust'):
    """Thin man, cream trench coat.  Neck pivot at (360, 120) in a 720x1500 canvas."""
    seed('juan_body')
    W, H = 720, 1500 if view == 'full' else 900
    d = Doc(W, H, 2.0)
    N = (360, 120)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    coat = [(-60, -10), (-150, 30), (-182, 90), (-190, 330), (-178, 640), (-196, 1050), (-130, 1070),
            (0, 1080), (130, 1070), (196, 1050), (178, 640), (190, 330), (182, 90), (150, 30), (60, -10)]
    if view != 'full':
        coat = [(x, min(y, 800)) for x, y in coat]
    seed('juan_coat')
    c = shape(d, T(coat), PAL['cream'], line=4.0)
    light_split(d, c, side=1, cut=60, color=PAL['cream_d'], ang=0.22)
    # coat texture: short ticks
    seed('juan_coat_tex')
    ticks_in(d, c, 90, ang=1.2, ln=7, w=1.6, color=INKR, spread=0.3, op=0.8)
    # shirt V + tie
    seed('juan_shirt')
    shape(d, T([(-46, -6), (46, -6), (20, 190), (0, 214), (-20, 190)]), PAL['cream_l'], line=3)
    seed('juan_tie')
    tie = shape(d, T([(-14, 14), (14, 14), (22, 160), (0, 206), (-22, 160)]), PAL['cobalt_dd'], line=3)
    for k in range(6):
        dot(d, N[0] + rnd(-10, 10), N[1] + 30 + k * 26, 2.0, PAL['gold'])
    shape(d, T([(-14, -4), (14, -4), (12, 18), (-12, 18)]), PAL['cobalt_dd'], line=2.8)
    # lapels
    for s in (-1, 1):
        seed(f'juan_lapel{s}')
        lap = T([(s * 50, -16), (s * 96, 10), (s * 126, 120), (s * 70, 160), (s * 30, 300), (s * 22, 200)])
        shape(d, lap, PAL['cream'] if s < 0 else PAL['cream_d'], line=3.6)
        fine(d, T([(s * 60, 30), (s * 100, 115)]), w=2.0)
    # collar up behind neck
    seed('juan_collar')
    # belt
    seed('juan_belt')
    by = 560
    belt = T([(-188, by), (188, by - 6), (188, by + 34), (-188, by + 40)])
    shape(d, belt, PAL['cream_d'], line=3.4)
    shape(d, T([(-30, by - 8), (30, by - 10), (30, by + 44), (-30, by + 46)]), PAL['gold'], line=3)
    glint(d, N[0] - 14, N[1] + by + 6, 9)
    # buttons
    for k in range(3):
        for s in (-1, 1):
            seed(f'juan_btn{k}{s}')
            medallion(d, N[0] + s * 70, N[1] + 300 + k * 90, 9, PAL['cream_d'])
    # fold lines
    seed('juan_folds')
    for s in (-1, 1):
        ink(d, T([(s * 120, 620), (s * 110, 700), (s * 128, 790)]), w=2.6, taper=(0.4, 0.3))
    if view == 'full':
        seed('juan_legs')
        for s in (-1, 1):
            leg = T([(s * 20, 1050), (s * 110, 1050), (s * 100, 1330), (s * 30, 1330)])
            shape(d, leg, PAL['cobalt_d'], line=3.4)
            shoe = T([(s * 18, 1320), (s * 112, 1320), (s * 150, 1350), (s * 150, 1372), (s * 14, 1372)])
            shape(d, shoe, PAL['black'], line=3.4)
            glint(d, N[0] + s * 110, N[1] + 1340, 6)
    return d.render(), (N[0] * 2, N[1] * 2)


def sleeve_arm(name, shoulder_ang, elbow_ang, upper=290, fore=270, wid=62, fill=None, fill_d=None,
               pose='open', hand_ang=0.0, lit=True, ring=None, cuff=None, hand_s=1.25, prop=None, side=-1):
    """Arm part: pivot at shoulder.  Angles in degrees from straight down.
    Drawn into its own canvas so it can rotate as a cut-out."""
    fill = fill or PAL['cream']
    fill_d = fill_d or PAL['cream_d']
    seed('arm_' + name)
    S = 700
    d = Doc(S * 2, S * 2, 2.0)
    P = (S, S)
    a1 = math.radians(shoulder_ang)
    a2 = a1 + math.radians(elbow_ang)
    ex, ey = P[0] + side * math.sin(a1) * upper, P[1] + math.cos(a1) * upper
    wx, wy = ex + side * math.sin(a2) * fore, ey + math.cos(a2) * fore

    def tube(x0, y0, x1, y1, w0, w1, col):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / L, dx / L
        pts = [(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x0 + dx * 0.5 + nx * w0 * 0.56, y0 + dy * 0.5 + ny * w0 * 0.56),
               (x1 + nx * w1 / 2, y1 + ny * w1 / 2), (x1 - nx * w1 / 2, y1 - ny * w1 / 2),
               (x0 + dx * 0.5 - nx * w0 * 0.52, y0 + dy * 0.5 - ny * w0 * 0.52), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]
        return shape(d, pts, col, line=3.6, jit=0.8)
    col = fill if lit else fill_d
    # hand under the cuff
    hang = math.atan2(wy - ey, wx - ex) + math.radians(hand_ang)
    seed('hand_' + name)
    if prop:
        prop(d, wx, wy, hang)
    hand(d, wx + math.cos(hang) * 6, wy + math.sin(hang) * 6, s=hand_s, ang=hang, pose=pose, lit=lit, ring=ring,
         flip=1 if math.cos(hang) >= 0 else -1)
    seed('fore_' + name)
    fc = tube(ex, ey, wx, wy, wid * 0.92, wid * 0.8, col)
    seed('up_' + name)
    uc = tube(P[0], P[1], ex, ey, wid * 1.05, wid * 0.95, col)
    # elbow crease + sleeve folds (ticks)
    seed('fold_' + name)
    for k in range(3):
        t = 0.3 + k * 0.2
        x = ex + (wx - ex) * t
        y = ey + (wy - ey) * t
        tick(d, x, y, math.atan2(wy - ey, wx - ex) + 1.4, wid * 0.35, 2.0, INKR, 0.8)
    ink(d, [(ex - 8, ey - 10), (ex + 4, ey), (ex - 6, ey + 12)], w=2.4, taper=(0.3, 0.3))
    # cuff
    cdx, cdy = (wx - ex), (wy - ey)
    L = math.hypot(cdx, cdy)
    ux, uy = cdx / L, cdy / L
    nx, ny = -uy, ux
    cw = wid * 0.85
    cuff_pts = [(wx - ux * 24 + nx * cw / 2, wy - uy * 24 + ny * cw / 2), (wx + nx * cw / 2, wy + ny * cw / 2),
                (wx - nx * cw / 2, wy - ny * cw / 2), (wx - ux * 24 - nx * cw / 2, wy - uy * 24 - ny * cw / 2)]
    shape(d, cuff_pts, cuff or (fill_d if lit else PAL['cobalt_d']), line=3.2, jit=0.4)
    return d.render(), (P[0] * 2, P[1] * 2)


# ===================================================================== KÜHLENTHAL
# Abwehr handler.  HUGE.  Boulder head, jowls, double chin, monocle, peaked cap.

def kuhl_head(expr='neutral', turn=0.0):
    e = EXPR[expr]
    d = Doc(720, 700, 2.0)
    N = (360, 640)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    drop = e['drop']
    mouth_y, chin_y = -120, -10
    skull = [(0, -4), (-90, -18), (-160, -70), (-196, -150), (-190, -250), (-170, -340), (-110, -380), (0, -392),
             (110, -380), (170, -340), (190, -250), (196, -150), (160, -70), (90, -18)]
    skull = jaw_warp(skull, mouth_y, chin_y, drop)
    ox = turn * 20
    # thick neck
    seed('kuhl_neck')
    shape(d, T([(-120, -60), (120, -60), (150, 60), (-150, 60)]), PAL['skin'], line=3.6)
    d.poly(np.array(T([(-120, -30), (120, -30), (150, 40), (-150, 40)])), PAL['skin_d'])
    # ears
    for s in (-1, 1):
        seed(f'kuhl_ear{s}')
        shape(d, T([(s * 182, -250), (s * 214, -262), (s * 222, -210), (s * 206, -170), (s * 184, -176)]), PAL['skin'], line=3.4)
        fine(d, T([(s * 194, -240), (s * 208, -220), (s * 200, -192)]), w=2.2)
    seed('kuhl_skull')
    sk = shape(d, T(skull), PAL['skin'], line=4.4, jit=1.4)
    light_split(d, sk, side=1, cut=110 + ox, ang=0.2)
    # grey stubble on the shaved sides (dots)
    seed('kuhl_stubble')
    for s in (-1, 1):
        dots_in(d, np.array(T([(s * 120, -330), (s * 186, -300), (s * 192, -200), (s * 140, -200)])), 40, 1.3, PAL['cobalt_d'])
    # jowls + double chin (structure)
    seed('kuhl_jowl')
    for s in (-1, 1):
        ink(d, T([(s * 150, -150), (s * 168, -90 + drop * 0.5), (s * 120, -40 + drop * 0.8), (s * 60, -24 + drop)]), w=3.0, taper=(0.4, 0.3))
        fine(d, T([(s * 100, -170), (s * 118, -120 + drop * 0.4), (s * 104, -84 + drop * 0.7)]), w=2.4)
    ink(d, T([(-70, -6 + drop), (0, 8 + drop), (70, -6 + drop)]), w=3.0, taper=(0.3, 0.3))
    fine(d, T([(-50, 22), (0, 30), (50, 22)]), w=2.2)
    seed('kuhl_pores')
    skin_pores(d, np.array(T([(-140, -260), (140, -260), (130, -80), (-130, -80)])), 30)
    d.poly(np.array(T(ellipse_pts(-110 + ox, -160, 26, 12, 8, rot=0.3))), PAL['skin_l'])
    d.poly(np.array(T(ellipse_pts(-60 + ox, -300, 40, 12, 8, rot=-0.1))), PAL['skin_l'])
    # forehead wrinkles
    seed('kuhl_wr')
    wrinkle_lines(d, [N[1] - 300, N[1] - 280], N[0] - 80 + ox, N[0] + 80 + ox, curve=8)
    # eyes - small, crowded in the middle
    for s in (-1, 1):
        seed(f'kuhl_eye{s}')
        eye(d, N[0] + s * 44 + ox, N[1] - 220, rx=18, ry=12, mode=e['eye'], look=e['look'], side=s, bags=3, lash=6.2)
    # monocle on his right eye (screen left) with chain + glint
    seed('kuhl_mono')
    mx, my = N[0] - 40 + ox, N[1] - 220
    if e['eye'] == 'shock':
        mx, my = mx - 6, my + 40   # monocle pops out
    mono = ellipse_pts(mx, my, 26, 26, 16)
    d.poly(jitter_closed(mono, 0.3), '#ffffff', 0.18)
    ink(d, mono + [mono[0]], w=4.2, color=PAL['gold_d'], taper=(0, 0), closed=False)
    ink(d, [(mx - 20, my + 16), (mx - 60, my + 120), (mx - 50, my + 240)], w=2.2, color=PAL['gold_d'], taper=(0.1, 0.1))
    glint(d, mx + 12, my - 12, 11)
    # brows: heavy, black-grey
    for s in (-1, 1):
        seed(f'kuhl_brow{s}')
        by = -254 + e['by']
        ang = e['bang']
        if e.get('brow_raise') and s == -1:
            by -= 16
            ang = -0.3
        brow(d, N[0] + s * 44 + ox, N[1] + by, ln=46, ang=ang, thick=10, side=s, hair=True)
    # bulb nose
    seed('kuhl_nose')
    nose(d, N[0] + ox, N[1] - 168, ln=40, wdt=44, kind='bulb', flare=e['flare'])
    # deep nose-to-jowl folds
    seed('kuhl_folds')
    for s in (-1, 1):
        ink(d, T([(s * 34 + ox, -170), (s * 70 + ox, -130), (s * 76 + ox, -84 + drop * 0.6)]), w=2.8, taper=(0.4, 0.3))
    seed('kuhl_mouth')
    mouth(d, N[0] + ox, N[1] + mouth_y, w=66, mode=e['mouth'], drop=drop, teeth_gold=2)
    # peaked cap
    seed('kuhl_cap')
    capy = -372
    crown = T([(-190, capy + 20), (-210, capy - 70), (-120, capy - 130), (60, capy - 140), (220, capy - 90), (200, capy + 16)])
    c = shape(d, crown, PAL['cobalt_d'], line=4.2)
    light_split(d, c, side=1, cut=60, color=PAL['cobalt_dd'], ang=0.2)
    band = T([(-196, capy - 18), (204, capy - 22), (204, capy + 22), (-196, capy + 26)])
    shape(d, band, PAL['red'], line=3.4)
    visor = T([(-190, capy + 14), (200, capy + 10), (150, capy + 70), (0, capy + 82), (-150, capy + 68)])
    shape(d, visor, PAL['black'], line=3.4)
    d.poly(np.array(T([(-120, capy + 34), (60, capy + 30), (40, capy + 44), (-110, capy + 48)])), PAL['cobalt_l'], 0.6)
    seed('kuhl_badge')
    medallion(d, N[0] + 4, N[1] + capy - 60, 18, PAL['gold'])
    glint(d, N[0] + 12, N[1] + capy - 70, 9)
    return d.render(), (N[0] * 2, N[1] * 2)


def kuhl_body(view='bust'):
    seed('kuhl_body')
    W, H = 1000, 1600 if view == 'full' else 1000
    d = Doc(W, H, 2.0)
    N = (500, 120)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    tun = [(-130, -20), (-300, 50), (-360, 160), (-380, 500), (-370, 900), (-300, 990), (0, 1010), (300, 990),
           (370, 900), (380, 500), (360, 160), (300, 50), (130, -20)]
    if view != 'full':
        tun = [(x, min(y, 900)) for x, y in tun]
    c = shape(d, T(tun), PAL['cobalt_d'], line=4.4)
    light_split(d, c, side=1, cut=90, color=PAL['cobalt_dd'], ang=0.2)
    seed('kuhl_tex')
    dash_rows(d, c, gap=16, ln=6, ang=0.0, w=1.6, color=PAL['cobalt_dd'], op=0.7)
    # collar with red tabs + an iron cross at the throat
    seed('kuhl_collar')
    shape(d, T([(-140, -30), (140, -30), (150, 40), (0, 70), (-150, 40)]), PAL['cobalt_d'], line=3.6)
    for s in (-1, 1):
        shape(d, T([(s * 50, -10), (s * 130, -12), (s * 124, 30), (s * 56, 40)]), PAL['red'], line=3)
    # placket buttons
    seed('kuhl_btn')
    ink(d, T([(0, 70), (6, 400), (0, 880)]), w=3.0, taper=(0.1, 0.1))
    for k in range(5):
        medallion(d, N[0] + 26, N[1] + 140 + k * 140, 13, PAL['gold'])
        glint(d, N[0] + 22, N[1] + 134 + k * 140, 6)
    # breast pockets
    for s in (-1, 1):
        seed(f'kuhl_pk{s}')
        shape(d, T([(s * 90, 210), (s * 260, 200), (s * 262, 380), (s * 92, 390)]), PAL['cobalt_d'] if s < 0 else PAL['cobalt_dd'], line=3.2)
        shape(d, T([(s * 86, 200), (s * 266, 190), (s * 250, 250), (s * 180, 266), (s * 100, 250)]), PAL['cobalt_d'] if s < 0 else PAL['cobalt_dd'], line=3.2)
    # belt
    seed('kuhl_belt')
    shape(d, T([(-372, 640), (372, 630), (372, 690), (-372, 700)]), PAL['black'], line=3.4)
    shape(d, T([(-40, 626), (40, 624), (40, 704), (-40, 706)]), PAL['gold'], line=3)
    glint(d, N[0] - 14, N[1] + 640, 9)
    # ribbon bar
    seed('kuhl_ribbon')
    for k in range(4):
        col = [PAL['red'], PAL['cream'], PAL['gold'], PAL['red']][k]
        shape(d, T([(-250 + k * 34, 168), (-218 + k * 34, 168), (-218 + k * 34, 190), (-250 + k * 34, 190)]), col, line=2)
    if view == 'full':
        seed('kuhl_legs')
        for s in (-1, 1):
            shape(d, T([(s * 30, 990), (s * 260, 990), (s * 230, 1320), (s * 60, 1320)]), PAL['cobalt_dd'], line=3.6)
            shape(d, T([(s * 50, 1300), (s * 250, 1300), (s * 290, 1340), (s * 290, 1380), (s * 46, 1380)]), PAL['black'], line=3.6)
            glint(d, N[0] + s * 220, N[1] + 1320, 7)
    return d.render(), (N[0] * 2, N[1] * 2)


# ===================================================================== HARRIS
# British handler.  SHORT and round.  Bowler hat, pale walrus moustache,
# rosy round face, plaid waistcoat.

def harris_head(expr='neutral', turn=0.0):
    e = EXPR[expr]
    d = Doc(620, 640, 2.0)
    N = (310, 580)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    drop = e['drop']
    mouth_y, chin_y = -96, -14
    skull = [(0, -8), (-80, -24), (-138, -80), (-158, -170), (-150, -260), (-110, -320), (0, -340), (110, -320),
             (150, -260), (158, -170), (138, -80), (80, -24)]
    skull = jaw_warp(skull, mouth_y, chin_y, drop)
    ox = turn * 16
    seed('harris_neck')
    shape(d, T([(-70, -50), (70, -50), (80, 50), (-80, 50)]), PAL['skin'], line=3.4)
    d.poly(np.array(T([(-70, -30), (70, -30), (80, 40), (-80, 40)])), PAL['skin_d'])
    for s in (-1, 1):
        seed(f'harris_ear{s}')
        shape(d, T([(s * 148, -200), (s * 178, -206), (s * 182, -160), (s * 168, -128), (s * 148, -134)]), PAL['skin'], line=3.2)
    seed('harris_skull')
    sk = shape(d, T(skull), PAL['skin'], line=4.2, jit=1.2)
    light_split(d, sk, side=1, cut=80 + ox, ang=0.22)
    # rosy cheeks (darker skin tone patches, dotted)
    seed('harris_cheek')
    for s in (-1, 1):
        cp = T(ellipse_pts(s * 84 + ox, -130, 34, 22, 10))
        d.poly(jitter_closed(cp, 1), PAL['red_l'], 0.55)
        dots_in(d, np.array(cp), 9, 1.2, PAL['red_d'])
    # side hair ginger-gold under the hat, barbed
    for s in (-1, 1):
        seed(f'harris_hair{s}')
        barbed(d, T([(s * 120, -280), (s * 162, -250), (s * 162, -196), (s * 146, -190), (s * 136, -240)]), PAL['gold'], line=2.6, barb=6, n=8)
    # eyes
    for s in (-1, 1):
        seed(f'harris_eye{s}')
        eye(d, N[0] + s * 36 + ox, N[1] - 190, rx=17, ry=12, mode=e['eye'], look=e['look'], side=s, bags=2, lash=5.8)
    for s in (-1, 1):
        seed(f'harris_brow{s}')
        by = -222 + e['by']
        ang = e['bang']
        if e.get('brow_raise') and s == 1:
            by -= 14
            ang = -0.3
        brow(d, N[0] + s * 36 + ox, N[1] + by, ln=32, ang=ang, thick=7, color=PAL['gold_d'], side=s, hair=True)
    seed('harris_nose')
    nose(d, N[0] + ox, N[1] - 146, ln=34, wdt=34, kind='bulb', flare=e['flare'])
    seed('harris_mouth')
    mouth(d, N[0] + ox, N[1] + mouth_y + 8, w=50, mode=e['mouth'], drop=drop)
    # walrus moustache: pale, barbed, droops over the lip (lifts on a grin)
    seed('harris_mous')
    lift = -10 if e['mouth'] in ('joy', 'shock', 'anger') else 0
    my = N[1] + mouth_y
    for s in (-1, 1):
        pts = [(N[0] + ox + s * 2, my - 22), (N[0] + ox + s * 40, my - 20), (N[0] + ox + s * 72, my + 14 + lift),
               (N[0] + ox + s * 60, my + 22 + lift), (N[0] + ox + s * 30, my + 6 + lift * 0.5), (N[0] + ox + s * 4, my + 2 + lift * 0.4)]
        barbed(d, pts, PAL['cream'], line=2.8, barb=6, n=10)
        for k in range(5):
            fine(d, [(N[0] + ox + s * (10 + k * 11), my - 14), (N[0] + ox + s * (14 + k * 12), my + 4 + lift * 0.5)], w=1.6)
    # bowler hat
    seed('harris_hat')
    hy = -290
    crown = T([(-130, hy + 10), (-136, hy - 70), (-90, hy - 130), (0, hy - 146), (90, hy - 130), (136, hy - 70), (130, hy + 10)])
    c = shape(d, crown, PAL['black'], line=3.8)
    d.poly(np.array(T(ellipse_pts(-60, hy - 90, 30, 14, 8, rot=-0.6))), PAL['cobalt_l'], 0.7)
    shape(d, T([(-134, hy - 6), (134, hy - 6), (134, hy + 14), (-134, hy + 14)]), PAL['cobalt_dd'], line=3)
    brim = T([(-190, hy + 20), (-120, hy + 2), (120, hy + 2), (190, hy + 20), (160, hy + 34), (0, hy + 28), (-160, hy + 34)])
    shape(d, brim, PAL['black'], line=3.6)
    glint(d, N[0] - 76, N[1] + hy - 96, 8)
    return d.render(), (N[0] * 2, N[1] * 2)


def harris_body(view='bust'):
    seed('harris_body')
    W, H = 860, 1200 if view == 'full' else 900
    d = Doc(W, H, 2.0)
    N = (430, 110)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    jacket = [(-80, -14), (-230, 50), (-300, 200), (-320, 460), (-290, 700), (0, 740), (290, 700), (320, 460),
              (300, 200), (230, 50), (80, -14)]
    c = shape(d, T(jacket), PAL['cobalt'], line=4.2)
    light_split(d, c, side=1, cut=70, color=PAL['cobalt_d'], ang=0.2)
    seed('harris_tweed')
    ticks_in(d, c, 160, ang=0.8, ln=6, w=1.6, color=PAL['cobalt_dd'], spread=0.6, op=0.8)
    # plaid waistcoat (round belly)
    seed('harris_vest')
    vest = T([(-70, 0), (70, 0), (190, 300), (200, 560), (0, 640), (-200, 560), (-190, 300)])
    v = shape(d, vest, PAL['cream_d'], line=3.8)
    plaid(d, v, PAL['red'], PAL['gold_d'], cell=28, w1=5, w2=2, ang=0.0)
    light_split(d, v, side=1, cut=60, color=PAL['cobalt_dd'], ang=0.2)
    for k in range(5):
        seed(f'hb{k}')
        medallion(d, N[0], N[1] + 200 + k * 80, 9, PAL['gold'])
    # watch chain
    ink(d, T([(-150, 420), (-60, 470), (0, 440)]), w=3.0, color=PAL['gold_d'], taper=(0.1, 0.1))
    glint(d, N[0] - 150, N[1] + 420, 8)
    # bow tie + collar
    seed('harris_tie')
    shape(d, T([(-46, -10), (46, -10), (20, 60), (-20, 60)]), PAL['cream_l'], line=3)
    for s in (-1, 1):
        shape(d, T([(0, 14), (s * 50, -6), (s * 56, 44), (0, 28)]), PAL['red'], line=3)
    medallion(d, N[0], N[1] + 22, 10, PAL['red_d'])
    # lapels
    for s in (-1, 1):
        seed(f'harris_lap{s}')
        shape(d, T([(s * 70, -6), (s * 170, 60), (s * 200, 210), (s * 150, 250), (s * 190, 420), (s * 130, 300)]), PAL['cobalt'] if s < 0 else PAL['cobalt_d'], line=3.6)
    if view == 'full':
        seed('harris_legs')
        for s in (-1, 1):
            shape(d, T([(s * 20, 700), (s * 200, 700), (s * 190, 920), (s * 40, 920)]), PAL['cobalt_d'], line=3.6)
            shape(d, T([(s * 30, 900), (s * 200, 900), (s * 240, 940), (s * 240, 968), (s * 26, 968)]), PAL['black'], line=3.6)
    return d.render(), (N[0] * 2, N[1] * 2)


# ===================================================================== HITLER (historical caricature, cameo)

def hitler_head(expr='neutral', turn=0.0):
    e = EXPR[expr]
    d = Doc(520, 560, 2.0)
    N = (260, 510)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    drop = e['drop']
    mouth_y, chin_y = -88, -14
    skull = [(0, -10), (-60, -30), (-100, -90), (-116, -180), (-110, -270), (-70, -326), (0, -340), (70, -326),
             (110, -270), (116, -180), (100, -90), (60, -30)]
    skull = jaw_warp(skull, mouth_y, chin_y, drop)
    ox = turn * 14
    seed('h_neck')
    shape(d, T([(-50, -50), (50, -50), (56, 40), (-56, 40)]), PAL['skin'], line=3.2)
    d.poly(np.array(T([(-50, -30), (50, -30), (56, 30), (-56, 30)])), PAL['skin_d'])
    for s in (-1, 1):
        seed(f'h_ear{s}')
        shape(d, T([(s * 108, -200), (s * 132, -206), (s * 136, -160), (s * 122, -132), (s * 108, -140)]), PAL['skin'], line=3.0)
    seed('h_skull')
    sk = shape(d, T(skull), PAL['skin'], line=4.0, jit=1.1)
    light_split(d, sk, side=1, cut=58 + ox, ang=0.22)
    seed('h_pores')
    skin_pores(d, np.array(T([(-80, -220), (80, -220), (70, -80), (-70, -80)])), 14)
    for s in (-1, 1):
        seed(f'h_eye{s}')
        eye(d, N[0] + s * 32 + ox, N[1] - 186, rx=16, ry=11, mode=e['eye'], look=e['look'], side=s, bags=2, lash=5.8)
        seed(f'h_brow{s}')
        brow(d, N[0] + s * 32 + ox, N[1] - 214 + e['by'], ln=30, ang=e['bang'], thick=6, side=s)
    seed('h_nose')
    nose(d, N[0] + ox, N[1] - 124, ln=46, wdt=26, kind='long', flare=e['flare'])
    seed('h_mouth')
    mouth(d, N[0] + ox, N[1] + mouth_y + 16, w=46, mode=e['mouth'], drop=drop)
    # the square toothbrush moustache
    seed('h_mous')
    my = N[1] + mouth_y - 22
    barbed(d, [(N[0] + ox - 18, my), (N[0] + ox + 18, my), (N[0] + ox + 18, my + 18), (N[0] + ox - 18, my + 18)], PAL['black'], line=2, barb=3, n=8)
    # side-parted hair with the forelock
    seed('h_hair')
    hair = T([(-118, -200), (-120, -280), (-80, -332), (0, -348), (80, -334), (118, -280), (116, -210), (90, -250),
              (40, -276), (-20, -262), (-60, -230), (-80, -196)])
    barbed(d, hair, PAL['black'], line=3, barb=6, n=14)
    seed('h_lock')
    barbed(d, T([(-30, -300), (40, -290), (-50, -224), (-70, -232)]), PAL['black'], line=2.4, barb=5, n=6)
    for k in range(5):
        fine(d, T([(-90 + k * 36, -318 + k * 4), (-60 + k * 34, -296 + k * 6)]), w=1.6)
    return d.render(), (N[0] * 2, N[1] * 2)


def hitler_body(view='bust'):
    seed('h_body')
    d = Doc(700, 900, 2.0)
    N = (350, 110)
    T = lambda pts: [(x + N[0], y + N[1]) for x, y in pts]
    c = shape(d, T([(-60, -14), (-200, 40), (-250, 160), (-260, 800), (260, 800), (250, 160), (200, 40), (60, -14)]), PAL['cobalt_d'], line=4)
    light_split(d, c, side=1, cut=60, color=PAL['cobalt_dd'], ang=0.2)
    shape(d, T([(-60, -20), (60, -20), (64, 40), (0, 60), (-64, 40)]), PAL['cobalt_d'], line=3.2)
    shape(d, T([(-18, 20), (18, 20), (22, 260), (0, 290), (-22, 260)]), PAL['black'], line=3)
    for s in (-1, 1):
        shape(d, T([(s * 24, 0), (s * 110, 40), (s * 140, 200), (s * 40, 300)]), PAL['cobalt_d'] if s < 0 else PAL['cobalt_dd'], line=3.4)
    # plain red armband (no symbols)
    seed('h_band')
    shape(d, T([(-258, 420), (-196, 420), (-194, 500), (-258, 500)]), PAL['red'], line=3)
    seed('h_iron')
    iron_cross(d, N[0] - 120, N[1] + 300, 26)
    return d.render(), (N[0] * 2, N[1] * 2)


# ===================================================================== props shared with cast

def iron_cross(doc, x, y, r, rot=0.0):
    pts = []
    for k in range(4):
        a = rot + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        def P(u, v):
            return (x + u * ca - v * sa, y + u * sa + v * ca)
        pts += [P(r * 0.22, -r * 0.18), P(r, -r * 0.55), P(r * 0.86, 0), P(r, r * 0.55), P(r * 0.22, r * 0.18)]
    shape(doc, pts, PAL['black'], line=2.6, jit=0.3, lc=PAL['cream_l'] if r > 40 else INK)
    inner = [(x + (px - x) * 0.78, y + (py - y) * 0.78) for px, py in pts]
    ink(doc, inner + [inner[0]], w=1.8, color=PAL['cream_d'], taper=(0, 0))


def mbe_medal(doc, x, y, r, rot=0.0):
    """cross pattée in gold with a ribbon."""
    pts = []
    for k in range(4):
        a = rot + k * math.pi / 2 - math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        def P(u, v):
            return (x + u * ca - v * sa, y + u * sa + v * ca)
        pts += [P(r * 0.2, -r * 0.16), P(r, -r * 0.5), P(r * 1.04, 0), P(r, r * 0.5), P(r * 0.2, r * 0.16)]
    shape(doc, pts, PAL['gold'], line=2.6, jit=0.3)
    medallion(doc, x, y, r * 0.32, PAL['red'])


# ===================================================================== paper agents (they don't exist)

def paper_agent(kind='waiter'):
    """Imaginary agents: cream paper cut-outs, dashed red-ink outline, no skin tone."""
    seed('paper_' + kind)
    d = Doc(360, 760, 2.0)
    cx = 180
    body = [(cx - 70, 300), (cx + 70, 300), (cx + 96, 420), (cx + 88, 700), (cx - 88, 700), (cx - 96, 420)]
    head = ellipse_pts(cx, 210, 78, 96, 14, lump=0.04)
    paper = PAL['cream_l']
    shape(d, body, paper, line=0)
    shape(d, head, paper, line=0)
    # dashed outline (rows of ink dashes)
    for poly in (catmull(body, closed=True, step=6), catmull(head, closed=True, step=6)):
        for i in range(0, len(poly) - 2, 3):
            ink(d, [poly[i], poly[i + 1], poly[i + 2]], w=3.0, color=INKR, taper=(0.3, 0.3))
    # faint face
    for s in (-1, 1):
        dot(d, cx + s * 22, 210, 4, INK)
        fine(d, [(cx + s * 34, 186), (cx + s * 12, 182)], w=2.6)
    fine(d, [(cx - 14, 252), (cx + 14, 250)], w=2.6)
    if kind == 'waiter':
        # bow tie, tray, pencil moustache
        shape(d, [(cx, 314), (cx - 30, 300), (cx - 30, 330), (cx, 318), (cx + 30, 330), (cx + 30, 300)], PAL['black'], line=2)
        ink(d, [(cx - 22, 238), (cx, 232), (cx + 22, 238)], w=5, color=PAL['black'])
        shape(d, [(cx + 60, 400), (cx + 190, 380), (cx + 190, 394), (cx + 60, 414)], PAL['gold'], line=2.4)
        shape(d, [(cx + 110, 340), (cx + 130, 340), (cx + 132, 386), (cx + 108, 388)], PAL['red_l'], line=2.4)
        ink(d, [(cx - 70, 440), (cx + 70, 440)], w=2.4, color=INKR)
    elif kind == 'student':
        for s in (-1, 1):
            g = ellipse_pts(cx + s * 22, 210, 17, 15, 12)
            ink(d, g + [g[0]], w=3.2, taper=(0, 0))
        ink(d, [(cx - 6, 208), (cx + 6, 208)], w=2.4)
        barbed(d, [(cx - 80, 170), (cx - 40, 112), (cx + 40, 108), (cx + 82, 160), (cx + 40, 140), (cx - 30, 146)], PAL['black'], line=2, barb=8)
        for k in range(3):
            col = [PAL['red'], PAL['cobalt'], PAL['gold']][k]
            shape(d, [(cx - 120, 520 - k * 30), (cx - 30, 516 - k * 30), (cx - 30, 544 - k * 30), (cx - 120, 548 - k * 30)], col, line=2.4)
    else:  # welsh fanatic: flat cap, wild eyes, fist
        shape(d, [(cx - 84, 160), (cx - 60, 110), (cx + 50, 104), (cx + 120, 142), (cx + 84, 160)], PAL['red_d'], line=2.6)
        dash_rows(d, np.array([(cx - 84, 160), (cx - 60, 110), (cx + 50, 104), (cx + 120, 142), (cx + 84, 160)]), gap=8, ln=5, w=1.4, color=INK)
        for s in (-1, 1):
            dot(d, cx + s * 22, 210, 7, PAL['lilac'])
            dot(d, cx + s * 22, 210, 2.2, INK)
        barbed(d, [(cx - 50, 250), (cx + 50, 250), (cx + 40, 300), (cx, 320), (cx - 40, 300)], PAL['gold_d'], line=2, barb=6)
    return d.render(), (cx * 2, 700 * 2)


# ===================================================================== collars (drawn OVER the head)

def _collar_doc(W, N):
    d = Doc(W, 400, 2.0)
    return d, (lambda pts: [(x + N[0], y + N[1]) for x, y in pts])


def juan_collar():
    seed('juan_collar_f')
    d, T = _collar_doc(720, (360, 120))
    for s in (-1, 1):
        shape(d, T([(s * 4, 30), (s * 40, -30), (s * 62, -20), (s * 56, 40), (s * 20, 52)]), PAL['cream_l'] if s < 0 else PAL['cream'], line=3.2)
        shape(d, T([(s * 44, -40), (s * 100, -10), (s * 120, 60), (s * 70, 30)]), PAL['cream'] if s < 0 else PAL['cream_d'], line=3.4)
    shape(d, T([(-16, 26), (16, 26), (14, 54), (-14, 54)]), PAL['cobalt_dd'], line=2.8)
    return d.render(), (720, 240)


def kuhl_collar():
    seed('kuhl_collar_f')
    d, T = _collar_doc(1000, (500, 120))
    c = shape(d, T([(-150, -40), (150, -40), (160, 50), (0, 80), (-160, 50)]), PAL['cobalt_d'], line=3.8)
    light_split(d, c, side=1, cut=40, color=PAL['cobalt_dd'], ang=0.2)
    for s in (-1, 1):
        shape(d, T([(s * 40, -18), (s * 140, -22), (s * 134, 30), (s * 46, 46)]), PAL['red'], line=3)
        dash_rows(d, np.array(T([(s * 40, -18), (s * 140, -22), (s * 134, 30), (s * 46, 46)])), gap=9, ln=5, w=1.6, color=PAL['gold'])
    iron_cross(d, 500, 120 + 70, 22)
    return d.render(), (1000, 240)


def harris_collar():
    seed('harris_collar_f')
    d, T = _collar_doc(860, (430, 110))
    for s in (-1, 1):
        shape(d, T([(s * 4, 30), (s * 50, -26), (s * 78, -16), (s * 70, 40), (s * 20, 48)]), PAL['cream_l'], line=3.2)
    for s in (-1, 1):
        shape(d, T([(0, 34), (s * 54, 12), (s * 60, 62), (0, 46)]), PAL['red'], line=3)
        dots_in(d, np.array(T([(0, 34), (s * 54, 12), (s * 60, 62), (0, 46)])), 6, 2.2, PAL['cream_l'])
    medallion(d, 430, 110 + 40, 11, PAL['red_d'])
    return d.render(), (860, 220)


def hitler_collar():
    seed('h_collar_f')
    d, T = _collar_doc(700, (350, 110))
    for s in (-1, 1):
        shape(d, T([(s * 4, 40), (s * 50, -26), (s * 74, -10), (s * 64, 50), (s * 20, 56)]), PAL['cobalt_d'] if s < 0 else PAL['cobalt_dd'], line=3.2)
    shape(d, T([(-14, 34), (14, 34), (12, 60), (-12, 60)]), PAL['black'], line=2.6)
    return d.render(), (700, 220)
