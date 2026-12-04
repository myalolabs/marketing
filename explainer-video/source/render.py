import cairocffi as cairo, math, json, random, re, subprocess, sys, os
sys.path.insert(0, "/tmp/work")
from script import SCENES, caption

W, H, FPS = 1920, 1080, 30
DUR = json.load(open("/tmp/work/audio/durations.json"))
DUR_REF = json.load(open("/tmp/work/audio_us/durations.json"))  # animation timings were authored against these
LEAD, TAIL = 0.5, 0.6
TAILS = {"close": 4.5}
BEAT = 0.5  # 120 BPM; scene lengths snap to whole beats so cuts land on the music

# ---------- timeline ----------
TL = []
t = 0.0
for name, text in SCENES:
    d = math.ceil((LEAD + DUR[name] + TAILS.get(name, TAIL)) / BEAT) * BEAT
    TL.append((name, t, d, text))
    t += d
TOTAL = t

# ---------- palette ----------
BG = (0.027, 0.043, 0.102)
CYAN = (0.24, 0.88, 1.0)
VIOLET = (0.55, 0.36, 0.96)
PINK = (0.93, 0.36, 0.72)
WHITE = (0.94, 0.96, 1.0)
MUTED = (0.55, 0.60, 0.75)
GREEN = (0.30, 0.85, 0.55)
AMBER = (1.0, 0.72, 0.25)
RED = (0.95, 0.35, 0.45)
GREY = (0.35, 0.38, 0.48)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def prog(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

# ---------- brain geometry ----------
def in_brain(x, y):
    # unit brain side-view: union of ellipses
    e = [(0.0, 0.0, 1.0, 0.72), (-0.45, 0.12, 0.6, 0.55), (0.45, 0.05, 0.62, 0.6), (0.55, 0.42, 0.32, 0.2)]
    return any(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 for cx, cy, rx, ry in e)

rng = random.Random(7)
BRAIN = []
while len(BRAIN) < 140:
    x, y = rng.uniform(-1.1, 1.1), rng.uniform(-0.8, 0.65)
    if in_brain(x, y) and all((x - a) ** 2 + (y - b) ** 2 > 0.012 for a, b, _ in BRAIN):
        BRAIN.append((x, y, rng.random()))
EDGES = set()
for i, (x, y, _) in enumerate(BRAIN):
    ds = sorted(((x - a) ** 2 + (y - b) ** 2, j) for j, (a, b, _) in enumerate(BRAIN) if j != i)
    for d, j in ds[:3]:
        EDGES.add((min(i, j), max(i, j)))
EDGES = sorted(EDGES)
SCATTER = [(rng.uniform(-9, 9), rng.uniform(-6, 6)) for _ in BRAIN]

def draw_brain(cr, cx, cy, s, t, form=1.0, glow=1.0, lit=1.0, alpha=1.0, col1=CYAN, col2=VIOLET):
    pts = []
    for k, (x, y, r) in enumerate(BRAIN):
        f = eout(clamp(form * 1.6 - r * 0.6))
        sx, sy = SCATTER[k]
        px, py = lerp(sx, x, f), lerp(sy, y, f)
        pts.append((cx + px * s, cy + py * s, f))
    # glow
    if glow > 0:
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, s * 1.5)
        g.add_color_stop_rgba(0, *col2, 0.28 * glow * alpha * form)
        g.add_color_stop_rgba(1, *col2, 0)
        cr.set_source(g); cr.paint()
    cr.set_line_width(max(1.2, s * 0.006))
    for i, j in EDGES:
        (x1, y1, f1), (x2, y2, f2) = pts[i], pts[j]
        a = min(f1, f2) * alpha * 0.45
        if a <= 0.01: continue
        k = (BRAIN[i][0] + 1.1) / 2.2
        cr.set_source_rgba(*mix(col1, col2, k), a)
        cr.move_to(x1, y1); cr.line_to(x2, y2); cr.stroke()
    # pulses along edges
    for n, (i, j) in enumerate(EDGES[::3]):
        ph = (t * 0.7 + n * 0.137) % 1.0
        (x1, y1, f1), (x2, y2, f2) = pts[i], pts[j]
        a = min(f1, f2) * alpha * glow
        if a < 0.05: continue
        px, py = lerp(x1, x2, ph), lerp(y1, y2, ph)
        cr.set_source_rgba(*WHITE, a * 0.8 * math.sin(ph * math.pi))
        cr.arc(px, py, s * 0.012, 0, 2 * math.pi); cr.fill()
    for k, (px, py, f) in enumerate(pts):
        on = 1.0 if BRAIN[k][2] < lit else 0.25
        tw = 0.75 + 0.25 * math.sin(t * 2.5 + k)
        c = mix(col1, col2, (BRAIN[k][0] + 1.1) / 2.2)
        cr.set_source_rgba(*c, alpha * f * on * tw)
        cr.arc(px, py, s * 0.018 * (0.7 + 0.6 * BRAIN[k][2]), 0, 2 * math.pi); cr.fill()

