"""Y2K low-saturation pixel-art icons -> PNG (raster, no vector)."""
import os, sys
from PIL import Image, ImageDraw

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
N = 24          # pixel grid
S = 12          # upscale factor -> 312px incl. padding

C = dict(
    t="#86C3B6", td="#4C8C7F", tl="#E6F3EF",
    b="#9DB0CF", bd="#5E749B", bl="#ECF1F8",
    v="#B9A8D4", vd="#8670A6", vl="#F3EFF9",
    p="#DEA8B6", pd="#AF6A80", pl="#FAEEF1",
    y="#E4C88E", yd="#A6853E", yl="#FAF4E3",
    w="#FFFFFF", ink="#2F3A3F", r="#D2708A", g="#DCE7E4",
)

def new():
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def px(d, pts, c):
    for x, y in pts:
        d.point((x, y), fill=C[c])

def finish(im, name, sparkle=True):
    # 1px ink outline around opaque pixels
    W = N + 2
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    out.paste(im, (1, 1), im)
    a = out.split()[3].load()
    o = out.load()
    ink = Image.new("RGBA", (1, 1), C["ink"]).getpixel((0, 0))
    edge = []
    for y in range(W):
        for x in range(W):
            if a[x, y] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < W and a[nx, ny] > 0:
                        edge.append((x, y)); break
    for x, y in edge:
        o[x, y] = ink
    if sparkle:  # Y2K four-point sparkle, top-right
        sp = [(W - 3, 0), (W - 3, 2), (W - 4, 1), (W - 2, 1), (W - 3, 1)]
        for x, y in sp:
            if a[x, y] == 0 and (x, y) not in edge:
                o[x, y] = Image.new("RGBA", (1, 1), C["y"]).getpixel((0, 0))
    big = out.resize((W * S, W * S), Image.NEAREST)
    big.save(os.path.join(OUT, f"{name}.png"))
    return big

ICONS = {}
def icon(f):
    ICONS[f.__name__] = f
    return f

# ---------- icons ----------
@icon
def phone():
    im, d = new()
    d.rounded_rectangle((6, 1, 17, 22), 2, fill=C["t"])
    d.rectangle((8, 4, 15, 16), fill=C["tl"])
    d.rectangle((10, 18, 13, 19), fill=C["td"])
    px(d, [(9, 5), (9, 6), (10, 5)], "w")
    d.rectangle((9, 8, 14, 9), fill=C["p"]); d.rectangle((9, 11, 12, 12), fill=C["b"])
    return im

@icon
def shield():
    im, d = new()
    d.polygon([(12, 1), (21, 4), (21, 11), (12, 22), (3, 11), (3, 4)], fill=C["t"])
    d.polygon([(12, 4), (18, 6), (18, 11), (12, 18)], fill=C["td"])
    d.line([(8, 11), (11, 14), (16, 7)], fill=C["w"], width=2)
    px(d, [(5, 5), (6, 5), (5, 6)], "w")
    return im

@icon
def lens():
    im, d = new()
    d.ellipse((2, 2, 15, 15), fill=C["b"])
    d.ellipse((5, 5, 12, 12), fill=C["bl"])
    px(d, [(6, 6), (7, 6), (6, 7)], "w")
    d.line([(14, 14), (21, 21)], fill=C["v"], width=4)
    return im

@icon
def building():
    im, d = new()
    d.rectangle((4, 4, 19, 22), fill=C["b"])
    d.rectangle((9, 1, 14, 4), fill=C["bd"])
    for y in (7, 11, 15):
        for x in (6, 10, 14):
            d.rectangle((x, y, x + 2, y + 2), fill=C["yl"])
    d.rectangle((10, 18, 13, 22), fill=C["v"])
    return im

@icon
def team():
    im, d = new()
    for cx, col in ((4, "v"), (19, "p")):
        d.ellipse((cx - 3, 6, cx + 2, 11), fill=C["yl"])
        d.rounded_rectangle((cx - 4, 13, cx + 3, 21), 3, fill=C[col])
    d.ellipse((9, 1, 14, 7), fill=C["yl"])
    d.rectangle((9, 1, 14, 2), fill=C["ink"])
    d.rounded_rectangle((7, 9, 16, 22), 3, fill=C["t"])
    px(d, [(10, 4), (13, 4)], "ink")
    return im

