"""Sets for 'Garbo', built in depth layers (sky/back/mid/fore) for parallax.
Set coordinates: SW x SH design px.  Rendered at 1.5x.
Lighting: two flat tones split by hard diagonals.  Night: lit = pink/salmon,
shadow = cobalt.  Day: pale blue sky, warm sun, blue-violet shadow.
"""
from kit import *
from kit import _normals, _noise1
from cast import light_split, barbed, iron_cross, mbe_medal

SW, SH = 1400, 2300
SCALE = 1.5


def D():
    return Doc(SW, SH, SCALE)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def flat(d, pts, fill, op=1.0):
    d.poly(np.array(pts, float), fill, op)


def haze(d, y0, y1, color, op=0.35, steps=8):
    """atmospheric depth haze for sets (never on characters)"""
    for i in range(steps):
        a = op * (i + 1) / steps / 2
        flat(d, rect(-50, y0 + (y1 - y0) * i / steps, SW + 50, y1), color, a * 0.5)


def shaft(d, pts, color, op=0.3, blur=10):
    d.blur_group(lambda: flat(d, pts, color, op), blur)


def moon(d, x, y, r=70):
    for k, a in enumerate([0.08, 0.12, 0.18]):
        d.blur_group(lambda k=k, a=a: d.poly(np.array(ellipse_pts(x, y, r * (3.2 - k * 0.7), r * (3.2 - k * 0.7), 24)), PAL['salmon_l'], a), 18)
    seed('moon')
    shape(d, ellipse_pts(x, y, r, r, 20), PAL['cream_l'], line=2.4, lc=INKR)
    for _ in range(5):
        d.poly(np.array(ellipse_pts(x + rnd(-r * 0.5, r * 0.5), y + rnd(-r * 0.5, r * 0.5), rnd(6, 14), rnd(5, 10), 8)), PAL['cream_d'], 0.7)


def stars(d, n, y1, color=None):
    seed('stars')
    for _ in range(n):
        x, y = rnd(0, SW), rnd(0, y1)
        if rnd() < 0.2:
            glint(d, x, y, rnd(4, 8), PAL['cream_l'])
        else:
            dot(d, x, y, rnd(1, 2.2), color or PAL['cream_l'], 0.8)


def window_frame(d, x0, y0, x1, y1, frame=PAL['cobalt_d'], panes=(2, 3), sky=None, inner=None):
    seed(f'win{x0}{y0}')
    if sky:
        flat(d, rect(x0, y0, x1, y1), sky)
    if inner:
        inner()
    t = 18
    shape(d, rect(x0 - t, y0 - t, x1 + t, y0), frame, line=3)
    shape(d, rect(x0 - t, y1, x1 + t, y1 + t * 1.6), frame, line=3)
    shape(d, rect(x0 - t, y0, x0, y1), frame, line=3)
    shape(d, rect(x1, y0, x1 + t, y1), frame, line=3)
    for i in range(1, panes[0]):
        x = x0 + (x1 - x0) * i / panes[0]
        shape(d, rect(x - 6, y0, x + 6, y1), frame, line=2.6)
    for j in range(1, panes[1]):
        y = y0 + (y1 - y0) * j / panes[1]
        shape(d, rect(x0, y - 6, x1, y + 6), frame, line=2.6)


def wallpaper(d, poly, base, motif, line, density=110):
    seed('wallpaper')
    flat(d, poly, base)

    def inner():
        y = poly[0][1] - 40
        r = 0
        while y < max(p[1] for p in poly) + 40:
            x = -40 + (r % 2) * density / 2
            while x < SW + 60:
                if r % 2 == 0:
                    scroll(d, x, y, 14, line, 2.2, 1)
                    scroll(d, x + 26, y + 6, 10, line, 2.0, -1)
                else:
                    floral(d, x, y, 9, motif, line)
                x += density
            y += density * 0.62
            r += 1
    d.group(inner, clip_pts=np.array(poly, float))


def floor_planks(d, y0, col, col_d, vp=(700, 900)):
    """perspective floor planks to a vanishing point"""
    seed('floor')
    flat(d, rect(-50, y0, SW + 50, SH + 50), col)

    def inner():
        for k in range(-14, 15):
            x = vp[0] + k * 150
            ink(d, [(vp[0] + (x - vp[0]) * 0.15, y0), (x, SH + 50)], w=2.6, color=INK, taper=(0.3, 0.02))
        for j in range(12):
            y = y0 + (SH - y0) * (j / 12) ** 1.6
            for _ in range(10):
                x = rnd(0, SW)
                tick(d, x, y + rnd(5, 30), gauss(0.04), rnd(14, 30), 1.8, INKR, 0.7)
    d.group(inner, clip_pts=np.array(rect(-50, y0, SW + 50, SH + 50), float))


def chimney_row(d, y, col, lit, seed_name):
    seed(seed_name)
    x = -40
    while x < SW + 40:
        w = rnd(140, 260)
        h = rnd(120, 300)
        roof = [(x, y), (x + w * 0.5, y - h), (x + w, y)] if rnd() < 0.5 else rect(x, y - h, x + w, y)
        c = shape(d, roof + [(x + w, y + 400), (x, y + 400)], col, line=3)
        cx = x + rnd(20, w - 60)
        shape(d, rect(cx, y - h - 70, cx + 40, y - h + 30), col, line=3)
        shape(d, rect(cx - 6, y - h - 82, cx + 46, y - h - 66), lit, line=2.6)
        x += w + rnd(-10, 20)