# ---------- text helpers ----------
def font(cr, size, bold=False, family="Inter"):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text(cr, s, x, y, size, col=WHITE, alpha=1.0, bold=False, align="center", family="Inter"):
    cr.new_path()
    font(cr, size, bold, family)
    ext = cr.text_extents(s)
    if align == "center": x -= ext[4] / 2
    elif align == "right": x -= ext[4]
    cr.set_source_rgba(*col, alpha)
    cr.move_to(x, y); cr.show_text(s); cr.new_path()
    return ext[4]

def grad_text(cr, s, x, y, size, alpha=1.0, bold=True):
    font(cr, size, bold)
    ext = cr.text_extents(s)
    x0 = x - ext[4] / 2
    g = cairo.LinearGradient(x0, 0, x0 + ext[4], 0)
    g.add_color_stop_rgba(0, *CYAN, alpha); g.add_color_stop_rgba(1, *VIOLET, alpha)
    cr.set_source(g); cr.move_to(x0, y); cr.show_text(s)

def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()

def chip(cr, label, cx, cy, alpha, col=CYAN, size=34, pad=28, fill=0.10):
    font(cr, size, True)
    w = cr.text_extents(label)[4] + pad * 2
    h = size * 1.9
    rrect(cr, cx - w / 2, cy - h / 2, w, h, h / 2)
    cr.set_source_rgba(*col, fill * alpha); cr.fill_preserve()
    cr.set_source_rgba(*col, 0.9 * alpha); cr.set_line_width(2.5); cr.stroke()
    text(cr, label, cx, cy + size * 0.36, size, WHITE, alpha, True)
    return w

def heading(cr, s, t, a=0.0, y=150, size=64, sub=None):
    k = prog(t, a, a + 0.6)
    if k <= 0: return
    text(cr, s, W / 2, y + (1 - k) * 20, size, WHITE, k, True)
    if sub: text(cr, sub, W / 2, y + 56, 30, MUTED, k)

def lock(cr, x, y, s, col, alpha, open_=0.0):
    cr.new_path()
    cr.set_line_width(s * 0.12)
    cr.set_source_rgba(*col, alpha)
    cr.arc(x, y - s * 0.35 - open_ * s * 0.3, s * 0.32, math.pi, 2 * math.pi)
    cr.stroke()
    rrect(cr, x - s * 0.5, y - s * 0.35, s, s * 0.8, s * 0.12)
    cr.fill()
    cr.set_source_rgba(*BG, alpha)
    cr.arc(x, y + s * 0.0, s * 0.09, 0, 2 * math.pi); cr.fill()

def person(cr, x, y, s, col, alpha):
    cr.new_path()
    cr.set_source_rgba(*col, alpha)
    cr.arc(x, y - s * 0.55, s * 0.28, 0, 2 * math.pi); cr.fill()
    cr.arc(x, y + s * 0.35, s * 0.5, math.pi, 2 * math.pi); cr.fill()

def globe(cr, x, y, s, col, alpha):
    cr.new_path()
    cr.set_source_rgba(*col, alpha); cr.set_line_width(s * 0.08)
    cr.arc(x, y, s * 0.5, 0, 2 * math.pi); cr.stroke()
    cr.save(); cr.translate(x, y); cr.scale(0.45, 1); cr.arc(0, 0, s * 0.5, 0, 2 * math.pi); cr.restore(); cr.stroke()
    cr.move_to(x - s * 0.5, y); cr.line_to(x + s * 0.5, y); cr.stroke()