@icon
def person():
    im, d = new()
    d.ellipse((7, 1, 16, 10), fill=C["yl"])
    d.rectangle((7, 1, 16, 3), fill=C["ink"])
    px(d, [(10, 6), (13, 6)], "ink"); px(d, [(10, 8), (11, 8), (12, 8), (13, 8)], "p")
    d.rounded_rectangle((4, 12, 19, 22), 4, fill=C["p"])
    d.rectangle((11, 12, 12, 22), fill=C["pl"])
    return im

@icon
def money_up():
    im, d = new()
    for i, (h, c) in enumerate(((6, "y"), (10, "y"), (15, "y"))):
        x = 3 + i * 6
        d.rectangle((x, 22 - h, x + 4, 22), fill=C[c])
        d.rectangle((x, 22 - h, x + 1, 22), fill=C["yl"])
    d.line([(2, 12), (8, 7), (12, 9), (20, 2)], fill=C["td"], width=2)
    d.polygon([(21, 1), (21, 6), (16, 1)], fill=C["td"])
    return im

@icon
def heart():
    im, d = new()
    d.ellipse((2, 4, 12, 14), fill=C["p"]); d.ellipse((11, 4, 21, 14), fill=C["p"])
    d.polygon([(3, 11), (20, 11), (12, 21)], fill=C["p"])
    px(d, [(5, 7), (6, 6), (5, 8)], "w")
    return im

@icon
def gear():
    im, d = new()
    for x, y in ((10, 0), (10, 19), (0, 10), (19, 10), (3, 3), (17, 3), (3, 17), (17, 17)):
        d.rectangle((x, y, x + 3, y + 3), fill=C["v"])
    d.ellipse((3, 3, 20, 20), fill=C["v"])
    d.ellipse((8, 8, 15, 15), fill=C["vl"])
    px(d, [(6, 6), (7, 5)], "w")
    return im

@icon
def hourglass():
    im, d = new()
    d.rectangle((4, 1, 19, 3), fill=C["v"]); d.rectangle((4, 20, 19, 22), fill=C["v"])
    d.polygon([(6, 4), (17, 4), (12, 11), (11, 11)], fill=C["bl"])
    d.polygon([(11, 12), (12, 12), (17, 19), (6, 19)], fill=C["bl"])
    d.polygon([(9, 7), (14, 7), (12, 10), (11, 10)], fill=C["y"])
    d.polygon([(11, 15), (12, 15), (16, 19), (7, 19)], fill=C["y"])
    return im

@icon
def calendar():
    im, d = new()
    d.rectangle((2, 4, 21, 22), fill=C["w"])
    d.rectangle((2, 4, 21, 8), fill=C["p"])
    d.rectangle((6, 1, 7, 6), fill=C["pd"]); d.rectangle((16, 1, 17, 6), fill=C["pd"])
    for y in (11, 15, 19):
        for x in (5, 9, 13, 17):
            d.rectangle((x, y, x + 1, y + 1), fill=C["g"])
    d.rectangle((13, 15, 18, 20), fill=C["r"])
    return im

@icon
def handshake():
    im, d = new()
    d.rectangle((0, 8, 4, 16), fill=C["b"]); d.rectangle((19, 8, 23, 16), fill=C["v"])
    d.polygon([(4, 9), (12, 7), (16, 10), (12, 16), (4, 16)], fill=C["yl"])
    d.polygon([(19, 9), (12, 9), (8, 13), (12, 17), (19, 16)], fill=C["y"])
    px(d, [(10, 12), (12, 13), (14, 14)], "yd")
    return im

@icon
def trophy():
    im, d = new()
    d.rectangle((6, 2, 17, 4), fill=C["y"])
    d.polygon([(6, 4), (17, 4), (15, 12), (8, 12)], fill=C["y"])
    d.ellipse((1, 4, 7, 10), outline=C["y"], width=2); d.ellipse((16, 4, 22, 10), outline=C["y"], width=2)
    d.rectangle((10, 12, 13, 17), fill=C["yd"])
    d.rectangle((6, 18, 17, 21), fill=C["v"])
    px(d, [(8, 5), (8, 6), (9, 5)], "w")
    return im