# ===================================================================== S1 London street, night

def london_street():
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['cobalt_d'])
        stars(d, 70, 900)
        moon(d, 1040, 380, 80)
        return d.render(), (0, 0)

    def back():
        d = D()
        seed('ls_back')
        # far skyline + a clock tower silhouette
        shape(d, [(150, 1250), (150, 600), (190, 560), (230, 600), (230, 1250)], PAL['cobalt_dd'], line=0)
        shape(d, rect(130, 640, 250, 760), PAL['cobalt_dd'], line=0)
        d.poly(np.array(ellipse_pts(190, 700, 34, 34, 16)), PAL['salmon_l'], 0.9)
        ink(d, [(190, 700), (190, 676)], w=3, taper=(0, 0.3))
        ink(d, [(190, 700), (210, 708)], w=3, taper=(0, 0.3))
        chimney_row(d, 1050, PAL['cobalt_dd'], PAL['cobalt_d'], 'ls_ch')
        haze(d, 900, 1300, PAL['peri'], 0.4)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('ls_mid')
        # terrace facade, brick masonry, lit by moon from upper right
        fac = rect(80, 820, 1320, 2050)
        c = shape(d, fac, PAL['cobalt'], line=3.6)
        masonry(d, c, bw=58, bh=26, w=2.0, color=PAL['cobalt_dd'], op=0.8, cracks=5)
        # moonlit diagonal split: right-top is pink lit
        d.group(lambda: flat(d, [(700, 700), (1500, 700), (1500, 1600)], PAL['salmon'], 0.55), clip_pts=c)
        # cornice
        shape(d, rect(60, 790, 1340, 840), PAL['cobalt_l'], line=3.4)
        # windows: dark, with ONE lit window (Juan's)
        for i, (wx, wy) in enumerate([(200, 960), (560, 960), (920, 960), (200, 1390), (920, 1390)]):
            window_frame(d, wx, wy, wx + 260, wy + 330, frame=PAL['cobalt_d'], sky=PAL['cobalt_dd'])
        def lit():
            flat(d, rect(560, 1390, 820, 1720), PAL['gold_l'])
            # silhouette of a man at a desk behind the blind
            flat(d, ellipse_pts(690, 1560, 46, 62, 14), PAL['skin_d'])
            flat(d, rect(620, 1620, 760, 1720), PAL['skin_d'])
            flat(d, rect(560, 1660, 820, 1720), PAL['gold_d'], 0.8)
        window_frame(d, 560, 1390, 820, 1720, frame=PAL['red_d'], inner=lit)
        # door + steps
        shape(d, rect(1060, 1700, 1250, 2050), PAL['red_d'], line=3.4)
        medallion(d, 1100, 1880, 8, PAL['gold'])
        flat(d, rect(0, 2050, SW, SH), PAL['cobalt_dd'])
        masonry(d, rect(0, 2050, SW, SH), bw=120, bh=60, w=2.2, color=PAL['ink'], op=0.5, cracks=3)
        return d.render(), (0, 0)

    def fore():
        d = D()
        seed('ls_fore')
        # lamppost on the left with glint and pink pool
        shape(d, rect(60, 1300, 96, 2300), PAL['black'], line=3)
        shape(d, [(30, 1240), (126, 1240), (110, 1320), (46, 1320)], PAL['black'], line=3)
        flat(d, rect(44, 1250, 112, 1310), PAL['gold_l'])
        glint(d, 78, 1278, 22)
        shaft(d, [(50, 1300), (106, 1300), (360, 2300), (-200, 2300)], PAL['gold_l'], 0.25, 14)
        # railings
        for k in range(12):
            x = 140 + k * 110
            shape(d, rect(x, 1980, x + 14, 2300), PAL['black'], line=2.4)
            shape(d, [(x - 6, 1980), (x + 7, 1950), (x + 20, 1980)], PAL['black'], line=2.4)
        shape(d, rect(120, 2040, 1400, 2060), PAL['black'], line=2.4)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.15), ('back', back, 0.45), ('mid', mid, 1.0), ('fore', fore, 1.5)])

# ===================================================================== S2 London flat, night interior