def particle_flow(cr, x1, y1, x2, y2, t, n, col, alpha, arc=0.0, size=6, speed=0.5, seed=0):
    cr.new_path()
    for i in range(n):
        ph = (t * speed + i / n + seed * 0.31) % 1.0
        k = eout(ph)
        px = lerp(x1, x2, k)
        py = lerp(y1, y2, k) - math.sin(k * math.pi) * arc
        a = alpha * math.sin(ph * math.pi)
        cr.set_source_rgba(*col, a)
        cr.arc(px, py, size, 0, 2 * math.pi); cr.fill()

# ---------- icons for "fill" ----------
def icon(cr, kind, x, y, s, col, alpha):
    cr.new_path()
    cr.set_source_rgba(*col, alpha); cr.set_line_width(s * 0.08)
    if kind == "mic":
        rrect(cr, x - s * 0.18, y - s * 0.45, s * 0.36, s * 0.6, s * 0.18); cr.fill()
        cr.arc(x, y - s * 0.05, s * 0.32, 0, math.pi); cr.stroke()
        cr.move_to(x, y + s * 0.27); cr.line_to(x, y + s * 0.45); cr.stroke()
    elif kind == "photo":
        rrect(cr, x - s * 0.5, y - s * 0.38, s, s * 0.76, s * 0.1); cr.stroke()
        cr.arc(x + s * 0.2, y - s * 0.12, s * 0.1, 0, 2 * math.pi); cr.fill()
        cr.move_to(x - s * 0.42, y + s * 0.3); cr.line_to(x - s * 0.12, y - s * 0.05); cr.line_to(x + s * 0.12, y + s * 0.2)
        cr.line_to(x + s * 0.25, y + s * 0.08); cr.line_to(x + s * 0.42, y + s * 0.3); cr.close_path(); cr.fill()
    elif kind == "doc":
        cr.move_to(x - s * 0.35, y - s * 0.48); cr.line_to(x + s * 0.15, y - s * 0.48); cr.line_to(x + s * 0.35, y - s * 0.28)
        cr.line_to(x + s * 0.35, y + s * 0.48); cr.line_to(x - s * 0.35, y + s * 0.48); cr.close_path(); cr.stroke()
        for i in range(3):
            cr.move_to(x - s * 0.2, y - s * 0.1 + i * s * 0.18); cr.line_to(x + s * 0.2, y - s * 0.1 + i * s * 0.18); cr.stroke()
    elif kind == "video":
        rrect(cr, x - s * 0.5, y - s * 0.32, s * 0.7, s * 0.64, s * 0.1); cr.fill()
        cr.move_to(x + s * 0.25, y); cr.line_to(x + s * 0.5, y - s * 0.25); cr.line_to(x + s * 0.5, y + s * 0.25); cr.close_path(); cr.fill()
    elif kind == "audio":
        for i, hgt in enumerate([0.3, 0.7, 1.0, 0.55, 0.8, 0.4]):
            xx = x - s * 0.45 + i * s * 0.18
            cr.move_to(xx, y - hgt * s * 0.45); cr.line_to(xx, y + hgt * s * 0.45); cr.stroke()
    elif kind == "api":
        text(cr, "{ }", x, y + s * 0.2, s * 0.6, col, alpha, True, family="DejaVu Sans Mono")

# ---------- scenes ----------
def sc_hook(cr, t, d):
    msgs = [("Help me plan my mom's 60th birthday", 0.6, False), ("Of course! What does she love?", 1.8, True),
            ("Gardening, jazz, and the coast where she grew up", 3.0, False), ("Lovely. Here are three ideas...", 4.3, True)]
    for i, (m, a, ai) in enumerate(msgs):
        k = prog(t, a, a + 0.5)
        if k <= 0: continue
        font(cr, 34)
        w = cr.text_extents(m)[4] + 64
        x = 1500 - w if not ai else 420
        y = 230 + i * 120 + (1 - k) * 30
        rrect(cr, x, y, w, 80, 26)
        cr.set_source_rgba(*(VIOLET if not ai else (0.15, 0.2, 0.35)), 0.85 * k); cr.fill()
        text(cr, m, x + 32, y + 52, 34, WHITE, k, align="left")
        # memory dots floating up from each bubble
        if not ai:
            for j in range(5):
                ph = ((t - a) * 0.35 + j * 0.2) % 1.0
                if t - a < j * 0.2: continue
                px = x + w * (0.2 + 0.15 * j) + math.sin(ph * 6 + j) * 10
                py = y - ph * 160
                cr.set_source_rgba(*CYAN, k * 0.8 * math.sin(ph * math.pi))
                cr.arc(px, py, 5, 0, 2 * math.pi); cr.fill()
    k = prog(t, 4.6, 5.3)
    if k > 0:
        for i, w_ in enumerate(["Your stories.", "Your preferences.", "Your life."]):
            kk = prog(t, 4.6 + i * 0.7, 5.2 + i * 0.7)
            text(cr, w_, 560 + i * 400, 830, 44, CYAN if i < 2 else WHITE, kk, True)

