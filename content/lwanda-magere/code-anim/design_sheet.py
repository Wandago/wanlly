"""Step 2 deliverable: design sheet for cast, props and sets with the locked palette."""
import sys

from PIL import Image, ImageDraw, ImageFont

import cast
import sets
from kit import render, PALETTE, INK

FONT = "fonts/Fredoka.ttf"


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def paste(canvas, im, x, y, scale=1.0):
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    canvas.alpha_composite(im, (int(x), int(y)))


def lwanda_full(expr="neutral"):
    W, H = 1000, 1900
    c = Image.new("RGBA", (W, H))
    armL = render(300, 800, cast.lwanda_arm(-1))
    armR = render(300, 800, cast.lwanda_arm(1))
    torso = render(1000, 1100, cast.lwanda_torso())
    head = render(600, 880, cast.lwanda_head(expr))
    oy = 760
    c.alpha_composite(torso, (0, oy))
    c.alpha_composite(armL, (-10, oy + 230))
    c.alpha_composite(armR, (710, oy + 230))
    c.alpha_composite(head, (200, oy + 165 - 800))
    return c


def bride_full(expr="neutral"):
    W, H = 700, 2100
    c = Image.new("RGBA", (W, H))
    body = render(700, 1500, cast.bride_body())
    head = render(600, 760, cast.bride_head(expr))
    oy = 560
    c.alpha_composite(body, (0, oy))
    c.alpha_composite(head, (50, oy + 40 + 70 - 640))
    return c


def main(out):
    S = Image.new("RGBA", (4200, 4000), "#e9dfd0")
    d = ImageDraw.Draw(S)
    d.text((80, 50), "LWANDA MAGERE  -  design sheet (drawn in code)", font=font(92), fill=INK)

    # palette
    d.text((80, 190), "LOCKED PALETTE", font=font(50), fill=INK)
    for i, (name, hx) in enumerate(PALETTE):
        x = 80 + i * 370
        d.rounded_rectangle((x, 260, x + 330, 380), 18, fill=hx, outline=INK, width=4)
        d.text((x, 392), f"{name}\n{hx}", font=font(34, "Medium"), fill=INK)

    # LWANDA
    d.text((80, 520), "LWANDA  (huge build  |  stone skin  |  colossal jaw  |  white plume)", font=font(50), fill=INK)
    paste(S, lwanda_full("neutral"), 40, 560, .78)
    for i, e in enumerate(["neutral", "blink", "pain", "anger", "shock", "joy"]):
        h = render(600, 880, cast.lwanda_head(e)).crop((0, 40, 600, 880))
        x, y = 860 + (i % 3) * 430, 600 + (i // 3) * 640
        paste(S, h, x, y, .7)
        d.text((x + 130, y + 590), e, font=font(40), fill=INK)

    # BRIDE
    d.text((2240, 520), "THE BRIDE  (thin build  |  cropped hair  |  coil earrings  |  saffron wrap)",
           font=font(50), fill=INK)
    paste(S, bride_full("smug"), 2200, 600, .74)
    for i, e in enumerate(["neutral", "blink", "smug", "cold", "shock", "fear"]):
        h = render(600, 760, cast.bride_head(e)).crop((0, 100, 600, 700))
        x, y = 2760 + (i % 3) * 470, 640 + (i // 3) * 620
        paste(S, h, x, y, .74)
        d.text((x + 150, y + 450), e, font=font(40), fill=INK)

    # PROPS
    d.text((80, 2120), "PROPS", font=font(50), fill=INK)
    paste(S, render(900, 400, cast.bride_arm_blade()), 60, 2160, .9)
    paste(S, render(1200, 120, cast.spear()), 60, 2520, .9)
    paste(S, render(1200, 120, cast.spear(broken=True)), 60, 2640, .9)
    paste(S, render(300, 300, cast.oil_lamp()), 900, 2560, .9)
    shadow = Image.new("RGBA", (900, 1200), "#e8866c")
    paste(shadow, render(900, 1100, cast.shadow_profile()), 0, 100)
    paste(shadow, render(900, 1100, cast.blood_cut(1.0, 1.0)), 0, 100)
    paste(S, shadow, 1200, 2180, .62)
    d.text((1200, 2930), "shadow + the cut", font=font(36, "Medium"), fill=INK)

    # SETS
    d.text((1840, 2120), "SETS  (layers: back / mid / fore for parallax)", font=font(50), fill=INK)
    hut = sets.hut_night()
    base = Image.new("RGBA", (sets.SET_W, sets.SET_H))
    for k in ("back", "mid"):
        w, h, body = hut[k]
        base.alpha_composite(render(w, h, body))
    base.alpha_composite(render(900, 1100, cast.shadow_profile()), (520, 520))
    base.alpha_composite(render(300, 300, cast.oil_lamp()), (380, 1520))
    paste(S, base, 1840, 2200, .7)
    d.text((1840, 3900 - 20), "hut - night", font=font(36, "Medium"), fill=INK)
    day = sets.battle_day()
    base2 = Image.new("RGBA", (sets.SET_W, sets.SET_H))
    for k in ("sky", "hills", "ground"):
        w, h, body = day[k]
        base2.alpha_composite(render(w, h, body))
    paste(S, base2, 2900, 2200, .7)
    d.text((2900, 3880), "battlefield - day", font=font(36, "Medium"), fill=INK)

    S.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