def london_flat():
    def back():
        d = D()
        wallpaper(d, rect(0, 0, SW, 1700), PAL['cobalt'], PAL['cobalt_l'], PAL['cobalt_d'], 120)
        # window on the left with moon + blackout curtains
        def view():
            flat(d, rect(140, 420, 560, 1060), PAL['cobalt_dd'])
            moon(d, 430, 560, 46)
            chimney_row(d, 980, PAL['cobalt_d'], PAL['cobalt'], 'lf_ch')
        window_frame(d, 140, 420, 560, 1060, frame=PAL['cream_d'], inner=view)
        seed('lf_curtain')
        for s, x in [(-1, 80), (1, 560)]:
            pts = [(x, 360), (x + 120, 360), (x + 110 + s * 10, 1200), (x + 40, 1260), (x - 20, 1200)]
            c = shape(d, pts, PAL['red'], line=3.6)
            light_split(d, c, side=1, cut=10, color=PAL['red_d'], ang=0.1)
            for k in range(4):
                ink(d, [(x + 20 + k * 25, 400), (x + 15 + k * 26, 800), (x + 22 + k * 24, 1200)], w=2.2, color=PAL['red_d'], taper=(0.2, 0.2))
        shape(d, rect(40, 340, 720, 370), PAL['gold_d'], line=3)
        # moonlight shaft from the window: pink patch on the wall, hard diagonal edges
        flat(d, [(560, 1060), (560, 420), (1260, 760), (1400, 1500), (1300, 1700), (760, 1700)], PAL['salmon'], 0.32)
        shaft(d, [(560, 420), (560, 1060), (1300, 1900), (1400, 1100)], PAL['salmon_l'], 0.18, 20)
        # skirting + floor
        shape(d, rect(-20, 1660, SW + 20, 1720), PAL['cream_d'], line=3.2)
        floor_planks(d, 1720, PAL['cobalt_d'], PAL['cobalt_dd'], vp=(700, 1300))
        flat(d, [(560, 1720), (1100, 1720), (1400, 2300), (760, 2300)], PAL['salmon'], 0.28)
        # picture frame on the wall
        seed('lf_frame')
        shape(d, rect(900, 520, 1180, 860), PAL['gold'], line=3.4)
        shape(d, rect(930, 550, 1150, 830), PAL['cream'], line=2.6)
        # little painting: a hen (he trained with chickens)
        shape(d, ellipse_pts(1040, 720, 60, 44, 12), PAL['cream_l'], line=2.6)
        shape(d, ellipse_pts(1090, 670, 22, 22, 10), PAL['cream_l'], line=2.6)
        shape(d, [(1080, 640), (1092, 622), (1100, 644)], PAL['red'], line=2)
        shape(d, [(1110, 668), (1130, 674), (1110, 680)], PAL['gold'], line=2)
        glint(d, 1160, 540, 10)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('lf_desk')
        # desk
        top = [(160, 1500), (1260, 1500), (1320, 1580), (100, 1580)]
        shape(d, top, PAL['red_d'], line=3.6)
        planks(d, np.array(top, float), pw=40, w=1.8, color=INK)
        front = rect(130, 1580, 1290, 1900)
        c = shape(d, front, PAL['red_d'], line=3.6)
        light_split(d, c, side=1, cut=200, color='#6b1a15', ang=0.5)
        for k in range(2):
            shape(d, rect(180 + k * 560, 1620, 640 + k * 560, 1740), PAL['red_d'], line=3)
            medallion(d, 410 + k * 560, 1680, 10, PAL['gold'])
        # radio transmitter (wooden box, dials, key)
        seed('lf_radio')
        box = rect(700, 1180, 1140, 1500)
        c = shape(d, box, PAL['cream_d'], line=3.6)
        light_split(d, c, side=1, cut=120, color=PAL['gold_d'], ang=0.3)
        shape(d, rect(730, 1210, 1110, 1330), PAL['cobalt_dd'], line=3)
        for k in range(3):
            medallion(d, 790 + k * 110, 1410, 26, PAL['cream'])
            ink(d, [(790 + k * 110, 1410), (790 + k * 110 + 14, 1396)], w=3, taper=(0, 0.4))
        for k in range(6):
            dot(d, 760 + k * 60, 1270, 7, [PAL['red'], PAL['gold_l']][k % 2])
        glint(d, 1060, 1230, 12)
        ink(d, [(1000, 1180), (1040, 980), (1120, 900)], w=4, taper=(0.05, 0.4))   # antenna wire
        # typewriter
        seed('lf_type')
        tw = [(220, 1370), (560, 1370), (600, 1500), (180, 1500)]
        shape(d, tw, PAL['black'], line=3.4)
        shape(d, rect(240, 1320, 540, 1372), PAL['black'], line=3)
        shape(d, rect(260, 1200, 520, 1330), PAL['cream_l'], line=2.6)  # paper
        for k in range(6):
            fine(d, [(280, 1230 + k * 16), (500 - rnd(0, 80), 1230 + k * 16)], w=1.6)
        for r in range(3):
            for k in range(9):
                dot(d, 240 + k * 36 + r * 10, 1410 + r * 26, 8, PAL['cream'])
        glint(d, 520, 1360, 9)
        # desk lamp (gold, glint)
        seed('lf_lamp')
        shape(d, [(1180, 1080), (1280, 1080), (1300, 1160), (1160, 1160)], PAL['gold'], line=3.2)
        shape(d, rect(1222, 1160, 1236, 1490), PAL['gold_d'], line=2.6)
        shape(d, ellipse_pts(1229, 1495, 60, 16, 12), PAL['gold_d'], line=2.6)
        glint(d, 1200, 1100, 14)
        return d.render(), (0, 0)

    def fore():
        d = D()
        seed('lf_fore')
        # out-of-focus chair back corner in foreground right
        c = shape(d, [(1180, 1700), (1500, 1650), (1500, 2400), (1220, 2400)], PAL['red_d'], line=4)
        light_split(d, c, side=1, cut=40, color='#5a1512', ang=0.3)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('back', back, 0.7), ('mid', mid, 1.0), ('fore', fore, 1.6)])

# ===================================================================== S3 German office (Abwehr / Berlin)