def server_box(cr, x, y, w, h, label, alpha, col=GREY, fillk=0.0):
    rrect(cr, x, y, w, h, 18)
    cr.set_source_rgba(*col, 0.15 * alpha); cr.fill_preserve()
    cr.set_source_rgba(*col, 0.9 * alpha); cr.set_line_width(3); cr.stroke()
    for i in range(3):
        rrect(cr, x + 24, y + 30 + i * 62, w - 48, 44, 8)
        cr.set_source_rgba(*col, 0.3 * alpha); cr.fill()
        # filled memory
        if fillk > 0:
            rrect(cr, x + 24, y + 30 + i * 62, (w - 48) * clamp(fillk * 3 - i), 44, 8)
            cr.set_source_rgba(*CYAN, 0.55 * alpha); cr.fill()
    text(cr, label, x + w / 2, y + h + 50, 32, MUTED, alpha, True)

def sc_problem(cr, t, d):
    heading(cr, "Today, your AI memory isn't yours", t, 0.3)
    # user (left), company A (center), company B (right)
    person(cr, 330, 560, 120, WHITE, prog(t, 0.2, 0.8))
    text(cr, "You", 330, 700, 34, WHITE, prog(t, 0.2, 0.8), True)
    a1 = prog(t, 0.8, 1.4)
    fillA = prog(t, 1.2, 4.5)
    server_box(cr, 700, 400, 380, 230, "AI Company A", a1, GREY, fillA)
    particle_flow(cr, 420, 540, 700, 510, t, 10, CYAN, a1 * (1 - prog(t, 5.0, 5.5)), arc=60)
    lock(cr, 890, 380, 70, RED, prog(t, 3.0, 3.6))
    # switch to company B
    a2 = prog(t, 5.0, 5.6)
    if a2 > 0:
        server_box(cr, 1340, 400, 380, 230, "AI Company B", a2, GREY, 0.0)
        particle_flow(cr, 420, 560, 1340, 520, t, 10, CYAN, a2 * 0.8, arc=180, seed=3)
        k = prog(t, 6.0, 6.6)
        chip(cr, "Starting from zero", 1530, 330, k, RED, 30)
    k = prog(t, 8.4, 9.0)
    if k > 0:
        for i, w_ in enumerate(["Rented.", "Scattered.", "Owned by someone else."]):
            kk = prog(t, 8.4 + i * 0.6, 9.0 + i * 0.6)
            text(cr, w_, [520, 860, 1330][i], 860, 46, [MUTED, MUTED, RED][i], kk, True)

def logo(cr, cx, cy, s, t, alpha, form=1.0):
    draw_brain(cr, cx, cy, s, t, form=form, alpha=alpha)

def sc_reveal(cr, t, d):
    form = prog(t, 0.0, 2.4)
    draw_brain(cr, W / 2, 380, 270, t, form=form, glow=prog(t, 1.5, 3))
    k = prog(t, 1.6, 2.4)
    grad_text(cr, "MyaloLabs", W / 2, 770, 110, k)
    k2 = prog(t, 3.0, 3.8)
    text(cr, "A virtual brain that belongs to you", W / 2, 840, 40, WHITE, k2)
    for i, w_ in enumerate(["Personal", "Protected", "Lives in the cloud"]):
        kk = prog(t, 6.0 + i * 0.6, 6.6 + i * 0.6)
        if kk > 0: chip(cr, w_, [650, 960, 1300][i], 920, kk, [CYAN, VIOLET, PINK][i], 26, 22)

