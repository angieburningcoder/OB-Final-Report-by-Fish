"""Pixel storyboard scenes (Y2K, low saturation) -> PNG."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import make_icons as MI

C = MI.C
C.update(skin="#FBE5D3", hair="#4A3B42", sky="#F3F8F7")
GW, GH, SC = 80, 50, 6   # grid -> 480x300

def rgba(c):
    return Image.new("RGBA", (1, 1), C.get(c, c)).getpixel((0, 0))

def outline(im):
    W, H = im.size[0] + 2, im.size[1] + 2
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, (1, 1), im)
    a = out.split()[3].load(); o = out.load(); ink = rgba("ink")
    edge = []
    for y in range(H):
        for x in range(W):
            if a[x, y] == 0 and any(0 <= x+dx < W and 0 <= y+dy < H and a[x+dx, y+dy] > 0
                                    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                edge.append((x, y))
    for p in edge: o[p] = ink
    return out

def icon(name, flip=False):
    im = outline(MI.ICONS[name]())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def small(im, f=0.5):
    w, h = im.size
    return im.resize((max(1, int(w*f)), max(1, int(h*f))), Image.NEAREST)

def guy(body="t", mood="ok", arm="down", back=False, hair="hair"):
    im = Image.new("RGBA", (16, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # arms behind body
    if arm == "up":
        d.line([(13, 12), (15, 5)], fill=C["skin"], width=2); d.line([(2, 12), (0, 5)], fill=C["skin"], width=2)
    elif arm == "fwd":
        d.line([(12, 12), (15, 13)], fill=C["skin"], width=2); d.line([(3, 12), (2, 17)], fill=C["skin"], width=2)
    elif arm == "one":
        d.line([(13, 12), (15, 6)], fill=C["skin"], width=2); d.line([(3, 12), (2, 17)], fill=C["skin"], width=2)
    else:
        d.line([(12, 12), (14, 17)], fill=C["skin"], width=2); d.line([(3, 12), (1, 17)], fill=C["skin"], width=2)
    d.rounded_rectangle((3, 10, 12, 19), 2, fill=C[body])
    d.rectangle((4, 20, 6, 23), fill=C["ink"]); d.rectangle((9, 20, 11, 23), fill=C["ink"])
    d.ellipse((3, 0, 12, 9), fill=C["skin"])
    d.rectangle((3, 0, 12, 2), fill=C[hair]); d.point((3, 3), fill=C[hair]); d.point((12, 3), fill=C[hair])
    if back:
        d.ellipse((3, 0, 12, 8), fill=C[hair])
    else:
        d.point((6, 5), fill=C["ink"]); d.point((9, 5), fill=C["ink"])
        if mood == "ok":
            d.line([(6, 7), (9, 7)], fill=C["p"]); d.point((5, 6), fill=C["p"]); d.point((10, 6), fill=C["p"])
        elif mood == "sad":
            d.line([(6, 7), (9, 7)], fill=C["ink"]); d.point((5, 8), fill=C["ink"]); d.point((10, 8), fill=C["ink"])
            d.point((5, 6), fill=C["b"])  # tear
        else:
            d.line([(6, 7), (9, 7)], fill=C["ink"])
    return outline(im)

def scene(sky="sky", ground="tl"):
    im = Image.new("RGBA", (GW, GH), C[sky]); d = ImageDraw.Draw(im)
    d.rectangle((0, GH - 9, GW, GH), fill=C[ground])
    d.line([(0, GH - 9), (GW, GH - 9)], fill=C["edge"] if "edge" in C else "#CFE0DC")
    # pixel cloud
    for cx, cy in ((12, 7), (62, 5)):
        d.rectangle((cx, cy, cx + 8, cy + 2), fill=C["w"]); d.rectangle((cx + 2, cy - 2, cx + 6, cy), fill=C["w"])
    return im, d

def put(sc, sprite, x, y_foot):
    sc.alpha_composite(sprite, (x, y_foot - sprite.size[1]))

def bubble(d, x, y, w, h, fill="w"):
    d.rectangle((x, y, x + w, y + h), fill=C[fill], outline=C["ink"])
    d.polygon([(x + 3, y + h), (x + 7, y + h), (x + 2, y + h + 4)], fill=C[fill], outline=C["ink"])
    d.line([(x + 4, y + h), (x + 6, y + h)], fill=C[fill])

def save(sc, name, out):
    sc.resize((GW * SC, GH * SC), Image.NEAREST).save(os.path.join(out, name + ".png"))

FOOT = GH - 9

def build(out):
    os.makedirs(out, exist_ok=True)
    # ---- RQ3 story: Wayne ----
    s, d = scene()
    # desk + laptop
    d.rectangle((40, 30, 70, 32), fill=C["v"]); d.rectangle((43, 32, 45, FOOT), fill=C["vd"]); d.rectangle((65, 32, 67, FOOT), fill=C["vd"])
    put(s, small(icon("lens"), .75), 50, 30)
    put(s, guy("t", "ok", "up"), 20, FOOT)
    put(s, small(icon("bolt"), .6), 6, 24)
    put(s, small(icon("star"), .45), 68, 16); put(s, small(icon("star"), .35), 36, 14)
    save(s, "rq3_01_build", out)

    s, d = scene()
    put(s, guy("t", "sad", "fwd"), 10, FOOT)
    put(s, small(icon("api"), .6), 28, FOOT - 2)
    put(s, guy("v", "flat", "down", back=True), 56, FOOT)
    for i in range(3):
        d.rectangle((70, FOOT - 5 - i * 6, 77, FOOT - 1 - i * 6), fill=C["y"], outline=C["ink"])
    put(s, small(icon("hourglass"), .55), 34, 18)
    bubble(d, 48, 4, 26, 9); d.line([(52, 8), (68, 8)], fill=C["g"]); d.line([(52, 10), (62, 10)], fill=C["g"])
    save(s, "rq3_02_wait_sales", out)

    s, d = scene()
    # stairs
    for i in range(4):
        d.rectangle((32 + i * 10, FOOT - 4 - i * 3, 78, FOOT), fill=[C["t"], C["b"], C["v"], C["p"]][i], outline=C["ink"])
    put(s, guy("v", "ok", "up"), 64, FOOT - 13)
    put(s, small(icon("trophy"), .5), 50, FOOT - 10)
    put(s, guy("t", "flat", "down"), 8, FOOT)
    d.line([(36, 10), (44, 18)], fill=C["r"], width=2); d.line([(44, 10), (36, 18)], fill=C["r"], width=2)
    save(s, "rq3_03_promotion", out)

    s, d = scene(ground="vl")
    put(s, icon("exit_door"), 46, FOOT)
    put(s, guy("t", "flat", "down", back=True), 30, FOOT)
    put(s, small(icon("battery_low"), .6), 6, 16)
    save(s, "rq3_04_leave", out)

    # ---- Pod 90-day pilot ----
    s, d = scene(ground="yl")
    d.line([(40, 6), (40, FOOT - 22)], fill=C["ink"]); d.polygon([(41, 6), (52, 9), (41, 12)], fill=C["p"], outline=C["ink"])
    put(s, guy("t", "ok", "one"), 18, FOOT); put(s, guy("v", "ok", "up"), 34, FOOT); put(s, guy("p", "ok", "one"), 50, FOOT)
    put(s, small(icon("target"), .55), 66, 22)
    save(s, "pod_01_team", out)

    s, d = scene(ground="yl")
    put(s, icon("building"), 54, FOOT)
    put(s, guy("t", "ok", "fwd"), 10, FOOT); put(s, guy("v", "ok", "fwd"), 26, FOOT)
    d.rectangle((40, 14, 52, 24), fill=C["ink"]); d.rectangle((41, 15, 51, 17), fill=C["t"])
    d.line([(42, 21), (45, 19), (48, 20), (51, 16)], fill=C["y"])
    save(s, "pod_02_demo", out)

    s, d = scene(ground="yl")
    put(s, icon("api"), 8, FOOT - 4)
    put(s, icon("money_up"), 34, FOOT - 4)
    put(s, guy("b", "ok", "up"), 62, FOOT)
    put(s, small(icon("heart"), .4), 70, 16)
    save(s, "pod_03_pilot", out)

    s, d = scene(ground="yl")
    put(s, icon("checklist"), 4, FOOT - 2)
    put(s, guy("t", "ok", "up"), 32, FOOT); put(s, guy("v", "ok", "up"), 48, FOOT)
    put(s, small(icon("trophy"), .6), 64, 20)
    put(s, small(icon("star"), .4), 30, 14); put(s, small(icon("star"), .35), 50, 12)
    save(s, "pod_04_review", out)

if __name__ == "__main__":
    build(sys.argv[1])
    print("ok")