def german_office():
    def back():
        d = D()
        seed('go_wall')
        flat(d, rect(0, 0, SW, 1700), PAL['cobalt_d'])
        # tall panelling
        for k in range(8):
            x = k * 190 - 20
            c = shape(d, rect(x + 20, 1100, x + 170, 1640), PAL['cobalt_d'], line=2.8)
            light_split(d, c, side=1, cut=40, color=PAL['cobalt_dd'], ang=0.2)
        # large map of Europe on the wall
        seed('go_map')
        m = rect(260, 280, 1140, 980)
        shape(d, rect(240, 260, 1160, 1000), PAL['gold_d'], line=3.6)
        flat(d, m, PAL['cream'])
        # sea
        seaa = [(260, 280), (700, 280), (640, 420), (520, 520), (420, 640), (300, 720), (260, 760)]
        flat(d, seaa, PAL['peri'])
        dash_rows(d, np.array(seaa, float), gap=16, ln=6, w=1.4, color=PAL['cobalt'])
        # coastline / Channel: Britain + France blocks
        shape(d, [(330, 300), (420, 290), (450, 400), (400, 520), (330, 540), (300, 430)], PAL['cream_d'], line=2.8)
        ink(d, [(470, 560), (560, 600), (700, 560), (820, 620), (1000, 600), (1140, 640)], w=2.4, taper=(0.1, 0.1))
        for _ in range(40):
            tick(d, rnd(480, 1120), rnd(640, 960), rnd(0, 3), 6, 1.4, INKR, 0.7)
        # pins
        for (px, py) in [(520, 610), (600, 640), (760, 700)]:
            dot(d, px, py, 7, PAL['red'])
        ink(d, [(460, 600), (520, 620)], w=5, color=PAL['red'], taper=(0.1, 0.4))
        # plain red banners either side
        for x in (60, 1220):
            seed(f'go_ban{x}')
            b = [(x, 120), (x + 130, 120), (x + 130, 1040), (x + 65, 980), (x, 1040)]
            c = shape(d, b, PAL['red'], line=3.4)
            light_split(d, c, side=1, cut=20, color=PAL['red_d'], ang=0.1)
            medallion(d, x + 65, 380, 40, PAL['cream'])
        # lamp-light shaft (warm) from upper left window
        shaft(d, [(0, 0), (380, 0), (1100, 1700), (300, 1700)], PAL['gold_l'], 0.16, 24)
        flat(d, rect(-20, 1640, SW + 20, 1700), PAL['cobalt_dd'])
        floor_planks(d, 1700, PAL['red_d'], PAL['red_d'], vp=(700, 1200))
        flat(d, [(300, 1700), (1100, 1700), (1500, 2300), (600, 2300)], PAL['gold_l'], 0.2)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('go_desk')
        top = [(80, 1560), (1320, 1560), (1400, 1660), (0, 1660)]
        shape(d, top, PAL['black'], line=3.6)
        c = shape(d, rect(20, 1660, 1380, 2000), '#3b1a14', line=3.6)
        planks(d, c, pw=70, w=2, color=INK, vertical=True)
        light_split(d, c, side=1, cut=150, color='#271008', ang=0.4)
        # telegram stack + stamp + phone
        seed('go_props')
        for k in range(4):
            shape(d, [(200 + k * 6, 1500 - k * 10), (480 + k * 4, 1490 - k * 10), (500, 1580 - k * 6), (190, 1590 - k * 6)], PAL['cream_l'], line=2.6)
        shape(d, [(980, 1480), (1120, 1480), (1140, 1580), (960, 1580)], PAL['black'], line=3)
        shape(d, ellipse_pts(1050, 1460, 90, 26, 14), PAL['black'], line=3)
        glint(d, 1000, 1450, 10)
        # desk lamp with green-free gold shade
        shape(d, [(620, 1260), (780, 1260), (820, 1360), (580, 1360)], PAL['gold'], line=3.2)
        shape(d, rect(692, 1360, 708, 1560), PAL['gold_d'], line=2.6)
        glint(d, 650, 1290, 14)
        shaft(d, [(590, 1360), (810, 1360), (980, 1600), (420, 1600)], PAL['gold_l'], 0.3, 10)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('back', back, 0.7), ('mid', mid, 1.0)])

# ===================================================================== S4 Spanish chicken farm, day