def sc_plugin(cr, t, d):
    heading(cr, "Plug your brain into any AI", t, 0.2)
    cx, cy = W / 2, 560
    draw_brain(cr, cx, cy, 190, t)
    names = ["Claude", "ChatGPT", "Copilot", "Your next AI"]
    pos = [(420, 380), (1500, 380), (420, 760), (1500, 760)]
    starts = [1.6, 2.4, 3.2, 4.0]
    for i, (n, (x, y), a) in enumerate(zip(names, pos, starts)):
        k = prog(t, a, a + 0.5)
        if k <= 0: continue
        cr.set_source_rgba(*CYAN, 0.35 * k); cr.set_line_width(3); cr.set_dash([10, 10], -t * 40)
        cr.move_to(x, y); cr.line_to(lerp(x, cx, 0.62), lerp(y, cy, 0.62)); cr.stroke(); cr.set_dash([])
        particle_flow(cr, cx, cy, lerp(cx, x, 0.85), lerp(cy, y, 0.85), t, 5, WHITE, k * prog(t, 6.0, 6.5), size=6, speed=0.6, seed=i)
        chip(cr, n, x, y, k, VIOLET if i == 3 else CYAN, 36)
    k = prog(t, 6.0, 6.6)
    if k > 0: chip(cr, "Context on demand", W / 2, 880, k, CYAN, 30)
    k = prog(t, 9.8, 10.4)
    if k > 0:
        wtxt = text(cr, "Only with your permission", W / 2 + 25, 975, 34, GREEN, k, True)
        lock(cr, W / 2 + 25 - wtxt / 2 - 40, 966, 34, GREEN, k)
        # shift chip up when permission line appears
    # cover the overlap: move chip up

YEARS_T0 = 0.6
def sc_years(cr, t, d):
    heading(cr, "100 parts. One for each year of your life.", t, 0.2)
    cols, rows, cs, gap = 20, 5, 66, 12
    gx = (W - (cols * cs + (cols - 1) * gap)) / 2
    gy = 300
    for n in range(100):
        r, c = divmod(n, cols)
        x, y = gx + c * (cs + gap), gy + r * (cs + gap)
        appear = YEARS_T0 + n * 0.045
        k = eout((t - appear) / 0.35)
        if k <= 0: continue
        kk = n / 99
        col = mix(CYAN, VIOLET, kk)
        s = cs * (0.6 + 0.4 * k)
        rrect(cr, x + (cs - s) / 2, y + (cs - s) / 2, s, s, 10)
        cr.set_source_rgba(*col, 0.22 * k); cr.fill_preserve()
        cr.set_source_rgba(*col, 0.85 * k); cr.set_line_width(2); cr.stroke()
        text(cr, str(n + 1), x + cs / 2, y + cs / 2 + 9, 24, WHITE, k, True)
    k = prog(t, 6.0, 6.6)
    if k > 0:
        text(cr, "Year 1", gx, 760, 34, CYAN, k, True, align="left")
        text(cr, "Year 100", W - gx, 760, 34, VIOLET, k, True, align="right")
        g = cairo.LinearGradient(gx + 140, 0, W - gx - 180, 0)
        g.add_color_stop_rgba(0, *CYAN, k); g.add_color_stop_rgba(1, *VIOLET, k)
        cr.set_source(g); cr.set_line_width(4)
        cr.move_to(gx + 140, 748); cr.line_to(W - gx - 180, 748); cr.stroke()
    k = prog(t, 7.0, 7.6)
    if k > 0: chip(cr, "Beta brain model", W / 2, 880, k, CYAN, 30)

def sc_layers(cr, t, d):
    heading(cr, "Every year has three layers", t, 0.1)
    # year card on left
    k = prog(t, 0.2, 0.8)
    rrect(cr, 260, 380, 300, 300, 30)
    cr.set_source_rgba(*VIOLET, 0.2 * k); cr.fill_preserve(); cr.set_source_rgba(*VIOLET, k); cr.set_line_width(3); cr.stroke()
    text(cr, "Year", 410, 500, 44, MUTED, k, True)
    text(cr, "27", 410, 600, 110, WHITE, k, True)
    layers = [("Public", "Shared with the world", GREEN, "globe", 1.4),
              ("Private", "For the people you trust", AMBER, "people", 4.0),
              ("Secret", "Sealed for you alone", RED, "lock", 6.6)]
    for i, (n, sub, col, ic, a) in enumerate(layers):
        kk = prog(t, a, a + 0.6)
        if kk <= 0: continue
        y = 300 + i * 170
        x = 760 + (1 - kk) * 60
        cr.set_source_rgba(*col, 0.4 * kk); cr.set_line_width(3)
        cr.move_to(560, 530); cr.curve_to(660, 530, 660, y + 65, x, y + 65); cr.stroke()
        rrect(cr, x, y, 900, 130, 24)
        cr.set_source_rgba(*col, 0.14 * kk); cr.fill_preserve(); cr.set_source_rgba(*col, 0.9 * kk); cr.stroke()
        if ic == "globe": globe(cr, x + 80, y + 65, 64, col, kk)
        elif ic == "people":
            person(cr, x + 62, y + 78, 48, col, kk); person(cr, x + 102, y + 78, 48, col, kk * 0.7)
        else: lock(cr, x + 80, y + 70, 56, col, kk)
        text(cr, n, x + 160, y + 62, 46, WHITE, kk, True, align="left")
        text(cr, sub, x + 160, y + 104, 30, MUTED, kk, align="left")

