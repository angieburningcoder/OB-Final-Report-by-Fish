"""小魚 OB 期末：RQ3 + Business idea + 結論 slides.
Art (bg, windows, nodes, connectors, pixel icons, storyboard scenes) -> one PNG per page.
Text -> JSON spec for native Canva text boxes (+ local preview render)."""
import os, sys, json, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import make_icons as MI

W, H = 1920, 1080
OUT = sys.argv[1]
ICONS = sys.argv[2]
SCENES = sys.argv[3]
os.makedirs(OUT, exist_ok=True)

C = dict(MI.C)
C.update(bg="#F7FAF9", grid="#E6EFED", mute="#7C898B", line="#DCE7E4", bar="#F0F6F4",
         edge="#CFE0DC", shadow="#E2EEEB", red="#D2708A")
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc"
PX = "/home/claude/fonts/Silkscreen-Regular.ttf"
PXB = "/home/claude/fonts/Silkscreen-Bold.ttf"
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(NOTO % ("Bold" if bold else "Regular"), size, index=3)
    return _fc[k]
def pxf(size, bold=False):
    return ImageFont.truetype(PXB if bold else PX, size)

LH = 1.3

def wrap(text, size, bold, width):
    f = font(size, bold); lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if f.getlength(cur + ch) <= width or not cur:
                cur += ch
            else:
                lines.append(cur); cur = ch
        lines.append(cur)
    return lines