def farm():
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['peri'])
        seed('fa_clouds')
        for (x, y) in [(300, 300), (1000, 220), (700, 520)]:
            for k in range(5):
                shape(d, ellipse_pts(x + k * 50 - 100, y + rnd(-20, 20), rnd(60, 90), rnd(36, 50), 12), PAL['cream_l'], line=2.4, lc=INKR)
        # sun with halo
        for k, a in enumerate([0.12, 0.18]):
            d.blur_group(lambda k=k, a=a: d.poly(np.array(ellipse_pts(1150, 420, 200 - k * 60, 200 - k * 60, 20)), PAL['cream_l'], a), 20)
        shape(d, ellipse_pts(1150, 420, 70, 70, 18), PAL['cream_l'], line=2.4, lc=INKR)
        return d.render(), (0, 0)

    def back():
        d = D()
        seed('fa_hills')
        h = [(-50, 1100), (200, 880), (500, 960), (800, 820), (1100, 930), (1450, 860), (1450, 1500), (-50, 1500)]
        c = shape(d, h, PAL['gold'], line=3.2)
        d.group(lambda: flat(d, [(600, 800), (1500, 800), (1500, 1500), (1000, 1500)], PAL['cobalt_l'], 0.55), clip_pts=c)
        for _ in range(60):
            tick(d, rnd(0, SW), rnd(900, 1400), -1.4, 8, 1.6, INKR, 0.7)
        # olive trees
        for x in (150, 420, 1200):
            seed(f'fa_tree{x}')
            shape(d, rect(x - 10, 1000, x + 10, 1120), PAL['black'], line=2)
            barbed(d, ellipse_pts(x, 980, 70, 50, 12), PAL['cobalt'], line=2.6, barb=8)
        haze(d, 800, 1400, PAL['cream_l'], 0.3)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('fa_mid')
        # coop: plank shed with sunlit front and blue-violet shadow side
        c = shape(d, [(700, 1150), (1300, 1150), (1300, 1700), (700, 1700)], PAL['red'], line=3.6)
        planks(d, c, pw=50, w=2.0, color=INK, vertical=True)
        shape(d, [(1300, 1150), (1420, 1200), (1420, 1720), (1300, 1700)], PAL['cobalt'], line=3.4)
        shape(d, [(660, 1160), (1000, 980), (1340, 1160)], PAL['red_d'], line=3.6)
        shape(d, rect(900, 1420, 1060, 1700), PAL['black'], line=3)
        # ground (warm, sunlit) with violet cast shadows
        g = shape(d, rect(-50, 1500, SW + 50, SH + 50), PAL['cream'], line=0)
        flat(d, [(1300, 1700), (1450, 1700), (1450, 2000), (900, 2000)], PAL['cobalt_l'], 0.5)
        for _ in range(140):
            tick(d, rnd(0, SW), rnd(1500, SH), gauss(0.3), rnd(6, 12), 1.6, INKR, 0.7)
        # fence
        for k in range(8):
            x = k * 90
            shape(d, rect(x, 1400, x + 22, 1640), PAL['cream_d'], line=2.6)
        shape(d, rect(-10, 1450, 700, 1470), PAL['cream_d'], line=2.4)
        shape(d, rect(-10, 1540, 700, 1560), PAL['cream_d'], line=2.4)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.15), ('back', back, 0.5), ('mid', mid, 1.0)])

# ===================================================================== S5 Madrid street with the British embassy door, day

def madrid_street():
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['peri'])
        seed('ms_cl')
        for (x, y) in [(400, 260), (1100, 380)]:
            for k in range(4):
                shape(d, ellipse_pts(x + k * 46, y + rnd(-14, 14), rnd(50, 70), rnd(30, 40), 12), PAL['cream_l'], line=2.2, lc=INKR)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('ms_fac')
        fac = rect(-20, 520, SW + 20, 2000)
        c = shape(d, fac, PAL['cream'], line=3.6)
        masonry(d, c, bw=90, bh=40, w=1.8, color=PAL['cream_d'], op=0.9, cracks=8)
        # sun from upper-left: hard diagonal blue-violet shadow on right
        d.group(lambda: flat(d, [(900, 500), (1500, 500), (1500, 2100), (300, 2100)], PAL['cobalt_l'], 0.6), clip_pts=c)
        # balconies
        for x in (120, 1000):
            shape(d, rect(x, 700, x + 260, 980), PAL['cobalt_d'], line=3)
            for k in range(9):
                shape(d, rect(x - 10 + k * 32, 900, x - 2 + k * 32, 1010), PAL['black'], line=2)
            shape(d, rect(x - 20, 890, x + 280, 906), PAL['black'], line=2.4)
            shape(d, rect(x - 20, 1006, x + 280, 1020), PAL['black'], line=2.4)
        # grand door
        seed('ms_door')
        arch = [(440, 2000), (440, 1240), (520, 1120), (700, 1080), (880, 1120), (960, 1240), (960, 2000)]
        shape(d, arch, PAL['cream_d'], line=4)
        door = [(480, 2000), (480, 1260), (560, 1160), (700, 1130), (840, 1160), (920, 1260), (920, 2000)]
        c = shape(d, door, '#5a2a1a', line=3.6)
        planks(d, c, pw=55, w=2, color=INK, vertical=True)
        ink(d, [(700, 1140), (700, 2000)], w=4, taper=(0, 0))
        for s in (-1, 1):
            medallion(d, 700 + s * 40, 1600, 14, PAL['gold'])
            glint(d, 700 + s * 40 - 4, 1594, 7)
        # brass plaque + lion-and-crown style crest (simple crown)
        shape(d, rect(1000, 1400, 1180, 1520), PAL['gold'], line=3)
        for k in range(4):
            fine(d, [(1020, 1430 + k * 20), (1160, 1430 + k * 20)], w=1.6)
        glint(d, 1160, 1410, 10)
        shape(d, [(620, 1000), (640, 950), (670, 990), (700, 930), (730, 990), (760, 950), (780, 1000)], PAL['gold'], line=3)
        # flag on a pole above the door
        shape(d, rect(1220, 560, 1234, 1100), PAL['black'], line=2.4)
        # pavement
        flat(d, rect(-20, 2000, SW + 20, SH + 20), PAL['cobalt_l'])
        masonry(d, rect(-20, 2000, SW + 20, SH + 20), bw=110, bh=50, w=2, color=PAL['cobalt_d'], op=0.7, cracks=4)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.2), ('mid', mid, 1.0)])

# ===================================================================== S6 Lisbon café, day