def sc_fill(cr, t, d):
    heading(cr, "Fill your brain your way", t, 0.1)
    items = [("mic", "Voice", 0.8), ("photo", "Photos", 3.0), ("doc", "Documents", 3.4),
             ("video", "Videos", 3.8), ("audio", "Audio", 4.2), ("api", "API", 7.0)]
    bx, by = 1380, 560
    draw_brain(cr, bx, by, 240, t, lit=0.3 + 0.7 * prog(t, 1, d - 1))
    for i, (kind, label, a) in enumerate(items):
        k = prog(t, a, a + 0.5)
        if k <= 0: continue
        y = 290 + i * 112
        x = 330
        cr.set_source_rgba(*CYAN, 0.1 * k); cr.arc(x, y, 46, 0, 2 * math.pi); cr.fill()
        icon(cr, kind, x, y, 54, CYAN if kind != "api" else VIOLET, k)
        text(cr, label, x + 80, y + 12, 36, WHITE, k, True, align="left")
        particle_flow(cr, x + 260, y, bx - 160, by, t, 6, CYAN if kind != "api" else VIOLET, k * 0.9,
                      arc=0, size=5, speed=0.45, seed=i)

def sc_learns(cr, t, d):
    draw_brain(cr, W / 2, 470, 300, t, lit=0.2 + 0.8 * prog(t, 0.2, 4.5), glow=0.5 + prog(t, 0, 5))
    words = [("story", 2.3, -520, -180), ("voice", 3.2, 540, -160), ("values", 4.1, -480, 200), ("memories", 1.2, 520, 220)]
    for w_, a, dx, dy in words:
        k = prog(t, a, a + 0.6)
        if k > 0: chip(cr, w_, W / 2 + dx, 470 + dy, k, CYAN, 34)
    k = prog(t, 5.4, 6.0)
    if k > 0:
        text(cr, "A reflection of you", W / 2, 900, 58, WHITE, k, True)
    k = prog(t, 7.5, 8.1)
    if k > 0:
        text(cr, "The context every AI has been missing", W / 2, 975, 36, CYAN, k)

def roadmap(cr, t, active, alpha):
    labels = ["Phase 1 · Beta brain", "Phase 2 · Humanoids", "Phase 3 · Legacy"]
    xs = [460, 960, 1460]
    cr.set_source_rgba(*GREY, 0.6 * alpha); cr.set_line_width(4)
    cr.move_to(xs[0], 110); cr.line_to(xs[2], 110); cr.stroke()
    for i, (l, x) in enumerate(zip(labels, xs)):
        on = i <= active
        col = [CYAN, VIOLET, PINK][i] if on else GREY
        cr.set_source_rgba(*col, alpha); cr.arc(x, 110, 14 if i == active else 10, 0, 2 * math.pi); cr.fill()
        text(cr, l, x, 165, 30, WHITE if i == active else MUTED, alpha, i == active)