@icon
def exit_door():
    im, d = new()
    d.rectangle((3, 1, 14, 22), fill=C["v"])
    d.polygon([(3, 1), (11, 4), (11, 22), (3, 22)], fill=C["vd"])
    px(d, [(9, 12), (9, 13)], "y")
    d.rectangle((15, 10, 20, 12), fill=C["p"])
    d.polygon([(19, 7), (23, 11), (19, 15)], fill=C["p"])
    return im

@icon
def battery_low():
    im, d = new()
    d.rectangle((1, 6, 20, 17), fill=C["w"])
    d.rectangle((21, 9, 23, 14), fill=C["ink"])
    d.rectangle((3, 8, 7, 15), fill=C["r"])
    d.rectangle((9, 8, 18, 15), fill=C["g"])
    return im

@icon
def bolt():
    im, d = new()
    d.polygon([(14, 0), (4, 13), (11, 13), (8, 23), (19, 9), (12, 9), (16, 0)], fill=C["y"])
    px(d, [(12, 3), (11, 4)], "w")
    return im

@icon
def puzzle():
    im, d = new()
    d.rectangle((2, 6, 13, 20), fill=C["t"])
    d.ellipse((5, 2, 10, 7), fill=C["t"])
    d.ellipse((11, 10, 15, 15), fill=C["t"])
    d.rectangle((15, 6, 22, 20), fill=C["p"])
    d.ellipse((13, 10, 17, 15), fill=(0, 0, 0, 0))
    d.ellipse((12, 10, 16, 15), fill=C["t"])
    return im

@icon
def ladder():
    im, d = new()
    for i, c in enumerate(("t", "b", "v", "p")):
        x = 1 + i * 5; y = 18 - i * 5
        d.rectangle((x, y, 22, y + 4), fill=C[c])
    d.polygon([(20, 0), (23, 3), (17, 3)], fill=C["ink"])
    return im

@icon
def target():
    im, d = new()
    d.ellipse((1, 2, 21, 22), fill=C["p"])
    d.ellipse((5, 6, 17, 18), fill=C["w"])
    d.ellipse((8, 9, 14, 15), fill=C["p"])
    d.line([(11, 12), (22, 1)], fill=C["td"], width=2)
    px(d, [(21, 3), (19, 1), (22, 4)], "td")
    return im

@icon
def bulb():
    im, d = new()
    d.ellipse((4, 1, 19, 16), fill=C["y"])
    d.rectangle((8, 14, 15, 18), fill=C["y"])
    d.rectangle((8, 18, 15, 22), fill=C["b"])
    d.line([(8, 20), (15, 20)], fill=C["bd"])
    px(d, [(7, 4), (7, 5), (8, 4)], "w")
    d.line([(10, 9), (11, 12), (12, 9), (13, 12)], fill=C["yd"])
    return im

@icon
def rocket():
    im, d = new()
    d.polygon([(22, 1), (14, 3), (5, 12), (11, 18), (20, 9)], fill=C["w"])
    d.polygon([(22, 1), (18, 2), (21, 5)], fill=C["p"])
    d.ellipse((12, 7, 16, 11), fill=C["b"])
    d.polygon([(5, 12), (2, 12), (6, 8), (9, 9)], fill=C["p"])
    d.polygon([(11, 18), (11, 21), (15, 17), (14, 14)], fill=C["p"])
    d.polygon([(5, 15), (8, 18), (1, 22)], fill=C["y"])
    return im

@icon
def checklist():
    im, d = new()
    d.rectangle((3, 1, 20, 22), fill=C["w"])
    d.rectangle((8, 0, 15, 3), fill=C["v"])
    for i, ok in enumerate((1, 1, 0)):
        y = 6 + i * 5
        d.rectangle((6, y, 8, y + 2), fill=C["t"] if ok else C["g"])
        d.rectangle((10, y + 1, 17, y + 1), fill=C["g"])
    return im