def lisbon_cafe():
    def back():
        d = D()
        seed('lc_tiles')
        # azulejo tiled wall: cobalt medallions on cream
        wall = rect(0, 0, SW, 1650)
        flat(d, wall, PAL['cream'])

        def tiles():
            for j in range(0, 1700, 110):
                for i in range(0, 1500, 110):
                    ink(d, [(i, j), (i + 110, j)], w=1.6, color=PAL['cream_d'], taper=(0, 0))
                    ink(d, [(i, j), (i, j + 110)], w=1.6, color=PAL['cream_d'], taper=(0, 0))
                    medallion(d, i + 55, j + 55, 26, PAL['peri'], PAL['cobalt'])
                    for k in range(4):
                        a = k * math.pi / 2 + math.pi / 4
                        dot(d, i + 55 + math.cos(a) * 44, j + 55 + math.sin(a) * 44, 5, PAL['cobalt'])
        d.group(tiles, clip_pts=np.array(wall, float))
        # big window: Lisbon street, yellow tram, hills
        def view():
            flat(d, rect(200, 300, 1200, 1150), PAL['peri'])
            seed('lc_view')
            for k in range(7):
                x = 200 + k * 150
                h = rnd(200, 380)
                c = shape(d, rect(x, 1150 - h - 200, x + 150, 1150), [PAL['cream'], PAL['salmon'], PAL['cream_d']][k % 3], line=2.6)
                for r in range(3):
                    shape(d, rect(x + 30, 1150 - h - 160 + r * 90, x + 60, 1150 - h - 110 + r * 90), PAL['cobalt_d'], line=2)
                flat(d, [(x, 1150 - h - 200), (x + 75, 1150 - h - 260), (x + 150, 1150 - h - 200)], PAL['red'])
            # tram
            seed('lc_tram')
            c = shape(d, rect(380, 860, 900, 1100), PAL['gold'], line=3.4)
            light_split(d, c, side=1, cut=150, color=PAL['gold_d'], ang=0.3)
            for k in range(5):
                shape(d, rect(410 + k * 96, 890, 480 + k * 96, 980), PAL['cobalt_l'], line=2.4)
            shape(d, rect(380, 1060, 900, 1100), PAL['cream_l'], line=2.4)
            ink(d, [(640, 860), (640, 720), (760, 680)], w=3, taper=(0, 0.2))
            ink(d, [(160, 700), (1240, 680)], w=2, color=INKR, taper=(0, 0))
        window_frame(d, 200, 300, 1200, 1150, frame=PAL['cobalt_d'], panes=(3, 2), inner=view)
        # sunlight shaft through the window onto the floor/table
        shaft(d, [(200, 300), (1200, 300), (1500, 2300), (400, 2300)], PAL['cream_l'], 0.22, 22)
        flat(d, rect(-20, 1620, SW + 20, 1660), PAL['cobalt_d'])
        floor_planks(d, 1660, PAL['salmon'], PAL['salmon'], vp=(700, 1200))
        flat(d, [(0, 1660), (300, 1660), (100, 2300), (-50, 2300)], PAL['cobalt_l'], 0.5)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('lc_table')
        # small marble café table
        top = ellipse_pts(700, 1600, 440, 90, 24)
        c = shape(d, top, PAL['cream_l'], line=3.6)
        d.group(lambda: flat(d, [(900, 1450), (1200, 1450), (1200, 1750), (700, 1750)], PAL['lilac_d'], 0.6), clip_pts=c)
        for _ in range(5):
            crack(d, rnd(400, 1000), rnd(1560, 1640), rnd(0, 6), rnd(30, 70), 1.4, depth=1, color=PAL['lilac_d'])
        shape(d, rect(680, 1680, 720, 2100), PAL['black'], line=3)
        shape(d, ellipse_pts(700, 2100, 160, 30, 14), PAL['black'], line=3)
        # coffee cup + saucer with steam
        seed('lc_cup')
        shape(d, ellipse_pts(1000, 1590, 70, 18, 14), PAL['cream'], line=2.6)
        shape(d, [(950, 1520), (1050, 1520), (1040, 1590), (960, 1590)], PAL['cream_l'], line=2.8)
        shape(d, ellipse_pts(1000, 1520, 50, 12, 12), '#3b1a10', line=2.4)
        glint(d, 1030, 1540, 7)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('back', back, 0.7), ('mid', mid, 1.0)])

# ===================================================================== S7 MI5 office, day