def humanoid(cr, x, y, s, alpha):
    col = (0.75, 0.8, 0.95)
    cr.set_source_rgba(*col, 0.12 * alpha)
    # head
    rrect(cr, x - s * 0.55, y - s * 1.75, s * 1.1, s * 1.15, s * 0.45); cr.fill_preserve()
    cr.set_source_rgba(*col, 0.8 * alpha); cr.set_line_width(4); cr.stroke()
    # neck/body
    rrect(cr, x - s * 0.15, y - s * 0.62, s * 0.3, s * 0.25, 6); cr.set_source_rgba(*col, 0.5 * alpha); cr.fill()
    rrect(cr, x - s * 0.85, y - s * 0.38, s * 1.7, s * 1.7, s * 0.35)
    cr.set_source_rgba(*col, 0.12 * alpha); cr.fill_preserve(); cr.set_source_rgba(*col, 0.8 * alpha); cr.stroke()
    # arms
    for sgn in (-1, 1):
        rrect(cr, x + sgn * s * 0.95 - s * 0.18, y - s * 0.3, s * 0.36, s * 1.5, s * 0.18)
        cr.set_source_rgba(*col, 0.12 * alpha); cr.fill_preserve(); cr.set_source_rgba(*col, 0.8 * alpha); cr.stroke()
    # chest light
    cr.set_source_rgba(*CYAN, alpha * (0.6 + 0.4 * math.sin(time_g * 3)))
    cr.arc(x, y + s * 0.2, s * 0.1, 0, 2 * math.pi); cr.fill()

time_g = 0.0
def sc_humanoid(cr, t, d):
    global time_g; time_g = t
    roadmap(cr, t, 1, prog(t, 0, 0.6))
    hx, hy = 1260, 640
    k = prog(t, 0.5, 1.3)
    humanoid(cr, hx, hy, 190, k)
    # brain travels from left into head
    m = prog(t, 2.0, 4.2)
    bx = lerp(520, hx, m); by = lerp(600, hy - 225, m); bs = lerp(220, 75, m)
    draw_brain(cr, bx, by, bs, t)
    if m < 1:
        text(cr, "Your brain", 520, 830, 38, CYAN, prog(t, 0.6, 1.2) * (1 - m), True)
    k = prog(t, 4.4, 5.0)
    if k > 0:
        cr.set_source_rgba(*CYAN, 0.35 * k * (0.6 + 0.4 * math.sin(t * 4)))
        cr.set_line_width(6); cr.arc(hx, hy - 225, 140, 0, 2 * math.pi); cr.stroke()
    k = prog(t, 6.0, 6.6)
    if k > 0:
        text(cr, "One brain, from your phone to your home", 600, 960, 40, WHITE, k, True)

def sc_legacy(cr, t, d):
    roadmap(cr, t, 2, 1.0 - prog(t, d - 1.2, d - 0.4) * 0)
    cx, cy = W / 2, 560
    draw_brain(cr, cx, cy, 230, t, col1=VIOLET, col2=PINK, glow=0.8)
    # loved ones around
    k = prog(t, 3.0, 4.0)
    for i in range(5):
        ang = math.pi * (0.85 + 0.075 * 0) + 0
        a = math.radians(200 + i * 35)
        px, py = cx + math.cos(a) * 520, cy + 230 + math.sin(a) * -0 + 140 + (i % 2) * 0
        px = cx + (i - 2) * 300 + (0 if i != 2 else 0)
        py = 820
        if i == 2: continue
        kk = prog(t, 3.0 + i * 0.25, 3.6 + i * 0.25)
        person(cr, px, py, 70 if i in (1, 3) else 90, mix(WHITE, PINK, 0.3), kk * 0.9)
        # soft threads to the brain
        cr.set_source_rgba(*PINK, 0.25 * kk); cr.set_line_width(2)
        cr.move_to(px, py - 80); cr.curve_to(px, py - 220, cx, cy + 260, cx, cy + 170); cr.stroke()
        particle_flow(cr, cx, cy + 150, px, py - 80, t, 4, PINK, kk * 0.8, arc=40, size=5, speed=0.35, seed=i)
    k = prog(t, 6.0, 6.6)
    for i, w_ in enumerate(["Your stories", "Your advice", "Your way of seeing the world"]):
        kk = prog(t, 6.2 + i * 1.0, 6.8 + i * 1.0)
        if kk > 0: chip(cr, w_, [470, 960, 1450][i] if i < 2 else 1450, 300, kk, PINK, 30)

def sc_close(cr, t, d):
    form = 1.0
    draw_brain(cr, W / 2, 420, 260, t, form=form, glow=1.0)
    grad_text(cr, "MyaloLabs", W / 2, 810, 120, prog(t, 0.0, 0.6))
    ws = ["Your mind.", "Your memory.", "Forever yours."]
    font(cr, 46, True); gap = 40
    widths = [cr.text_extents(w_)[4] for w_ in ws]
    x = W / 2 - (sum(widths) + gap * 2) / 2
    for i, w_ in enumerate(ws):
        kk = prog(t, 0.9 + i * 0.7, 1.5 + i * 0.7)
        text(cr, w_, x, 900, 46, [WHITE, WHITE, CYAN][i], kk, True, align="left")
        x += widths[i] + gap
    k = prog(t, 4.0, 4.8)
    if k > 0: text(cr, "Building the virtual brain  ·  Beta coming soon", W / 2, 990, 30, MUTED, k)