class Page:
    def __init__(self, key, kicker, title, foot=None, kcol="td"):
        self.key = key
        self.im = Image.new("RGBA", (W, H), C["bg"])
        self.d = ImageDraw.Draw(self.im)
        self.texts = []
        d = self.d
        for x in range(0, W, 48): d.line([(x, 0), (x, H)], fill=C["grid"])
        for y in range(0, H, 48): d.line([(0, y), (W, y)], fill=C["grid"])
        for i, c in enumerate(("t", "v", "p", "y")):
            d.rectangle((i * W // 4, 0, (i + 1) * W // 4, 10), fill=C[c])
        # pixel kicker baked (Silkscreen) for Y2K flavour
        d.text((96, 44), kicker, font=pxf(22), fill=C[kcol])
        d.text((W - 96, H - 46), "GROUP 1 · OB FINAL", font=pxf(16), fill=C["mute"], anchor="ra")
        self.t(96, 82, 1728, title, 50, "ink", True)
        if foot:
            self.t(96, H - 50, 1300, foot, 16, "mute")

    # --- text (native in Canva) ---
    def t(self, x, y, w, text, size, col="ink", bold=False, align="start"):
        self.texts.append(dict(left=x, top=y, width=w, text=text, size=size,
                               color=C.get(col, col), bold=bold, align=align))
    def tc(self, box, text, size, col="ink", bold=False, align="center", pad=16):
        x0, y0, x1, y1 = box
        w = x1 - x0 - 2 * pad
        n = len(wrap(text, size, bold, w))
        h = n * size * LH
        self.t(x0 + pad, int(y0 + (y1 - y0 - h) / 2), w, text, size, col, bold, align)

    # --- art ---
    def win(self, box, label, r=18):
        x0, y0, x1, y1 = box; d = self.d
        d.rounded_rectangle((x0, y0 + 10, x1, y1 + 10), r, fill=C["shadow"])
        d.rounded_rectangle(box, r, fill=C["w"], outline=C["edge"], width=3)
        d.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 50), r - 2, fill=C["bar"])
        d.rectangle((x0 + 2, y0 + 30, x1 - 2, y0 + 50), fill=C["bar"])
        d.line([(x0, y0 + 51), (x1, y0 + 51)], fill=C["edge"], width=3)
        for i, c in enumerate(("t", "v", "p", "y")):
            d.rectangle((x0 + 20 + i * 20, y0 + 19, x0 + 32 + i * 20, y0 + 31), fill=C[c])
        d.text((x0 + 116, y0 + 14), label, font=pxf(18), fill=C["mute"])
        d.text((x1 - 22, y0 + 12), "—  □  ×", font=font(18), fill=C["mute"], anchor="ra")

    def node(self, box, fill="w", border="edge", r=16, shadow=True, bw=3, bar=None):
        x0, y0, x1, y1 = box; d = self.d
        if shadow: d.rounded_rectangle((x0, y0 + 8, x1, y1 + 8), r, fill=C["shadow"])
        d.rounded_rectangle(box, r, fill=C[fill], outline=C[border], width=bw)
        if bar:
            d.rounded_rectangle((x0 + bw, y0 + bw, x1 - bw, y0 + 16), r // 2, fill=C[bar])
            d.rectangle((x0 + bw, y0 + 12, x1 - bw, y0 + 16), fill=C[bar])

    def icon(self, name, x, y, k=3):
        im = Image.open(os.path.join(ICONS, name + ".png"))
        s = 26 * k
        im = im.resize((s, s), Image.NEAREST)
        self.im.alpha_composite(im, (int(x), int(y)))
        return s

    def scene(self, name, x, y, w):
        im = Image.open(os.path.join(SCENES, name + ".png")).convert("RGBA")
        h = int(im.size[1] * w / im.size[0])
        im = im.resize((w, h), Image.NEAREST)
        self.d.rectangle((x - 3, y - 3, x + w + 2, y + h + 2), fill=C["ink"])
        self.im.alpha_composite(im, (x, y))
        return h

    def arrow(self, p0, p1, col="ink", w=5, dash=False, head=18):
        d = self.d; (x0, y0), (x1, y1) = p0, p1
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        ex, ey = x1 - ux * head, y1 - uy * head
        if dash:
            n = int(L // 22)
            for i in range(n):
                a = i * 22; b = min(a + 12, L - head)
                if a < L - head:
                    d.line([(x0 + ux * a, y0 + uy * a), (x0 + ux * b, y0 + uy * b)], fill=C[col], width=w)
        else:
            d.line([(x0, y0), (ex, ey)], fill=C[col], width=w)
        if head:
            px_, py_ = -uy, ux
            d.polygon([(x1, y1), (ex + px_ * head * .6, ey + py_ * head * .6), (ex - px_ * head * .6, ey - py_ * head * .6)], fill=C[col])

    def curve(self, p0, p1, col, w=5, dash=True):
        (x0, y0), (x1, y1) = p0, p1; d = self.d
        pts = []
        for i in range(41):
            t = i / 40
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * (3 * t * t - 2 * t * t * t)
            pts.append((cx, cy))
        for i in range(0, 40, 2 if dash else 1):
            d.line([pts[i], pts[i + 1]], fill=C[col], width=w)

    def badge(self, x, y, text, fill="td", col="w", size=18):
        f = pxf(size) if text.isascii() else font(size, True)
        tw = f.getlength(text)
        self.d.rounded_rectangle((x, y, x + tw + 20, y + size + 14), 6, fill=C[fill])
        self.d.text((x + 10, y + 6 if text.isascii() else y + 2), text, font=f, fill=C[col])
        return tw + 20

    def pxtext(self, x, y, text, size, col="ink", anchor="la", bold=False):
        self.d.text((x, y), text, font=pxf(size, bold), fill=C[col], anchor=anchor)

    def save(self):
        art = os.path.join(OUT, f"{self.key}_art.png")
        self.im.convert("RGB").save(art)
        pv = self.im.copy(); d = ImageDraw.Draw(pv)
        for t in self.texts:
            f = font(t["size"], t["bold"])
            for i, ln in enumerate(wrap(t["text"], t["size"], t["bold"], t["width"])):
                y = t["top"] + i * t["size"] * LH
                if t["align"] == "center":
                    d.text((t["left"] + t["width"] / 2, y), ln, font=f, fill=t["color"], anchor="ma")
                elif t["align"] == "end":
                    d.text((t["left"] + t["width"], y), ln, font=f, fill=t["color"], anchor="ra")
                else:
                    d.text((t["left"], y), ln, font=f, fill=t["color"])
        pv.convert("RGB").save(os.path.join(OUT, f"{self.key}_preview.png"))
        return dict(key=self.key, art=f"{self.key}_art.png", texts=self.texts)

PAGES = []
def page(f):
    PAGES.append(f); return f

# ---------------------------------------------------------------- storyboard helper
def storyboard(p, label, frames, tone):
    p.win((80, 190, 1840, 730), label)
    fx = [128, 560, 992, 1424]; fw = 384
    for i, (date, ttl, desc, scn, col) in enumerate(frames):
        x = fx[i]
        p.badge(x, 266, f"0{i+1}", fill=col)
        p.t(x + 64, 262, 300, date, 22, C[col.replace("d", "") + "d"] if False else col, True)
        p.scene(scn, x, 316, fw)
        p.t(x, 576, fw, ttl, 32, "ink", True)
        p.t(x, 626, fw, desc, 22, "mute")
        if i < 3:
            ax = x + fw + 12
            p.d.polygon([(ax, 420), (ax + 20, 436), (ax, 452)], fill=C["ink"])
    return p

# ---------------------------------------------------------------- ④ RQ3
@page
def rq3_story():
    p = Page("01_rq3_story", "OB FINAL · RQ3 · INDIVIDUAL", "RQ3｜產品做完了，成功卻握在別人手上",
             "資料來源：Wayne 訪談（2026/11/29）；時間點依受訪者口述", kcol="pd")
    storyboard(p, "WAYNE_STORY.EXE", [
        ("2025 下半", "Lens 做出來了", "T1 有獨立人力，開發速度全公司最快", "rq3_01_build", "td"),
        ("2026 上半", "卡在銷售", "成果要靠 B2B 業務賣，團隊消極 2–3 個月", "rq3_02_wait_sales", "vd"),
        ("2026 年中", "升遷沒過", "被評「戰功未達成」，但戰功要別人達成", "rq3_03_promotion", "pd"),
        ("2026/10", "離開", "成果掌控度低，成為離職原因之一", "rq3_04_leave", "pd"),
    ], "p")
    p.node((80, 790, 1840, 960), fill="pl", border="p", shadow=True, bw=3)
    p.icon("chat", 112, 836, 3)
    p.tc((210, 790, 1820, 960), "「我們做完一個產品，但不能被稱為成功，因為成功與否有點取決於別人的手上。」—— Wayne", 34, "pd", True, "start")
    return p

@page
def rq3_mindmap():
    p = Page("02_rq3_mindmap", "OB FINAL · RQ3 · MIND MAP", "動機下滑的核心：要負責的成果，自己控制不了",
             "資料來源：Wayne 訪談；「熱情剩三分之一」為受訪者原話轉述", kcol="pd")
    cx0, cy0, cx1, cy1 = 700, 470, 1220, 690
    br = [  # box, color, icon, title, leaves, anchor side
        ((110, 220, 610, 320), "v", "lock", "成果掌控度低", ["整合要排 T2 的排程", "銷售要靠 B2B 業務"]),
        ((1310, 220, 1810, 320), "y", "target", "績效定義錯位", ["成功＝產品賣出去", "賣的人不是 T1"]),
        ((110, 620, 610, 720), "t", "battery_low", "投入被消磨", ["團隊消極 2–3 個月", "熱情只剩三分之一"]),
        ((1310, 620, 1810, 720), "p", "exit_door", "職涯結果", ["升遷評估未過", "成為離職原因之一"]),
    ]
    for box, col, ic, ttl, leaves in br:
        x0, y0, x1, y1 = box
        left = x0 < 960
        a = (x1, (y0 + y1) // 2) if left else (x0, (y0 + y1) // 2)
        b = (cx0, (cy0 + cy1) // 2) if left else (cx1, (cy0 + cy1) // 2)
        p.curve(b, a, col, 6, dash=False)
        for i, lf in enumerate(leaves):
            ly = y1 + 30 + i * 80
            lx0 = x0 + 70
            p.d.line([(x0 + 36, y1), (x0 + 36, ly + 30), (lx0, ly + 30)], fill=C[col], width=4)
            p.node((lx0, ly, x1, ly + 60), fill=col + "l", border=col, r=30, shadow=False, bw=2)
            p.tc((lx0, ly, x1, ly + 60), lf, 24, "ink", False)
        p.node(box, fill=col, border=col)
        p.icon(ic, x0 + 14, y0 + 11, 3)
        p.tc((x0 + 100, y0, x1, y1), ttl, 34, "ink", True, "start")
    p.node((cx0, cy0, cx1, cy1), fill="w", border="pd", bw=5, r=24)
    p.icon("person", (cx0 + cx1) // 2 - 39, cy0 - 70, 3)
    p.tc((cx0, cy0 + 20, cx1, cy0 + 100), "Wayne 的動機下滑", 40, "pd", True)
    p.tc((cx0, cy0 + 100, cx1, cy1 - 10), "要為別人執行的成果負責", 26, "ink")
    return p

@page
def rq3_theory():
    p = Page("03_rq3_theory", "OB FINAL · RQ3 · ROOT CAUSE", "根因：努力換得到產品，產品卻換不到升遷",
             "理論：Vroom (1964) 期望理論；Colquitt (2001) 組織正義。互動正義尚無證據，待 Jeff 訪談驗證", kcol="pd")
    p.pxtext(96, 196, "EXPECTANCY THEORY", 20, "mute")
    nodes = [((120, 236, 500, 406), "t", "gear", "努力", "T1 全力開發"),
             ((770, 236, 1150, 406), "b", "rocket", "績效", "產品準時上線"),
             ((1420, 236, 1800, 406), "y", "trophy", "獎酬", "升遷與認可")]
    for box, col, ic, a, b in nodes:
        p.node(box, fill=col + "l", border=col, bw=4)
        p.icon(ic, box[0] + 24, box[1] + 46, 3)
        p.t(box[0] + 124, box[1] + 36, 240, a, 40, "ink", True)
        p.t(box[0] + 124, box[1] + 100, 240, b, 24, "mute")
    p.arrow((510, 321), (760, 321), "td", 7)
    # broken link
    p.d.line([(1160, 321), (1265, 321)], fill=C["red"], width=7)
    p.d.line([(1305, 321), (1395, 321)], fill=C["red"], width=7)
    p.d.polygon([(1410, 321), (1390, 309), (1390, 333)], fill=C["red"])
    p.d.line([(1272, 300), (1298, 342)], fill=C["red"], width=7)
    p.d.line([(1298, 300), (1272, 342)], fill=C["red"], width=7)
    p.node((470, 430, 800, 520), fill="tl", border="t", shadow=False, bw=2)
    p.tc((470, 430, 800, 520), "期望 ✓\nT1 獨立、交付快", 22, "td", True)
    p.node((1120, 430, 1450, 520), fill="pl", border="red", shadow=False, bw=3)
    p.tc((1120, 430, 1450, 520), "工具性 ×\n戰功要靠別人賣", 22, "red", True)
    p.win((80, 570, 1840, 990), "ORG_JUSTICE.MAP")
    cards = [("scale", "分配正義", "×", "貢獻沒換到升遷", "red", "pl"),
             ("checklist", "程序正義", "×", "評估標準含不可控因素", "red", "pl"),
             ("chat", "互動正義", "?", "主管怎麼溝通評估結果", "yd", "yl")]
    for i, (ic, ttl, st, desc, sc, fl) in enumerate(cards):
        x0 = 130 + i * 575; box = (x0, 650, x0 + 520, 950)
        p.node(box, fill=fl, border=sc, bw=3, shadow=False)
        p.icon(ic, x0 + 30, 680, 3)
        p.t(x0 + 130, 690, 300, ttl, 34, "ink", True)
        p.d.ellipse((x0 + 420, 676, x0 + 490, 746), fill=C[sc])
        p.d.text((x0 + 455, 711), st, font=font(40, True), fill=C["w"], anchor="mm")
        p.tc((x0, 790, x0 + 520, 930), desc, 28, "ink", False)
    return p

@page
def rq3_solution():
    p = Page("04_rq3_solution", "OB FINAL · RQ3 · SOLUTION", "解法：雙軌績效，升遷看團隊自己能控制的成果",
             "依 Wayne 訪談設計的 V2 決策樹；績效權重與指標待 Jeff（T2／決策者）訪談驗證", kcol="pd")
    p.node((140, 200, 960, 320), fill="ink", border="ink", shadow=False)
    p.badge(166, 214, "START", fill="y", col="ink", size=16)
    p.tc((150, 236, 950, 316), "團隊績效，取決於其他部門的執行嗎？", 30, "w", True)
    p.d.line([(550, 320), (550, 370), (330, 370), (330, 420)], fill=C["ink"], width=5)
    p.d.line([(550, 370), (780, 370), (780, 420)], fill=C["mute"], width=5)
    p.d.polygon([(330, 432), (318, 414), (342, 414)], fill=C["ink"]); p.d.polygon([(780, 432), (768, 414), (792, 414)], fill=C["mute"])
    p.t(350, 380, 80, "是", 26, "pd", True); p.t(800, 380, 80, "否", 26, "mute", True)
    # E
    p.node((110, 440, 560, 990), fill="pl", border="pd", bw=5)
    p.badge(134, 462, "E", fill="pd", size=22)
    p.t(190, 456, 340, "雙軌績效", 34, "ink", True)
    p.badge(134, 520, "WAYNE 的情況", fill="p", size=14)
    p.t(140, 580, 390, "可控指標為主\n交付時間、採用率、驗證週期", 24, "ink")
    p.t(140, 720, 390, "共享指標為輔\n營收", 24, "ink")
    p.t(140, 830, 390, "升遷看可控成果", 26, "pd", True)
    # F
    p.node((620, 440, 960, 990), fill="w", border="edge")
    p.badge(644, 462, "F", fill="mute", size=22)
    p.t(700, 456, 240, "維持現行", 34, "mute", True)
    p.t(650, 580, 280, "沿用既有 KPI\n定期追蹤投入度與留任", 24, "mute")
    # scorecard
    p.win((1040, 200, 1840, 990), "SCORECARD.EXE")
    p.t(1090, 280, 700, "升遷依據", 26, "mute", True)
    rows = [("hourglass", "交付時間", "t", 600), ("checklist", "驗證週期", "t", 560), ("heart", "採用率", "t", 520),
            ("money_up", "營收（共享）", "y", 260)]
    for i, (ic, lb, col, ln) in enumerate(rows):
        y = 340 + i * 120
        p.icon(ic, 1090, y, 3)
        p.t(1190, y + 4, 300, lb, 26, "ink", True)
        p.d.rectangle((1190, y + 50, 1190 + ln, y + 74), fill=C[col])
        for k in range(1190, 1190 + ln, 24):
            p.d.line([(k, y + 50), (k, y + 74)], fill=C["w"], width=2)
    p.d.line([(1080, 806), (1800, 806)], fill=C["edge"], width=3)
    p.pxtext(1090, 826, "MAIN · CONTROLLABLE", 18, "td")
    p.pxtext(1090, 862, "SUB  · SHARED", 18, "yd")
    p.icon("trophy", 1700, 830, 3)
    return p

# ---------------------------------------------------------------- ⑤ Idea + Goal
@page
def idea_gap():
    p = Page("05_idea_gap", "OB FINAL · BUSINESS IDEA · CONTEXT MAP", "三層問題斷在同一處：做、賣、評的人各自為政",
             "整合 RQ1–RQ3 的 Wayne 訪談發現；B2B 與決策者視角待 Yuri、Jeff 訪談補足", kcol="yd")
    A = (480, 320); B = (1440, 320); Cc = (960, 770)
    edges = [(A, B, "v", "RQ2｜銷售優先序不同"), (B, Cc, "t", "RQ1｜營收北極星"), (A, Cc, "p", "RQ3｜戰功要別人達成")]
    for (p0, p1, col, lb) in edges:
        p.d.line([p0, p1], fill=C[col], width=8)
    for (p0, p1, col, lb) in edges:
        mx, my = (p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2
        if p0 == A and p1 == B: my -= 0
        if p0 != A or p1 != B: mx += -60 if p0 == A else 60
        p.node((mx - 175, my - 38, mx + 175, my + 38), fill=col + "l", border=col, r=38, shadow=False, bw=3)
        p.tc((mx - 175, my - 38, mx + 175, my + 38), lb, 24, col + "d", True)
    for (cx, cy), col, ic, a, b in ((A, "t", "gear", "做產品", "T1 創新團隊"), (B, "v", "handshake", "賣產品", "B2B 業務"),
                                   (Cc, "p", "scale", "評成果", "主管與 KPI")):
        box = (cx - 230, cy - 80, cx + 230, cy + 80)
        p.node(box, fill="w", border=col, bw=5)
        p.icon(ic, cx - 210, cy - 39, 3)
        p.t(cx - 110, cy - 58, 320, a, 40, "ink", True)
        p.t(cx - 110, cy + 4, 320, b, 26, "mute")
    # centre break
    p.d.ellipse((900, 430, 1020, 550), fill=C["w"], outline=C["red"], width=5)
    p.icon("link", 921, 451, 3)
    p.d.line([(905, 435), (1015, 545)], fill=C["red"], width=6)
    p.tc((860, 560, 1060, 610), "斷點", 30, "red", True)
    p.node((380, 900, 1540, 990), fill="y", border="yd", shadow=False, bw=3)
    p.icon("bulb", 400, 906, 3)
    p.tc((490, 900, 1540, 990), "Business idea：把做、賣、評綁進同一個小隊", 32, "ink", True, "start")
    return p

@page
def idea_pod():
    p = Page("06_idea_pod", "OB FINAL · BUSINESS IDEA · TRUST LAB POD", "Business idea｜Trust Lab Pod：做的人和賣的人共用一張成績單",
             "Pod 編制為提案構想；BD 配置與 KPI 定義待 Yuri（B2B）、Jeff（決策者）訪談驗證", kcol="yd")
    p.win((80, 190, 1260, 1000), "TRUST_LAB_POD")
    # sponsor
    p.node((450, 270, 890, 380), fill="yl", border="y", bw=4)
    p.icon("ladder", 466, 286, 3)
    p.tc((550, 270, 890, 380), "VP 單一協調者\n對齊上層優先序", 24, "ink", True, "start")
    # team row
    p.node((120, 470, 480, 640), fill="tl", border="t", bw=4)
    p.icon("gear", 140, 500, 3)
    p.tc((230, 470, 480, 640), "T1 產品小組\nPM＋工程＋設計", 24, "ink", True, "start")
    p.node((860, 470, 1220, 640), fill="vl", border="v", bw=4)
    p.icon("handshake", 880, 500, 3)
    p.tc((970, 470, 1220, 640), "B2B BD\n1 名專屬銷售", 24, "ink", True, "start")
    p.node((530, 470, 810, 640), fill="w", border="pd", bw=5)
    p.icon("target", 631, 486, 3)
    p.tc((530, 570, 810, 640), "共同 KPI", 26, "pd", True)
    for a, b in (((480, 555), (530, 555)), ((860, 555), (810, 555))):
        p.d.line([a, b], fill=C["pd"], width=6)
    p.d.line([(670, 380), (670, 470)], fill=C["y"], width=6)
    # product
    p.node((330, 740, 1010, 920), fill="ink", border="ink")
    p.icon("api", 360, 791, 3)
    p.tc((460, 740, 1010, 920), "首發產品：Lens API\n以圖搜詐，C 端帶量、B 端變現", 26, "w", True, "start")
    p.d.line([(670, 640), (670, 740)], fill=C["ink"], width=6)
    # outside
    p.arrow((1270, 830), (1400, 830), "ink", 7, head=24)
    p.node((1410, 740, 1840, 920), fill="bl", border="b", bw=4)
    p.icon("building", 1430, 791, 3)
    p.tc((1520, 740, 1840, 920), "企業／政府客戶", 28, "ink", True, "start")
    rules = [("t", "同一張 KPI 成績單"), ("v", "PM 與 BD 每週同桌"), ("p", "升遷看可控成果")]
    p.pxtext(1320, 230, "POD RULES", 22, "mute")
    for i, (col, txt) in enumerate(rules):
        y = 280 + i * 130
        p.node((1320, y, 1840, y + 100), fill=col + "l", border=col, bw=3, shadow=False)
        p.badge(1340, y + 30, f"0{i+1}", fill=col + "d")
        p.tc((1410, y, 1840, y + 100), txt, 28, "ink", True, "start")
    return p

@page
def idea_story():
    p = Page("07_idea_story", "OB FINAL · BUSINESS IDEA · STORYBOARD", "90 天試點：一個 Pod 帶 Lens API 從 demo 走到簽約",
             "試點企業名單與規模待 Yuri（B2B）訪談確認", kcol="yd")
    storyboard(p, "POD_90_DAYS.EXE", [
        ("DAY 0", "組隊", "T1＋BD＋VP 組成 Pod，先定共同 KPI", "pod_01_team", "td"),
        ("DAY 30", "一起拜訪", "PM 和 BD 同場 demo Lens API", "pod_02_demo", "vd"),
        ("DAY 60", "企業試用", "試點企業串接 API，回收需求", "pod_03_pilot", "bd"),
        ("DAY 90", "評估擴大", "依共同 KPI 決定擴大或調整", "pod_04_review", "yd"),
    ], "y")
    # timeline bar
    p.d.rounded_rectangle((128, 774, 1808, 798), 12, fill=C["yl"], outline=C["y"], width=3)
    for i, x in enumerate((128, 688, 1248, 1808)):
        p.d.ellipse((x - 16, 770, x + 16, 802), fill=C["y"], outline=C["ink"], width=3)
    p.pxtext(128, 814, "DAY 0", 18, "yd"); p.pxtext(1808, 814, "DAY 90", 18, "yd", anchor="ra")
    p.node((80, 870, 1840, 990), fill="yl", border="y", bw=3)
    p.icon("target", 104, 891, 3)
    p.tc((200, 870, 1820, 990), "成功標準由 Pod 共同承擔：試點簽約數＋整合上線時間", 34, "yd", True, "start")
    return p

@page
def idea_benefit():
    p = Page("08_idea_benefit", "OB FINAL · BUSINESS IDEA · EXPECTED IMPACT", "預期效益：三層各解開一個結",
             "預期效益為推論，試點後以 SMART 指標驗證", kcol="yd")
    p.pxtext(560, 200, "BEFORE", 22, "mute"); p.pxtext(1230, 200, "AFTER · POD", 22, "yd")
    rows = [("t", "building", "組織 RQ1", "創新題排在營收後面", "Pod 有自己的資源與 KPI"),
            ("v", "team", "群體 RQ2", "衝突一路往上找 VP", "PM 與 BD 每週同桌對齊"),
            ("p", "person", "個人 RQ3", "戰功在別人手上", "成果可控，升遷看得到")]
    for i, (col, ic, lv, bf, af) in enumerate(rows):
        y = 250 + i * 250
        p.node((96, y, 480, y + 200), fill=col, border=col)
        p.icon(ic, 120, y + 61, 3)
        p.tc((210, y, 480, y + 200), lv, 34, "ink", True, "start")
        p.node((540, y, 1110, y + 200), fill="w", border="edge", bw=3)
        p.icon("warning", 562, y + 70, 2)
        p.tc((630, y, 1110, y + 200), bf, 30, "mute", False, "start")
        p.arrow((1120, y + 100), (1200, y + 100), col + "d", 8, head=26)
        p.node((1210, y, 1824, y + 200), fill=col + "l", border=col, bw=5)
        p.icon("star", 1232, y + 61, 3)
        p.tc((1320, y, 1824, y + 200), af, 32, "ink", True, "start")
    return p

@page
def idea_smart():
    p = Page("09_idea_smart", "OB FINAL · INTENDED GOAL · SMART", "SMART 目標：2027/06 前，Pod 帶 Lens API 完成 3 家企業試點",
             "現況基準：Wayne 指出 T1 於 8–9 月提出的整合需求已排到隔年；其餘數字為暫定，待 Yuri、Jeff 訪談確認", kcol="yd")
    tiles = [("S", "具體", "成立 1 個 Trust Lab Pod，以 Lens API 為首發", "t", "target"),
             ("M", "可衡量", "3 家企業試點\n整合上線 ≤ 1 季", "v", "checklist"),
             ("A", "可達成", "沿用 T1 人力\n只新增 1 名 BD", "b", "team"),
             ("R", "相關", "回應三層問題\n資源・協作・動機", "p", "link"),
             ("T", "有時限", "2027/01 組隊\n2027/06 評估", "y", "calendar")]
    for i, (L, lb, txt, col, ic) in enumerate(tiles):
        x0 = 96 + i * 352; box = (x0, 210, x0 + 320, 880)
        p.node(box, fill="w", border=col, bw=5, bar=col)
        p.d.text((x0 + 160, 330), L, font=pxf(120, True), fill=C[col + "d"], anchor="mm")
        p.icon(ic, x0 + 121, 420, 3)
        p.tc((x0, 510, x0 + 320, 570), lb, 34, col + "d", True)
        p.tc((x0, 580, x0 + 320, 860), txt, 27, "ink", False)
    p.node((96, 910, 1824, 990), fill="yl", border="y", shadow=False, bw=3)
    p.icon("warning", 116, 924, 2)
    p.tc((180, 910, 1824, 990), "數字為暫定目標，Yuri（12/14）與 Jeff 訪談後再校準基準與門檻", 26, "yd", True, "start")
    return p

# ---------------------------------------------------------------- ⑥ 結論
@page
def concl_table():
    p = Page("10_concl_table", "OB FINAL · CONCLUSION · SUMMARY", "結論：三層問題、三個解法，收斂成一個 Pod",
             "目前僅有創新團隊（Wayne）單方說法；Yuri、Jeff 訪談後更新", kcol="td")
    cols = [("層級", 96, 316), ("發現", 326, 736), ("根因", 746, 1126), ("解法", 1136, 1516), ("預期成果", 1526, 1824)]
    p.node((96, 200, 1824, 266), fill="ink", border="ink", shadow=False, r=12)
    for lb, x0, x1 in cols:
        p.tc((x0, 200, x1, 266), lb, 26, "w", True)
    rows = [("t", "building", "組織 RQ1", "營收優先，創新一再排後", "目標衝突、單一北極星", "雙元組織：獨立資源與 KPI", "創新有固定產能"),
            ("v", "team", "群體 RQ2", "整合靠 T2、銷售靠業務", "任務相依、群際目標差異", "T1×B2B 對接、共同 KPI", "協調不必層層上報"),
            ("p", "person", "個人 RQ3", "成果不在手上，動機下滑", "期望斷鏈、組織正義受損", "雙軌績效：看可控成果", "投入與留任回升")]
    for i, r in enumerate(rows):
        col = r[0]; y0 = 286 + i * 190; y1 = y0 + 170
        p.node((96, y0, 316, y1), fill=col, border=col, shadow=False, r=12)
        p.icon(r[1], 167, y0 + 18, 3)
        p.tc((96, y0 + 96, 316, y1), r[2], 26, "ink", True)
        for j, (lb, x0, x1) in enumerate(cols[1:]):
            last = j == 3
            p.node((x0, y0, x1, y1), fill=(col + "l") if last else "w", border=col if last else "edge", shadow=False, r=12, bw=3)
            p.tc((x0, y0, x1, y1), r[3 + j], 27, "ink", last)
        for x in (736, 1126, 1516):
            p.d.polygon([(x + 1, y0 + 75), (x + 9, y0 + 85), (x + 1, y0 + 95)], fill=C[col + "d"])
    p.node((96, 870, 1824, 980), fill="y", border="yd", shadow=False, bw=3, r=14)
    p.icon("bulb", 116, 886, 3)
    p.tc((210, 870, 1824, 980), "Trust Lab Pod 把三個解法放進同一個小隊：同一張成績單、同一張桌子、同一套升遷標準", 28, "ink", True, "start")
    return p

@page
def concl_answer():
    p = Page("11_concl_answer", "OB FINAL · CONCLUSION · ANSWER", "答案：讓要為成果負責的人，也能掌控成果",
             "研究限制：目前證據來自 Wayne 一位受訪者，將以 Yuri（B2B）與 Jeff（T2／決策者）訪談交叉驗證", kcol="td")
    p.node((96, 220, 760, 760), fill="w", border="edge", bw=4)
    p.badge(126, 250, "MAIN QUESTION", fill="mute", size=16)
    p.icon("chat", 126, 310, 4)
    p.tc((126, 430, 730, 740), "Gogolook 從 B2C 走向 B2B，跨部門協作卡在哪？要怎麼解？", 36, "ink", True, "start", pad=0)
    p.arrow((780, 490), (900, 490), "ink", 10, head=34)
    p.node((920, 220, 1824, 470), fill="pl", border="pd", bw=5)
    p.badge(950, 250, "卡在哪", fill="pd", size=16)
    p.icon("lock", 950, 310, 4)
    p.tc((1080, 280, 1800, 460), "責任與控制權不對齊：做的、賣的、評的不是同一群人", 32, "ink", True, "start", pad=0)
    p.node((920, 510, 1824, 760), fill="tl", border="td", bw=5)
    p.badge(950, 540, "怎麼解", fill="td", size=16)
    p.icon("rocket", 950, 600, 4)
    p.tc((1080, 570, 1800, 750), "Trust Lab Pod＋雙軌績效，讓做、賣、評對齊", 32, "ink", True, "start", pad=0)
    chips = [("t", "building", "組織｜雙元資源"), ("v", "team", "群體｜共同 KPI"), ("p", "person", "個人｜可控績效")]
    for i, (col, ic, txt) in enumerate(chips):
        x0 = 96 + i * 586; box = (x0, 820, x0 + 556, 960)
        p.node(box, fill=col + "l", border=col, bw=3)
        p.icon(ic, x0 + 24, 851, 3)
        p.tc((x0 + 110, 820, x0 + 556, 960), txt, 32, "ink", True, "start")
    return p

if __name__ == "__main__":
    spec = [f().save() for f in PAGES]
    json.dump(spec, open(os.path.join(OUT, "spec.json"), "w"), ensure_ascii=False, indent=1)
    print(len(spec), "pages")