def mi5_office():
    def back():
        d = D()
        seed('mi_wall')
        flat(d, rect(0, 0, SW, 1700), PAL['cobalt_l'])
        dash_rows(d, np.array(rect(0, 0, SW, 1700), float), gap=40, ln=8, ang=math.pi / 2, w=1.6, color=PAL['cobalt'], op=0.6)
        # tall window right with shaft
        def view():
            flat(d, rect(900, 240, 1260, 1080), PAL['peri'])
            seed('mi_view')
            for k in range(4):
                x = 900 + k * 90
                shape(d, rect(x, 760 - k * 40, x + 90, 1080), PAL['cobalt'], line=2.4)
            # barrage balloon in the sky
            shape(d, ellipse_pts(1080, 430, 80, 36, 14), PAL['cream_d'], line=2.6)
            shape(d, [(1150, 430), (1190, 400), (1190, 460)], PAL['cream_d'], line=2.4)
            ink(d, [(1080, 466), (1060, 1080)], w=1.6, color=INKR, taper=(0, 0))
        window_frame(d, 900, 240, 1260, 1080, frame=PAL['cream_d'], panes=(2, 3), inner=view)
        # criss-cross blast tape
        ink(d, [(900, 240), (1260, 1080)], w=7, color=PAL['cream_l'], taper=(0, 0))
        ink(d, [(1260, 240), (900, 1080)], w=7, color=PAL['cream_l'], taper=(0, 0))
        flat(d, [(900, 1080), (1260, 1080), (900, 1700), (300, 1700)], PAL['cream_l'], 0.35)
        shaft(d, [(900, 240), (1260, 240), (700, 2300), (-100, 2300)], PAL['cream_l'], 0.18, 24)
        # filing cabinets on the left
        for k in range(3):
            seed(f'mi_cab{k}')
            x = 60 + k * 250
            c = shape(d, rect(x, 900, x + 230, 1680), PAL['cream_d'], line=3.6)
            light_split(d, c, side=-1, cut=-60, color=PAL['cobalt'], ang=0.1)
            for r in range(4):
                shape(d, rect(x + 20, 930 + r * 185, x + 210, 1090 + r * 185), PAL['cream_d'], line=2.6)
                shape(d, rect(x + 90, 990 + r * 185, x + 140, 1006 + r * 185), PAL['gold'], line=2)
                glint(d, x + 132, 994 + r * 185, 6)
        # stack of folders on cabinets
        for k in range(5):
            shape(d, rect(80 + k * 6, 860 - k * 16, 300 + k * 4, 880 - k * 16), [PAL['red'], PAL['cream'], PAL['gold']][k % 3], line=2.4)
        # clock
        shape(d, ellipse_pts(640, 500, 80, 80, 18), PAL['cream_l'], line=3.4)
        for k in range(12):
            a = k * math.pi / 6
            tick(d, 640 + math.cos(a) * 64, 500 + math.sin(a) * 64, a, 8, 2.2)
        ink(d, [(640, 500), (640, 450)], w=4, taper=(0, 0.4))
        ink(d, [(640, 500), (680, 520)], w=4, taper=(0, 0.4))
        floor_planks(d, 1700, PAL['red_d'], PAL['red_d'], vp=(700, 1200))
        flat(d, [(300, 1700), (900, 1700), (700, 2300), (-100, 2300)], PAL['cream_l'], 0.25)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('mi_desk')
        top = [(120, 1560), (1280, 1560), (1360, 1650), (40, 1650)]
        shape(d, top, PAL['cream_d'], line=3.6)
        c = shape(d, rect(60, 1650, 1340, 2000), PAL['red_d'], line=3.6)
        planks(d, c, pw=60, w=2, color=INK, vertical=True)
        light_split(d, c, side=-1, cut=-200, color='#5a1512', ang=0.3)
        # telephone + papers + teacup
        shape(d, [(200, 1490), (360, 1490), (380, 1570), (180, 1570)], PAL['black'], line=3)
        shape(d, ellipse_pts(280, 1470, 100, 26, 14), PAL['black'], line=3)
        glint(d, 230, 1460, 9)
        for k in range(3):
            shape(d, [(560 + k * 8, 1500 - k * 8), (860, 1494 - k * 8), (880, 1580), (550, 1586)], PAL['cream_l'], line=2.4)
        shape(d, [(1050, 1500), (1140, 1500), (1130, 1560), (1060, 1560)], PAL['cream_l'], line=2.6)
        shape(d, ellipse_pts(1095, 1500, 45, 10, 12), '#5a2a1a', line=2.2)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('back', back, 0.7), ('mid', mid, 1.0)])

# ===================================================================== S8 Beach at night (Normandy / Calais)

def beach(kind='calais'):
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['cobalt_d'])
        stars(d, 60, 800)
        moon(d, 300, 420, 74)
        return d.render(), (0, 0)

    def back():
        d = D()
        seed('bb_sea')
        sea = rect(-50, 1000, SW + 50, 1500)
        flat(d, sea, PAL['cobalt'])
        # moon path on water (salmon dashes)
        for j in range(30):
            y = 1010 + j * 16
            w_ = 30 + j * 6
            for _ in range(3):
                x = 300 + gauss(w_)
                tick(d, x, y, 0, rnd(16, 40), 3, PAL['salmon_l'], 0.85)
        dash_rows(d, np.array(sea, float), gap=22, ln=10, w=1.6, color=PAL['cobalt_d'])
        # chalk cliffs on the right
        cl = [(800, 1060), (900, 760), (1100, 700), (1450, 720), (1450, 1260), (800, 1260)]
        c = shape(d, cl, PAL['salmon'], line=3.4)
        d.group(lambda: flat(d, [(1050, 600), (1500, 600), (1500, 1400), (1200, 1400)], PAL['cobalt_l'], 0.75), clip_pts=c)
        for _ in range(6):
            crack(d, rnd(900, 1300), rnd(800, 1100), 1.4, rnd(60, 140), 2, color=INK)
        haze(d, 900, 1200, PAL['peri'], 0.3)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('bb_sand')
        sand = [(-50, 1420), (400, 1380), (900, 1440), (1450, 1400), (1450, SH + 50), (-50, SH + 50)]
        c = shape(d, sand, PAL['salmon'], line=3.4)
        # moonlit pink vs cobalt shadow split by a hard diagonal
        d.group(lambda: flat(d, [(600, 1300), (1500, 1300), (1500, 2400), (-200, 2400)], PAL['cobalt_l'], 0.7), clip_pts=c)
        dots_in(d, np.array(sand, float), 260, 1.4, INKR)
        # anti-tank hedgehogs + barbed wire
        for (x, y, s) in [(200, 1600, 1.0), (1150, 1640, 1.1), (700, 1560, 0.7)]:
            seed(f'hh{x}')
            for a in (0.6, -0.6, 1.57):
                ca, sa = math.cos(a), math.sin(a)
                shape(d, [(x - ca * 90 * s - sa * 8, y - sa * 90 * s + ca * 8), (x + ca * 90 * s - sa * 8, y + sa * 90 * s + ca * 8),
                          (x + ca * 90 * s + sa * 8, y + sa * 90 * s - ca * 8), (x - ca * 90 * s + sa * 8, y - sa * 90 * s - ca * 8)], PAL['black'], line=2.4, jit=0.4)
        seed('bb_wire')
        pts = [(x, 1500 + 10 * math.sin(x / 30)) for x in range(-20, 1450, 20)]
        ink(d, pts, w=2.4, taper=(0, 0))
        for x in range(0, 1440, 40):
            for k in (-1, 1):
                tick(d, x, 1500 + 10 * math.sin(x / 30), 0.8 * k, 12, 1.8)
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.15), ('back', back, 0.45), ('mid', mid, 1.0)])

