"""Scene registry + reusable modular props for Huss City."""
import math
import random
from rbx import Inst, CF, P, A, Y, MAT, FACE, SHAPE, from_axes, _norm, _cross

random.seed(7331)

# ---------------------------------------------------------------- palette
# Bright daytime basketball theme ("Huss City")
C = dict(
    asphalt=(112, 118, 132), asphalt2=(124, 130, 144), pave=(178, 168, 208), sidewalk=(205, 205, 212),
    concrete=(192, 192, 198), concrete_d=(162, 164, 172), concrete_l=(226, 226, 232),
    brick=(214, 122, 102), brick_d=(190, 104, 92), brick_r=(230, 152, 122), plaster=(242, 228, 192),
    metal=(172, 178, 188), metal_d=(92, 100, 116), steel=(142, 150, 162),
    rust=(232, 92, 62), rust_d=(204, 72, 52), blue_m=(62, 132, 222), green_d=(72, 182, 92), red_d=(222, 62, 62),
    wood=(202, 152, 96), wood_d=(152, 106, 66), glass_d=(122, 182, 232), glass=(172, 222, 246),
    hazard=(255, 200, 40), black=(32, 32, 36), bone=(246, 246, 242),
    amber=(255, 192, 60), amber_dim=(255, 170, 50), red=(255, 92, 60), tox=(255, 150, 40),
    tox_d=(255, 132, 32), cyan=(80, 200, 255), water=(52, 162, 222), sludge=(72, 192, 236), sand=(72, 132, 232),
    grass=(92, 178, 72), leaf=(72, 166, 62), leaf2=(98, 192, 72), trunk=(112, 76, 46),
    court=(56, 92, 168), court_key=(232, 96, 46), line=(248, 248, 248), ball=(240, 120, 30),
    floor_wood=(214, 160, 100), fluid=(80, 200, 255),
)
L_SODIUM = (255, 236, 200)
L_AMBER = (255, 222, 172)
L_RED = (255, 160, 90)
L_GREEN = (120, 210, 255)
L_COLD = (236, 242, 255)
L_LAB = (236, 246, 255)


def dk(c, f=0.7):
    return (int(c[0] * f), int(c[1] * f), int(c[2] * f))


# ---------------------------------------------------------------- registry
COLLIDERS = []       # (cf, size, name, is_spawn)
VISIBLE = []         # (cf, size, name, color, material, parent_name) for overlap / z-fighting checks
MARKERS = []         # (zone_key, name, kind, (x, y, z))
SPAWNS = []          # (name, (x, y_top, z))
STATS = {"parts": 0, "lights": 0, "guis": 0}
_cnt = {}


def N(base):
    _cnt[base] = _cnt.get(base, 0) + 1
    return f"{base}_{_cnt[base]:02d}"


def folder(parent, name):
    return Inst("Folder", name, parent)


def model(parent, name):
    return Inst("Model", name, parent)


def part(parent, name, cf, size, color, mat="Concrete", collide=True, transp=0.0, shape=None, cls="Part",
         shadow=None, refl=0.0, touch=None, query=None):
    p = Inst(cls, name, parent)
    p.set("bool", "Anchored", True)
    p.set("bool", "CanCollide", collide)
    p.set("bool", "CanTouch", collide if touch is None else touch)
    p.set("bool", "CanQuery", collide if query is None else query)
    if shadow is None:
        shadow = collide and transp < 0.3 and mat != "Neon"
    p.set("bool", "CastShadow", shadow)
    p.set("CFrame", "CFrame", cf)
    p.set("Vector3", "size", size)
    p.set("Color3uint8", "Color3uint8", color)
    p.set("token", "Material", MAT[mat])
    p.set("float", "Transparency", transp)
    p.set("float", "Reflectance", refl)
    p.set("token", "TopSurface", 0)
    p.set("token", "BottomSurface", 0)
    if shape is not None and cls == "Part":
        p.set("token", "shape", SHAPE[shape])
    if collide:
        COLLIDERS.append((cf, size, name, cls == "SpawnLocation"))
    if transp < 1.0:
        VISIBLE.append((cf, size, name, color, mat, parent.name))
    STATS["parts"] += 1
    return p


def bx(parent, name, x0, x1, y0, y1, z0, z1, color, mat="Concrete", **kw):
    if x0 > x1: x0, x1 = x1, x0
    if y0 > y1: y0, y1 = y1, y0
    if z0 > z1: z0, z1 = z1, z0
    return part(parent, name, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0),
                color, mat, **kw)


def invisible(parent, name, x0, x1, y0, y1, z0, z1):
    return bx(parent, name, x0, x1, y0, y1, z0, z1, (0, 0, 0), "SmoothPlastic", transp=1.0, shadow=False,
              touch=False, query=False)