FUN = {"hook": sc_hook, "problem": sc_problem, "reveal": sc_reveal, "plugin": sc_plugin, "years": sc_years,
       "layers": sc_layers, "fill": sc_fill, "learns": sc_learns, "humanoid": sc_humanoid, "legacy": sc_legacy, "close": sc_close}

# ---------- captions ----------
def caption_cues():
    cues = []
    for name, st, d, txt in TL:
        if name == "close": continue
        sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", txt) if s.strip()]
        # merge very short sentences
        merged = []
        for s in sents:
            if merged and (len(s) < 18 or len(merged[-1]) < 18) and len(merged[-1]) + len(s) < 80:
                merged[-1] += " " + s
            else:
                merged.append(s)
        tot = sum(len(s) for s in merged)
        a = st + LEAD
        for s in merged:
            dd = DUR[name] * len(s) / tot
            cues.append((a, a + dd, caption(s)))
            a += dd
    return cues
CUES = caption_cues()

def draw_caption(cr, t):
    for a, b, s in CUES:
        if a <= t < b + 0.15:
            font(cr, 34)
            # wrap
            words, lines, cur = s.split(), [], ""
            for w_ in words:
                if cr.text_extents(cur + " " + w_)[4] > 1500 and cur: lines.append(cur); cur = w_
                else: cur = (cur + " " + w_).strip()
            lines.append(cur)
            yb = H - 40 - (len(lines) - 1) * 46
            for i, l in enumerate(lines):
                w = cr.text_extents(l)[4]
                rrect(cr, W / 2 - w / 2 - 18, yb + i * 46 - 34, w + 36, 46, 10)
                cr.set_source_rgba(0, 0, 0, 0.55); cr.fill()
                text(cr, l, W / 2, yb + i * 46, 34, WHITE, 1.0)
            return

def bg(cr, t):
    cr.set_source_rgb(*BG); cr.paint()
    g = cairo.RadialGradient(W * 0.5, H * 0.45, 100, W * 0.5, H * 0.5, W * 0.75)
    g.add_color_stop_rgba(0, 0.08, 0.1, 0.25, 1); g.add_color_stop_rgba(1, *BG, 1)
    cr.set_source(g); cr.paint()
    # drifting stars
    r = random.Random(3)
    for i in range(90):
        x = (r.uniform(0, W) + t * r.uniform(3, 12)) % W
        y = r.uniform(0, H)
        cr.set_source_rgba(*WHITE, 0.08 + 0.12 * (0.5 + 0.5 * math.sin(t + i)))
        cr.arc(x, y, r.uniform(0.8, 2.2), 0, 2 * math.pi); cr.fill()

def frame(cr, t, captions=True):
    bg(cr, t)
    for name, st, d, _ in TL:
        if st <= t < st + d:
            lt = t - st
            d_ref = 0.7 + DUR_REF[name] + (4.0 if name == 'close' else 1.0)
            cr.push_group()
            FUN[name](cr, lt * d_ref / d, d_ref)
            cr.pop_group_to_source()
            fade = min(1, lt / 0.4, (d - lt) / 0.4) if name != "close" else min(1, lt / 0.4, (d - lt) / 1.2)
            cr.paint_with_alpha(clamp(fade))
            break
    if captions: draw_caption(cr, t)

def render(start_f, end_f, out, captions=True):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(start_f, end_f):
        frame(cr, f / FPS, captions)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
        for ts in sys.argv[2:]:
            frame(cr, float(ts)); surf.write_to_png(f"/tmp/work/still_{ts}.png")
    elif mode == "info":
        print(TOTAL); [print(n, round(s, 2), round(d, 2)) for n, s, d, _ in TL]
    elif mode == "part":
        i, n = int(sys.argv[2]), int(sys.argv[3])
        tf = int(TOTAL * FPS); per = math.ceil(tf / n)
        render(i * per, min(tf, (i + 1) * per), f"/tmp/work/part{i}.mp4", captions=sys.argv[4] == "1")