@icon
def chat():
    im, d = new()
    d.rounded_rectangle((1, 2, 22, 16), 4, fill=C["bl"])
    d.polygon([(5, 16), (10, 16), (4, 21)], fill=C["bl"])
    for x in (6, 11, 16):
        d.rectangle((x, 8, x + 1, 9), fill=C["bd"])
    return im

@icon
def scale():
    im, d = new()
    d.rectangle((11, 3, 12, 20), fill=C["v"])
    d.rectangle((6, 20, 17, 22), fill=C["vd"])
    d.line([(3, 6), (20, 4)], fill=C["v"], width=2)
    d.polygon([(0, 13), (7, 13), (5, 15), (2, 15)], fill=C["t"])
    d.line([(3, 6), (1, 13)], fill=C["vd"]); d.line([(3, 6), (6, 13)], fill=C["vd"])
    d.polygon([(16, 10), (23, 10), (21, 12), (18, 12)], fill=C["p"])
    d.line([(20, 4), (17, 10)], fill=C["vd"]); d.line([(20, 4), (22, 10)], fill=C["vd"])
    d.ellipse((10, 1, 13, 4), fill=C["y"])
    return im

@icon
def api():
    im, d = new()
    d.rectangle((1, 3, 22, 20), fill=C["ink"])
    d.rectangle((1, 3, 22, 6), fill=C["t"])
    px(d, [(3, 4), (5, 4), (7, 4)], "w")
    d.line([(7, 10), (4, 13), (7, 16)], fill=C["t"])
    d.line([(16, 10), (19, 13), (16, 16)], fill=C["p"])
    d.line([(13, 9), (10, 17)], fill=C["y"])
    return im

@icon
def warning():
    im, d = new()
    d.polygon([(12, 1), (23, 21), (0, 21)], fill=C["y"])
    d.rectangle((11, 7, 12, 14), fill=C["ink"])
    d.rectangle((11, 17, 12, 18), fill=C["ink"])
    return im

@icon
def link():
    im, d = new()
    d.rounded_rectangle((1, 8, 13, 15), 3, outline=C["t"], width=3)
    d.rounded_rectangle((10, 8, 22, 15), 3, outline=C["v"], width=3)
    return im

@icon
def star():
    im, d = new()
    d.polygon([(12, 0), (15, 8), (23, 8), (17, 13), (19, 22), (12, 17), (5, 22), (7, 13), (1, 8), (9, 8)], fill=C["y"])
    px(d, [(10, 7), (11, 5)], "w")
    return im

@icon
def lock():
    im, d = new()
    d.rounded_rectangle((6, 1, 17, 14), 5, outline=C["b"], width=3)
    d.rectangle((3, 10, 20, 22), fill=C["y"])
    d.rectangle((11, 14, 12, 18), fill=C["ink"])
    return im

@icon
def folder():
    im, d = new()
    d.polygon([(1, 4), (9, 4), (11, 7), (22, 7), (22, 20), (1, 20)], fill=C["y"])
    d.rectangle((1, 9, 22, 20), fill=C["yl"])
    return im

@icon
def cursor():
    im, d = new()
    d.polygon([(4, 1), (4, 19), (9, 15), (13, 22), (16, 21), (12, 14), (18, 14)], fill=C["w"])
    return im

@icon
def mail_x():
    im, d = new()
    d.rectangle((1, 5, 22, 19), fill=C["w"])
    d.line([(1, 5), (12, 13), (22, 5)], fill=C["p"], width=2)
    return im

if __name__ == "__main__":
    tiles = []
    for name, f in ICONS.items():
        tiles.append((name, finish(f(), name)))
    # preview sheet
    cols = 8; T = tiles[0][1].size[0] // 2
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * (T + 30) + 30, rows * (T + 60) + 30), C["bg"] if "bg" in C else "#F7FAF9")
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 18)
    dd = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(tiles):
        x = 30 + (i % cols) * (T + 30); y = 30 + (i // cols) * (T + 60)
        sm = im.resize((T, T), Image.NEAREST)
        sheet.paste(sm, (x, y), sm)
        dd.text((x, y + T + 6), n, fill="#7C898B", font=f)
    sheet.save(os.path.join(OUT, "_sheet.png"))
    print(len(tiles), "icons")