def ramp(parent, name, p0, p1, width, color, mat="Concrete", thick=2.0, **kw):
    """Slab whose TOP surface centre-line runs p0 -> p1."""
    d = _norm((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
    right = _norm((d[2], 0.0, -d[0]))
    up = _cross(d, right)
    L = math.sqrt(sum((p1[i] - p0[i]) ** 2 for i in range(3)))
    mid = tuple((p0[i] + p1[i]) / 2 - up[i] * thick / 2 for i in range(3))
    return part(parent, name, from_axes(mid, right, up, d), (width, thick, L), color, mat, **kw)


def pipe(parent, name, p0, p1, dia, color, mat="Metal", collide=False, **kw):
    d = _norm((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
    h = (0.0, 1.0, 0.0) if abs(d[1]) < 0.95 else (1.0, 0.0, 0.0)
    back = _norm(_cross(d, h))
    up = _cross(back, d)
    L = math.sqrt(sum((p1[i] - p0[i]) ** 2 for i in range(3)))
    mid = tuple((p0[i] + p1[i]) / 2 for i in range(3))
    return part(parent, name, from_axes(mid, d, up, back), (L, dia, dia), color, mat, shape="cyl",
                collide=collide, **kw)


def vcyl(x, y, z):
    """CFrame for an upright cylinder centred at (x, y, z)."""
    return P(x, y, z) * A(0, 0, 90)


# ---------------------------------------------------------------- lights / gui
def _c3(rgb):
    return (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)


LIGHT_BOOST = 1.0   # global multiplier for every light's Brightness
RANGE_BOOST = 1.15  # global multiplier for every light's Range


def add_light(parent, kind, color, bright, rng, angle=90, face="Bottom", shadows=False):
    cls = {"point": "PointLight", "spot": "SpotLight", "surface": "SurfaceLight"}[kind]
    l = Inst(cls, cls, parent)
    l.set("Color3", "Color", _c3(color))
    l.set("float", "Brightness", bright * LIGHT_BOOST)
    l.set("float", "Range", min(60.0, rng * RANGE_BOOST))  # Roblox caps Range at 60
    l.set("bool", "Shadows", shadows)
    l.set("bool", "Enabled", True)
    if kind != "point":
        l.set("float", "Angle", angle)
        l.set("token", "Face", FACE[face])
    STATS["lights"] += 1
    return l


def surface_text(p, text, fg, font=20, glow=True, ppu=30, bright=1.4):
    g = Inst("SurfaceGui", "SurfaceGui", p)
    g.set("token", "Face", FACE["Front"])
    g.set("token", "SizingMode", 1)
    g.set("float", "PixelsPerStud", ppu)
    g.set("float", "LightInfluence", 0.0 if glow else 1.0)
    g.set("float", "Brightness", bright if glow else 1.0)
    g.set("bool", "AlwaysOnTop", False)
    t = Inst("TextLabel", "Label", g)
    t.set("UDim2", "Size", (1, 0, 1, 0))
    t.set("float", "BackgroundTransparency", 1.0)
    t.set("int", "BorderSizePixel", 0)
    t.set("string", "Text", text)
    t.set("Color3", "TextColor3", _c3(fg))
    t.set("bool", "TextScaled", True)
    t.set("bool", "TextWrapped", True)
    t.set("token", "Font", font)
    STATS["guis"] += 1
    return g


# ---------------------------------------------------------------- zones
class Zone:
    def __init__(self, key, tag, mapf, lightf, npcf):
        self.key, self.tag = key, tag
        self.f = folder(mapf, key)
        self.st = folder(self.f, "Structure")
        self.pr = folder(self.f, "Props")
        self.dt = folder(self.f, "Details")
        self._ph = None
        self.lf = folder(lightf, key)
        self.mf = folder(npcf, key)

    @property
    def ph(self):
        if self._ph is None:
            self._ph = folder(self.f, "Placeholders")
        return self._ph


def fixture(z, name, cf, size, color, kind="point", bright=1.5, rng=22, angle=90, face="Bottom", shadows=False,
            mat="Neon", partcol=None, **kw):
    p = part(z.lf, name, cf, size, partcol or color, mat, collide=False, shadow=False, **kw)
    add_light(p, kind, color, bright, rng, angle, face, shadows)
    return p


def glow(z, name, cf, size, color, **kw):
    """Neon accent without a light source (cheap)."""
    return part(z.lf, name, cf, size, color, "Neon", collide=False, shadow=False, **kw)


MARKER_STYLE = {"Enemy": ((235, 70, 50), 4.0), "MiniBoss": ((190, 60, 255), 8.0),
                "Boss": ((255, 210, 40), 14.0), "NPC": ((70, 200, 255), 4.0)}


def marker(z, kind, x, y, zc):
    col, dia = MARKER_STYLE[kind]
    name = N(f"{kind}Spawn_{z.tag}")
    part(z.mf, name, P(x, y + 0.17, zc) * A(0, 0, 90), (0.3, dia, dia), col, "Neon", collide=False,
         shape="cyl", shadow=False, touch=False, query=False)
    MARKERS.append((z.key, name, kind, (x, y, zc)))


def sign(z, name, cf, w, h, text, fg=(255, 170, 60), bg=(16, 16, 18), font=20, parent=None, bright=1.4):
    p = part(parent or z.dt, name, cf, (w, h, 0.3), bg, "SmoothPlastic", collide=False, shadow=False)
    surface_text(p, text, fg, font=font, glow=True, bright=bright)
    return p


GRAFFITI = ["HOOPS", "DRIBBLE", "SLAM DUNK", "NOTHING BUT NET", "BALL IS LIFE", "TRAIN HARD", "GAME ON",
            "ALL STAR", "BUZZER BEATER", "MVP", "ONE MORE REP", "SWISH", "CROSSOVER", "FAST BREAK", "TEAM SPIRIT",
            "GO PRO"]
GRAF_COLS = [(255, 120, 30), (40, 120, 230), (230, 50, 60), (60, 170, 70), (250, 200, 30), (150, 80, 220)]


def graffiti(z, cf, w, h, text=None, col=None, font=22):
    p = part(z.dt, N(f"{z.tag}_Graffiti"), cf, (w, h, 0.05), (0, 0, 0), "SmoothPlastic", collide=False,
             transp=1.0, shadow=False, touch=False, query=False)
    surface_text(p, text or random.choice(GRAFFITI), col or random.choice(GRAF_COLS), font=font, glow=False)
    return p


def chevron(z, x, y, zc, yaw, col=(205, 135, 40), s=1.6):
    base = P(x, y + 0.14, zc) * Y(yaw)   # sits above court paint / inlays (no coplanar faces)
    m = model(z.dt, N(f"{z.tag}_FloorArrow"))
    for sg in (-1, 1):
        part(m, "Stroke", base * P(sg * 0.8 * s, 0, 0) * Y(sg * 33.7), (0.7 * s, 0.08, 2.9 * s), col, "Neon",
             collide=False, shadow=False)


def puddle(z, x, y, zc, d, col=None):
    """Bright theme: no puddles (kept as a no-op so layouts stay unchanged)."""
    return None


def tree(z, x, y, zc, s=1.0):
    m = model(z.pr, N(f"{z.tag}_Tree"))
    part(m, "Trunk", vcyl(x, y + 3 * s, zc), (6 * s, 1.2 * s, 1.2 * s), C["trunk"], "Wood", shape="cyl")
    for (dx, dy, dz, d, col) in [(0, 7.6, 0, 7.0, C["leaf"]), (1.9, 6.6, 1.0, 5.2, C["leaf2"]),
                                 (-1.7, 6.9, -1.2, 5.0, C["leaf2"]), (0.4, 9.6, -0.4, 4.4, C["leaf2"])]:
        part(m, "Canopy", P(x + dx * s, y + dy * s, zc + dz * s), (d * s, d * s, d * s), col, "SmoothPlastic",
             shape="ball", collide=False, shadow=True)
    return m


def ball(parent, name, cf, d, collide=False):
    m = model(parent, name)
    part(m, "Ball", cf, (d, d, d), C["ball"], "SmoothPlastic", shape="ball", collide=collide, shadow=True)
    for rot in (CF(), Y(90), A(0, 0, 90)):
        part(m, "Seam", cf * rot, (max(0.12, d * 0.03), d * 1.01, d * 1.01), C["black"], "SmoothPlastic",
             shape="cyl", collide=False, shadow=False)
    return m


def hoop(z, cf, parent=None):
    """Basketball hoop: pole at cf, backboard/rim toward cf's look direction (-Z)."""
    m = model(parent or z.pr, N(f"{z.tag}_Hoop"))
    part(m, "Base", cf * P(0, 0.25, 0), (2.4, 0.5, 2.4), C["metal_d"], "Metal")
    part(m, "Pole", cf * P(0, 6.5, 0) * A(0, 0, 90), (13, 0.7, 0.7), C["metal_d"], "Metal", shape="cyl")
    part(m, "Arm", cf * P(0, 12.6, -1.5), (0.5, 0.5, 3), C["metal_d"], "Metal", collide=False)
    part(m, "Backboard", cf * P(0, 12, -3.1), (6, 3.6, 0.3), C["bone"], "SmoothPlastic")
    part(m, "Target", cf * P(0, 11.4, -3.1), (2, 1.5, 0.34), (230, 60, 50), "SmoothPlastic", collide=False)
    rim = cf * P(0, 10.2, -4.4)
    for k in range(8):
        a = math.radians(k * 45)
        part(m, "Rim", rim * P(1.15 * math.cos(a), 0, 1.15 * math.sin(a)) * Y(-k * 45), (0.15, 0.15, 0.95),
             C["ball"], "Metal", collide=False, shadow=False)
    part(m, "Net", rim * P(0, -0.9, 0) * A(0, 0, 90), (1.7, 2.1, 2.1), C["bone"], "Fabric", shape="cyl",
         collide=False, transp=0.45, shadow=False)
    return m


def court(z, cx, y, cz, L, Wd, yaw=0.0, surface=None, key=None, line=None, hoops=True):
    """Painted basketball court (non-collide paint over a floor) + 2 hoops. Long axis = local X."""
    surface, key, line = surface or C["court"], key or C["court_key"], line or C["line"]
    base = P(cx, y, cz) * Y(yaw)
    m = model(z.dt, N(f"{z.tag}_Court"))

    def paint(name, lx, lz, sx, sz, col, h=0.0):
        part(m, name, base * P(lx, 0.04 + h, lz), (sx, 0.06, sz), col, "SmoothPlastic", collide=False,
             shadow=False)

    paint("Surface", 0, 0, L, Wd, surface)
    lk = min(0.2 * L, 10)
    for sg in (-1, 1):
        paint("Key", sg * (L / 2 - lk / 2 - 0.1), 0, lk - 0.2, Wd * 0.32, key, 0.01)
        paint("Baseline", sg * (L / 2 - 0.3), 0, 0.4, Wd - 0.2, line, 0.02)
        paint("Sideline", 0, sg * (Wd / 2 - 0.3), L - 0.2, 0.4, line, 0.02)
    paint("CenterLine", 0, 0, 0.4, Wd, line, 0.02)
    part(m, "CenterCircle", base * P(0, 0.07, 0) * A(0, 0, 90), (0.06, Wd * 0.3, Wd * 0.3), line, "SmoothPlastic",
         shape="cyl", collide=False, shadow=False)
    part(m, "CenterDot", base * P(0, 0.08, 0) * A(0, 0, 90), (0.06, Wd * 0.3 - 0.8, Wd * 0.3 - 0.8), key,
         "SmoothPlastic", shape="cyl", collide=False, shadow=False)
    if hoops:
        hoop(z, base * P(L / 2 + 1.5, 0, 0) * Y(90), parent=m)
        hoop(z, base * P(-L / 2 - 1.5, 0, 0) * Y(-90), parent=m)
    return m


def hazard_strip(parent, name, a0, a1, f0, f1, y, axis="x", seg=2.0):
    m = model(parent, name)
    n = max(1, int(round((a1 - a0) / seg)))
    step = (a1 - a0) / n
    for i in range(n):
        col = C["hazard"] if i % 2 == 0 else C["black"]
        s0, s1 = a0 + i * step, a0 + (i + 1) * step
        if axis == "x":
            bx(m, "Stripe", s0, s1, y, y + 0.06, f0, f1, col, "SmoothPlastic", collide=False, shadow=False)
        else:
            bx(m, "Stripe", f0, f1, y, y + 0.06, s0, s1, col, "SmoothPlastic", collide=False, shadow=False)
    return m


# ---------------------------------------------------------------- walls
def wall_run(parent, base, axis, f0, f1, a0, a1, y0, y1, col, mat, openings=(), hidden=False, **kw):
    """axis 'x': runs along x in [a0,a1] occupying z in [f0,f1]; axis 'z': along z, occupying x in [f0,f1].
    openings: (o0, o1, top) along the run; top=None -> full-height gap, else lintel from top to y1."""
    def seg(s0, s1, yy0, yy1):
        if s1 - s0 < 1e-3 or yy1 - yy0 < 1e-3:
            return
        if axis == "x":
            args = (s0, s1, yy0, yy1, f0, f1)
        else:
            args = (f0, f1, yy0, yy1, s0, s1)
        if hidden:
            invisible(parent, N(base), args[0], args[1], args[2], args[3], args[4], args[5])
        else:
            bx(parent, N(base), *args, col, mat, **kw)

    cur = a0
    for o0, o1, top in sorted(openings):
        if o0 > cur:
            seg(cur, o0, y0, y1)
        if top is not None and top < y1:
            seg(max(o0, a0), min(o1, a1), top, y1)
        cur = max(cur, o1)
    if cur < a1:
        seg(cur, a1, y0, y1)


def room(z, base, rect, fy, cy, openings, wcol, wmat, fcol, fmat, ccol=None, floor=True, t=2.0, inset=None):
    """Box room. A side whose opening spans the whole side is 'open': no wall is built there and the ceiling /
    side walls stop `inset` studs short of it, so they don't overlap the neighbouring room's wall."""
    x0, x1, z0, z1 = rect
    o, inset = openings, inset or {}

    def is_open(side):
        lo, hi = (x0, x1) if side in "NS" else (z0, z1)
        return any(top is None and a <= lo and b >= hi for a, b, top in o.get(side, []))

    op = {s: is_open(s) for s in "NSWE"}
    ins = {s: (inset.get(s, t) if op[s] else -t) for s in "NSWE"}
    ax0, ax1, az0, az1 = x0 + ins["W"], x1 - ins["E"], z0 + ins["N"], z1 - ins["S"]
    if floor:
        bx(z.st, f"{base}_Floor", x0, x1, fy - 2, fy, z0, z1, fcol, fmat)
    bx(z.st, f"{base}_Ceiling", ax0, ax1, cy, cy + t, az0, az1, ccol or dk(wcol, 0.8), wmat)
    wz0, wz1 = max(z0, az0), min(z1, az1)
    if not op["N"]:
        wall_run(z.st, f"{base}_Wall", "x", z0 - t, z0, ax0, ax1, fy - 2, cy, wcol, wmat, o.get("N", []))
    if not op["S"]:
        wall_run(z.st, f"{base}_Wall", "x", z1, z1 + t, ax0, ax1, fy - 2, cy, wcol, wmat, o.get("S", []))
    if not op["W"]:
        wall_run(z.st, f"{base}_Wall", "z", x0 - t, x0, wz0, wz1, fy - 2, cy, wcol, wmat, o.get("W", []))
    if not op["E"]:
        wall_run(z.st, f"{base}_Wall", "z", x1, x1 + t, wz0, wz1, fy - 2, cy, wcol, wmat, o.get("E", []))


def boundary_rect(parent, tag, rect, fy, openings, height=160.0):
    """Invisible walls hugging the outside of rect. openings: side -> [(a0, a1)]."""
    x0, x1, z0, z1 = rect
    y0, y1 = fy - 4, fy + height
    op = {k: [(a, b, None) for a, b in v] for k, v in openings.items()}
    b = f"Boundary_{tag}"
    wall_run(parent, b, "x", z0 - 1, z0, x0 - 1, x1 + 1, y0, y1, None, None, op.get("N", []), hidden=True)
    wall_run(parent, b, "x", z1, z1 + 1, x0 - 1, x1 + 1, y0, y1, None, None, op.get("S", []), hidden=True)
    wall_run(parent, b, "z", x0 - 1, x0, z0, z1, y0, y1, None, None, op.get("W", []), hidden=True)
    wall_run(parent, b, "z", x1, x1 + 1, z0, z1, y0, y1, None, None, op.get("E", []), hidden=True)


CITY_COLS = [(242, 202, 160), (172, 202, 238), (236, 172, 160), (202, 226, 182), (246, 232, 182),
             (212, 192, 232), (232, 232, 238)]
WH_COLS = [(202, 212, 228), (232, 192, 152), (172, 212, 202), (222, 222, 212), (192, 202, 232)]
AWNING_COLS = [(62, 132, 222), (242, 122, 42), (72, 182, 92), (222, 62, 62), (152, 92, 222)]
SHOP_TEXT = [("SNEAKERS", (255, 120, 30)), ("JERSEYS", (40, 120, 230)), ("SMOOTHIES", (60, 170, 70)),
             ("GYM", (230, 50, 60)), ("PIZZA", (250, 170, 30)), ("SPORTS SHOP", (40, 120, 230)),
             ("ICE CREAM", (220, 90, 170)), ("ARCADE", (150, 80, 220)), ("TICKETS", (255, 120, 30))]


def facade(z, side, rect, fy, depth, openings=(), hmin=22.0, hmax=42.0, style="city", graf=0.3, shops=0.25):
    """Row of building masses wrapping the outside of one rect side; inner faces are dressed."""
    x0, x1, z0, z1 = rect
    if side == "N":
        along, a0, a1, f0, f1, face, inward = "x", x0 - depth, x1 + depth, z0 - depth, z0, z0, 1
    elif side == "S":
        along, a0, a1, f0, f1, face, inward = "x", x0 - depth, x1 + depth, z1, z1 + depth, z1, -1
    elif side == "W":
        along, a0, a1, f0, f1, face, inward = "z", z0, z1, x0 - depth, x0, x0, 1
    else:
        along, a0, a1, f0, f1, face, inward = "z", z0, z1, x1, x1 + depth, x1, -1
    if along == "x":
        yaw = 180 if inward == 1 else 0
    else:
        yaw = -90 if inward == 1 else 90

    def B(parent, name, c0, c1, y0, y1, d0, d1, col, mat, **kw):
        if along == "x":
            return bx(parent, name, c0, c1, y0, y1, d0, d1, col, mat, **kw)
        return bx(parent, name, d0, d1, y0, y1, c0, c1, col, mat, **kw)

    def prot(p):
        return face, face + p * inward

    def face_cf(c, yc, p):
        if along == "x":
            return P(c, yc, face + p * inward) * Y(yaw)
        return P(face + p * inward, yc, c) * Y(yaw)

    solids, cur = [], a0
    for o0, o1, top in sorted(openings):
        if o0 > cur:
            solids.append((cur, o0))
        if top is not None:
            m = model(z.st, N(f"{z.tag}_Bridge"))
            B(m, "Mass", o0, o1, fy + top, fy + top + 12, f0, f1, C["concrete_d"], "Concrete")
            B(m, "Trim", o0, o1, fy + top, fy + top + 1, *prot(0.4), C["metal_d"], "Metal", collide=False)
        cur = o1
    solids.append((cur, a1))

    for s0, s1 in solids:
        pos = s0
        while pos < s1 - 0.01:
            L = random.uniform(16, 30)
            if s1 - (pos + L) < 10:
                L = s1 - pos
            c0, c1 = pos, pos + L
            pos = c1
            h = random.uniform(hmin, hmax)
            m = model(z.st, N(f"{z.tag}_Building"))
            if style == "city":
                col = random.choice(CITY_COLS)
                B(m, "Mass", c0, c1, fy - 2, fy + h, f0, f1, col, random.choice(["Brick", "Brick", "Concrete", "Slate"]))
                yb = fy + 11
                while yb + 3.2 < fy + h - 3:
                    B(m, "WindowBand", c0 + 1.5, c1 - 1.5, yb, yb + 3.2, *prot(0.25), C["glass_d"], "Glass",
                      collide=False)
                    yb += 8
                aw = random.choice(AWNING_COLS)
                B(m, "Storefront", c0 + 0.15 * L, c1 - 0.15 * L, fy, fy + 8.5, *prot(0.3), C["glass"], "Glass",
                  collide=False)
                B(m, "Awning", c0 + 0.12 * L, c1 - 0.12 * L, fy + 8.5, fy + 9.3, *prot(2.2), aw, "Fabric",
                  collide=False)
                B(m, "Cornice", c0, c1, fy + h - 1.2, fy + h, *prot(0.8), dk(col, 0.75), "Concrete", collide=False)
                if random.random() < graf and L > 10:
                    graffiti(z, face_cf((c0 + c1) / 2, fy + 4.5, 0.36), min(L * 0.55, 12), 3.2)
                if random.random() < shops and L > 12:
                    txt, tc = random.choice(SHOP_TEXT)
                    sign(z, N(f"{z.tag}_ShopSign"), face_cf((c0 + c1) / 2, fy + 10.6, 0.5), min(L * 0.5, 11), 2.0,
                         txt, fg=tc, bg=(250, 250, 246), bright=1.0)
            else:
                col = random.choice(WH_COLS)
                B(m, "Mass", c0, c1, fy - 2, fy + h, f0, f1, col, "CorrodedMetal")
                B(m, "Stripe", c0, c1, fy + 7, fy + 8, *prot(0.25), dk(col, 0.6), "Metal", collide=False)
                if random.random() < 0.45 and L > 14:
                    B(m, "RollupDoor", c0 + 3, c1 - 3, fy, fy + 6.8, *prot(0.3), (70, 72, 74), "DiamondPlate",
                      collide=False)
                B(m, "Cornice", c0, c1, fy + h - 1.2, fy + h, *prot(0.8), dk(col, 0.7), "Metal", collide=False)
                if random.random() < graf and L > 10:
                    graffiti(z, face_cf((c0 + c1) / 2, fy + 3.5, 0.36), min(L * 0.5, 10), 2.8)


def block_building(z, name, x0, x1, z0, z1, h, fy=0.0, col=None):
    """Free-standing city block with window bands on all 4 sides."""
    col = col or random.choice(CITY_COLS)
    m = model(z.st, name)
    bx(m, "Mass", x0, x1, fy - 2, fy + h, z0, z1, col, "Brick")
    yb = fy + 11
    while yb + 3.2 < fy + h - 3:
        bx(m, "Band_N", x0 + 1, x1 - 1, yb, yb + 3.2, z0 - 0.25, z0, C["glass_d"], "Glass", collide=False)
        bx(m, "Band_S", x0 + 1, x1 - 1, yb, yb + 3.2, z1, z1 + 0.25, C["glass_d"], "Glass", collide=False)
        bx(m, "Band_W", x0 - 0.25, x0, yb, yb + 3.2, z0 + 1, z1 - 1, C["glass_d"], "Glass", collide=False)
        bx(m, "Band_E", x1, x1 + 0.25, yb, yb + 3.2, z0 + 1, z1 - 1, C["glass_d"], "Glass", collide=False)
        yb += 8
    bx(m, "Roof_Lip", x0 - 0.6, x1 + 0.6, fy + h - 1, fy + h + 0.3, z0 - 0.6, z1 + 0.6, dk(col, 0.7), "Concrete",
       collide=False)
    return m


# ---------------------------------------------------------------- props
def streetlamp(z, x, zc, yaw, y=0.0, h=16.0, broken=False, col=L_SODIUM, shadows=False, bright=2.4):
    nm = N(f"{z.tag}_StreetLamp")
    m = model(z.pr, nm)
    base = P(x, y, zc) * Y(yaw)
    broken = False  # bright theme: every lamp works
    b2 = base * (A(7, 0, -5) if broken else CF())
    part(m, "Base", base * P(0, 0.5, 0), (1.4, 1.0, 1.4), C["metal_d"], "Metal")
    part(m, "Pole", b2 * P(0, h / 2, 0) * A(0, 0, 90), (h, 0.7, 0.7), C["black"], "Metal", shape="cyl")
    part(m, "Arm", b2 * P(0, h - 0.3, -1.8), (0.4, 0.4, 3.6), C["metal_d"], "Metal", collide=False)
    hc = b2 * P(0, h - 0.65, -3.4)
    if broken:
        part(m, "Head_Broken", hc, (1.4, 0.5, 2.2), (38, 38, 40), "SmoothPlastic", collide=False)
    else:
        fixture(z, nm + "_Head", hc, (1.4, 0.5, 2.2), col, "spot", bright=bright, rng=40, angle=115, face="Bottom",
                shadows=shadows)
    return m


def floodmast(z, x, zc, aim_x, aim_z, h=30.0, col=L_COLD, heads=2, bright=3.0, rng=90):
    m = model(z.pr, N(f"{z.tag}_FloodMast"))
    part(m, "Mast", vcyl(x, h / 2, zc), (h, 1.4, 1.4), C["steel"], "Metal", shape="cyl")
    part(m, "Base", P(x, 0.6, zc), (3, 1.2, 3), C["concrete"], "Concrete")
    yaw = math.degrees(math.atan2(-(aim_x - x), -(aim_z - zc)))
    bar = P(x, h, zc) * Y(yaw)
    part(m, "Crossbar", bar, (6, 0.6, 0.6), C["steel"], "Metal", collide=False)
    for i in range(heads):
        off = -2.0 + 4.0 * i / max(1, heads - 1) if heads > 1 else 0
        fixture(z, N(f"{z.tag}_Floodlight"), bar * P(off, 0.4, -0.6) * A(-35, 0, 0), (1.8, 1.2, 0.6), col,
                "spot", bright=bright, rng=rng, angle=60, face="Front", shadows=(i == 0))
    return m


def car(z, x, zc, yaw, col=None, y=0.0, wrecked=False, flipped=False, tilt=0.0):
    m = model(z.pr, N(f"{z.tag}_Car"))
    col = col or random.choice([(222, 62, 62), (62, 132, 222), (250, 202, 42), (242, 242, 242), (72, 182, 92)])
    wrecked = False
    base = P(x, y, zc) * Y(yaw)
    part(m, "Body", base * P(0, 1.9, 0), (6, 2.6, 12), col, "Metal")
    part(m, "Cabin", base * P(0, 4.2, 0.6), (5.4, 2.0, 6.4), C["glass_d"], "Glass")
    part(m, "Roof", base * P(0, 5.3, 0.6), (5.6, 0.3, 5.6), col, "Metal", collide=False)
    for sx in (-2.9, 2.9):
        for sz in (-3.8, 3.8):
            part(m, "Wheel", base * P(sx, 1.1, sz), (1.0, 2.2, 2.2), (22, 22, 24), "Fabric", shape="cyl",
                 collide=False)
    if not wrecked:
        part(m, "TailLights", base * P(0, 2.6, 6.02), (5, 0.4, 0.1), (90, 20, 20), "SmoothPlastic", collide=False)
    return m


def bus(z, x, zc, yaw, tilt=0.0):
    m = model(z.pr, N(f"{z.tag}_TeamBus"))
    base = P(x, 0, zc) * Y(yaw) * A(0, 0, tilt)
    part(m, "Body", base * P(0, 5.6, 0), (9, 9, 34), (62, 112, 222), "Metal")
    part(m, "WindowBand", base * P(0, 7.2, 0), (9.2, 2.6, 30), C["glass_d"], "Glass", collide=False)
    part(m, "Stripe", base * P(0, 3.4, 0), (9.15, 0.8, 34.02), C["ball"], "SmoothPlastic", collide=False)
    for sz in (-12, 0, 12):
        for sx in (-4.3, 4.3):
            part(m, "Wheel", base * P(sx, 1.4, sz), (1.2, 2.8, 2.8), (22, 22, 24), "Fabric", shape="cyl",
                 collide=False)
    return m


def jersey(z, x, zc, yaw, y=0.0, stripe=True):
    m = model(z.pr, N(f"{z.tag}_Barrier"))
    b = P(x, y, zc) * Y(yaw)
    part(m, "Base", b * P(0, 0.6, 0), (2.6, 1.2, 8), C["concrete_l"], "Concrete")
    part(m, "Top", b * P(0, 2.1, 0), (1.2, 1.8, 8), C["concrete_l"], "Concrete")
    if stripe:
        part(m, "Stripe", b * P(0, 2.3, 0), (1.26, 0.5, 7.9), C["hazard"], "SmoothPlastic", collide=False)
    return m


def sandbags(z, x, zc, yaw, L=8.0, y=0.0):
    m = model(z.pr, N(f"{z.tag}_Sandbags"))
    b = P(x, y, zc) * Y(yaw)
    part(m, "Row1", b * P(0, 0.75, 0), (L, 1.5, 2.2), C["sand"], "Fabric")
    part(m, "Row2", b * P(0, 2.1, 0), (L - 1, 1.2, 1.8), dk(C["sand"], 0.85), "Fabric")
    return m


def dumpster(z, x, zc, yaw, col=None, y=0.0):
    col = col or random.choice([(72, 182, 92), (62, 132, 222), (250, 190, 40)])
    m = model(z.pr, N(f"{z.tag}_Bin"))
    b = P(x, y, zc) * Y(yaw)
    part(m, "Bin", b * P(0, 2.0, 0), (7, 4, 4), col, "Metal")
    part(m, "Lid", b * P(0, 4.3, 0.3) * A(-14, 0, 0), (7.2, 0.3, 4.2), dk(col), "Metal", collide=False)
    part(m, "TrashBag", b * P(4.6, 0.8, 0.5) * Y(20), (1.8, 1.6, 1.8), (24, 28, 24), "Fabric", collide=False)
    return m


def barrel(z, x, y, zc, col=None, fire=False):
    """Bright theme: barrels become ball bins topped with a basketball."""
    col = col or random.choice([C["rust"], C["blue_m"], C["green_d"], C["hazard"]])
    part(z.pr, N(f"{z.tag}_BallBin"), vcyl(x, y + 1.8, zc), (3.6, 2.4, 2.4), col, "SmoothPlastic", shape="cyl")
    ball(z.pr, N(f"{z.tag}_Basketball"), P(x, y + 4.4, zc), 1.8)


def crates(z, x, zc, s=5.0, n=1, y=0.0, yaw=0.0):
    m = model(z.pr, N(f"{z.tag}_CrateStack"))
    for k in range(n):
        ss = s * (1 - 0.08 * k)
        part(m, "Crate", P(x, y + k * s * 0.96 + ss / 2, zc) * Y(yaw + random.uniform(-8, 8)), (ss, ss, ss),
             random.choice([C["wood"], dk(C["wood"], 0.85), (100, 82, 58)]), "WoodPlanks")
    return m


def pallet(z, x, y, zc, yaw=0.0):
    part(z.pr, N(f"{z.tag}_Pallet"), P(x, y + 0.3, zc) * Y(yaw), (4, 0.6, 4), C["wood_d"], "WoodPlanks")


def container(z, x0, x1, y0, z0, z1, col):
    m = model(z.pr, N(f"{z.tag}_Container"))
    bx(m, "Body", x0, x1, y0, y0 + 10, z0, z1, col, "CorrodedMetal")
    if (x1 - x0) > (z1 - z0):
        bx(m, "Doors", x1, x1 + 0.25, y0 + 0.4, y0 + 9.6, z0 + 0.4, z1 - 0.4, dk(col, 0.8), "Metal", collide=False)
        bx(m, "TopRail", x0 + 0.3, x1 - 0.3, y0 + 9.6, y0 + 10.05, z0 + 0.2, z1 - 0.2, dk(col, 0.6), "Metal",
           collide=False)
    else:
        bx(m, "Doors", x0 + 0.4, x1 - 0.4, y0 + 0.4, y0 + 9.6, z1, z1 + 0.25, dk(col, 0.8), "Metal", collide=False)
        bx(m, "TopRail", x0 + 0.2, x1 - 0.2, y0 + 9.6, y0 + 10.05, z0 + 0.3, z1 - 0.3, dk(col, 0.6), "Metal",
           collide=False)
    return m


def forklift(z, x, y, zc, yaw):
    b = P(x, y, zc) * Y(yaw)
    m = model(z.pr, N(f"{z.tag}_Forklift"))
    yel = (160, 118, 28)
    part(m, "Body", b * P(0, 1.9, 0.5), (4, 2.6, 6), yel, "Metal")
    part(m, "Counterweight", b * P(0, 2.2, 3.7), (4, 2.8, 1.4), (40, 40, 42), "Metal")
    part(m, "Seat", b * P(0, 3.7, 1.4), (2, 1, 2), (30, 30, 30), "Fabric", collide=False)
    for sx in (-1.8, 1.8):
        part(m, "RoofPost", b * P(sx, 5.6, -0.8), (0.3, 4.6, 0.3), (30, 30, 30), "Metal", collide=False)
        part(m, "RoofPost", b * P(sx, 5.6, 3.0), (0.3, 4.6, 0.3), (30, 30, 30), "Metal", collide=False)
        part(m, "Fork", b * P(sx * 0.55, 0.3, -4.6), (0.4, 0.3, 3.6), (40, 40, 42), "Metal", collide=False)
    part(m, "Roof", b * P(0, 8.0, 1.1), (4, 0.3, 4.4), yel, "Metal", collide=False)
    part(m, "Mast", b * P(0, 4.6, -2.7), (3.4, 8.4, 0.5), (56, 56, 58), "Metal")
    for sx in (-2.1, 2.1):
        for sz in (-1.6, 2.6):
            part(m, "Wheel", b * P(sx, 0.85, sz), (0.8, 1.7, 1.7), (22, 22, 24), "Fabric", shape="cyl",
                 collide=False)
    return m


def bench(z, x, zc, yaw, y=0.0):
    b = P(x, y, zc) * Y(yaw)
    m = model(z.pr, N(f"{z.tag}_Bench"))
    part(m, "Seat", b * P(0, 1.7, 0), (6, 0.4, 1.8), C["wood_d"], "WoodPlanks")
    part(m, "Back", b * P(0, 2.9, 0.8), (6, 1.6, 0.3), C["wood_d"], "WoodPlanks", collide=False)
    for sx in (-2.5, 2.5):
        part(m, "Leg", b * P(sx, 0.75, 0.1), (0.4, 1.5, 1.6), C["metal_d"], "Metal")


def planter(z, x, zc, yaw=0.0, tree=True):
    b = P(x, 0, zc) * Y(yaw)
    m = model(z.pr, N(f"{z.tag}_Planter"))
    part(m, "Box", b * P(0, 1.2, 0), (8, 2.4, 4), C["concrete"], "Concrete")
    part(m, "Soil", b * P(0, 2.45, 0), (7.2, 0.1, 3.2), (40, 34, 28), "Fabric", collide=False)
    if tree:
        part(m, "DeadTrunk", b * P(0, 6.0, 0) * A(0, 0, 86), (7.5, 0.8, 0.8), (46, 38, 32), "Wood", shape="cyl")
        part(m, "Branch", b * P(1.2, 8.8, 0) * A(0, 0, 40), (3.5, 0.4, 0.4), (46, 38, 32), "Wood", shape="cyl",
             collide=False)
        part(m, "Branch", b * P(-1.0, 9.4, 0.3) * A(0, 30, 130), (3.0, 0.35, 0.35), (46, 38, 32), "Wood",
             shape="cyl", collide=False)


def console(z, x, y, zc, yaw, screen=(70, 170, 230), parent=None):
    b = P(x, y, zc) * Y(yaw)
    m = model(parent or z.pr, N(f"{z.tag}_Console"))
    part(m, "Desk", b * P(0, 1.5, 0), (6, 3, 2.6), C["metal_d"], "Metal")
    part(m, "Panel", b * P(0, 3.15, -0.2) * A(25, 0, 0), (6, 0.3, 2.4), C["steel"], "Metal", collide=False)
    part(m, "Screen", b * P(0, 4.6, 0.9), (4.4, 2.2, 0.2), screen, "Neon", collide=False, shadow=False)
    return m


def tank(z, x, y, zc, dia=8.0, h=14.0, broken=False, parent=None):
    m = model(parent or z.pr, N(f"{z.tag}_ContainmentTank" + ("_Broken" if broken else "")))
    part(m, "Base", vcyl(x, y + 1, zc), (2, dia + 1.5, dia + 1.5), C["metal_d"], "Metal", shape="cyl")
    if not broken:
        part(m, "Glass", vcyl(x, y + 2 + h / 2, zc), (h, dia, dia), C["glass"], "Glass", transp=0.55, shape="cyl")
        part(m, "Fluid", vcyl(x, y + 2 + h * 0.45, zc), (h * 0.85, dia - 1.2, dia - 1.2), C["fluid"], "Neon",
             transp=0.5, shape="cyl", collide=False)
        part(m, "Cap", vcyl(x, y + 2.75 + h, zc), (1.5, dia + 1, dia + 1), C["metal"], "Metal", shape="cyl")
        pipe(m, "FeedPipe", (x, y + 3.5 + h, zc), (x, y + 3.5 + h + 6, zc), 1.2, C["metal_d"])
    else:
        part(m, "Shard", P(x + dia * 0.32, y + 3.6, zc) * A(0, 20, 8), (0.3, 3.2, 2.6), C["glass"], "Glass",
             transp=0.5, collide=False)
        part(m, "Shard", P(x - dia * 0.3, y + 3.0, zc + 1) * A(0, -40, -6), (0.3, 2.2, 2.0), C["glass"], "Glass",
             transp=0.5, collide=False)
        part(m, "Cap_Hanging", vcyl(x, y + 2.75 + h, zc) * A(8, 0, 0), (1.5, dia + 1, dia + 1), C["metal"], "Metal",
             shape="cyl", collide=False)
        part(z.dt, N(f"{z.tag}_Spill"), P(x + 2.5, y + 0.04, zc + 1) * A(0, 0, 90), (0.06, dia * 1.5, dia * 1.2),
             C["fluid"], "SmoothPlastic", collide=False, shape="cyl", shadow=False)
    return m


def railing(parent, x0, x1, y, z0, z1, h=3.2):
    """Simple safety railing: top bar + posts (collidable bar so players don't walk off)."""
    m = model(parent, N("Railing"))
    bx(m, "Rail", x0, x1, y + h - 0.35, y + h, z0, z1, C["hazard"], "Metal")
    bx(m, "Mid", x0, x1, y + 1.4, y + 1.7, z0, z1, C["metal_d"], "Metal", collide=False)
    bx(m, "Kick", x0, x1, y, y + 1.4, z0, z1, C["metal_d"], "Metal")
    return m