# ===================================================================== S9 Cemetery in rain (dusk)

def cemetery():
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['peri'])
        seed('ce_clouds')
        for j in range(7):
            band = [(-50, 120 + j * 150), (400, 100 + j * 150 + rnd(-30, 30)), (900, 130 + j * 150 + rnd(-30, 30)), (1450, 110 + j * 150),
                    (1450, 180 + j * 150), (900, 200 + j * 150), (400, 170 + j * 150), (-50, 190 + j * 150)]
            shape(d, band, [PAL['cobalt_l'], PAL['lilac_d']][j % 2], line=2.0, lc=INKR, smooth=True)
        haze(d, 800, 1300, PAL['lilac'], 0.4)
        return d.render(), (0, 0)

    def mid():
        d = D()
        seed('ce_ground')
        g = [(-50, 1300), (500, 1250), (1000, 1320), (1450, 1260), (1450, SH + 50), (-50, SH + 50)]
        c = shape(d, g, PAL['cobalt'], line=3.4)
        for _ in range(200):
            tick(d, rnd(0, SW), rnd(1300, SH), -1.5 + gauss(0.3), rnd(8, 14), 1.6, PAL['cobalt_d'])
        # far stones
        for k in range(6):
            seed(f'ce_far{k}')
            x = 80 + k * 230
            shape(d, [(x, 1340), (x, 1220), (x + 40, 1180), (x + 80, 1220), (x + 80, 1340)], PAL['cobalt_l'], line=2.6)
        # THE grave (centre): stone with name + fresh mound + flowers
        seed('ce_grave')
        st = [(480, 1900), (480, 1440), (560, 1340), (700, 1310), (840, 1340), (920, 1440), (920, 1900)]
        c = shape(d, st, PAL['cream_d'], line=4)
        light_split(d, c, side=1, cut=60, color=PAL['cobalt_l'], ang=0.3)
        masonry(d, c, bw=400, bh=600, w=1.6, color=INKR, op=0.6, cracks=4)
        mound = [(380, 2020), (500, 1900), (900, 1900), (1020, 2020)]
        shape(d, mound + [(1020, 2100), (380, 2100)], PAL['red_d'], line=3.4)
        for k in range(5):
            floral(d, 560 + k * 70, 1930 + (k % 2) * 20, 14, [PAL['red_l'], PAL['gold']][k % 2], PAL['cream_l'])
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.2), ('mid', mid, 1.0)])

# ===================================================================== S10 Sea at sunset with a steamship

def sea_ship():
    def sky():
        d = D()
        flat(d, rect(0, 0, SW, SH), PAL['salmon'])
        flat(d, rect(0, 0, SW, 600), PAL['peri'])
        flat(d, rect(0, 600, SW, 900), PAL['lilac'])
        for k, a in enumerate([0.12, 0.2]):
            d.blur_group(lambda k=k, a=a: d.poly(np.array(ellipse_pts(700, 1000, 300 - k * 100, 300 - k * 100, 24)), PAL['gold_l'], a), 26)
        seed('sun')
        shape(d, ellipse_pts(700, 1020, 120, 120, 24), PAL['gold_l'], line=2.4, lc=INKR)
        for j in range(4):
            seed(f'sc{j}')
            shape(d, ellipse_pts(rnd(100, 1300), 300 + j * 140, rnd(160, 260), rnd(20, 34), 12), PAL['cream_l'], line=2.0, lc=INKR)
        return d.render(), (0, 0)

    def back():
        d = D()
        seed('ss_sea')
        sea = rect(-50, 1080, SW + 50, SH + 50)
        flat(d, sea, PAL['cobalt'])
        for j in range(40):
            y = 1090 + j ** 1.5 * 6
            for _ in range(int(3 + j / 3)):
                x = 700 + gauss(40 + j * 12)
                tick(d, x, y, 0, rnd(20, 50), 3.4, PAL['gold_l'], 0.9)
        dash_rows(d, np.array(sea, float), gap=26, ln=12, w=1.8, color=PAL['cobalt_d'])
        return d.render(), (0, 0)

    return dict(size=(SW, SH), layers=[('sky', sky, 0.2), ('back', back, 0.6)])


SETS = dict(london_street=london_street, london_flat=london_flat, german_office=german_office, farm=farm,
            madrid_street=madrid_street, lisbon_cafe=lisbon_cafe, mi5_office=mi5_office, beach=beach,
            cemetery=cemetery, sea_ship=sea_ship)
