"""Huss City layout: compact hub (spawn + rebirth courts) and a long sky corridor of themed worlds.

Ground y = 0, north = -Z. Hub occupies x/z -70..70; the corridor starts at the hub's north gate (z = -70)
and runs north. Court names / multipliers are placeholders: rename them in WORLDS / REBIRTH_COURTS.
"""
import random
from rbx import P, A, Y
from kit import (C, N, model, part, bx, vcyl, sign, glow, chevron, facade, streetlamp, bench, planter, tree, court,
                 hazard_strip, invisible, railing, dk, Zone)

# ------------------------------------------------------------------ editable content
REBIRTH_COURTS = [  # (label on the banner, court surface colour)
    ("FREE", (150, 96, 52)),
    ("3 REBIRTHS", (56, 132, 210)),
    ("5 REBIRTHS", (54, 64, 150)),
    ("10 REBIRTHS", (120, 60, 40)),
    ("20 REBIRTHS", (70, 50, 140)),
    ("50 REBIRTHS", (40, 40, 70)),
]

COURTS_PER_WORLD = 4

# key, sign text, floor, path, island base, court surface, court key, sign fg, sign bg, decor kind
WORLDS = [
    ("World01_CloverMeadow", "CLOVER MEADOW", ((96, 186, 74), "Grass"), ((214, 196, 150), "Sand"),
     ((120, 88, 60), "Ground"), (60, 140, 70), (240, 200, 60), (255, 255, 255), (60, 150, 60), "meadow"),
    ("World02_SunscorchDunes", "SUNSCORCH DUNES", ((236, 206, 140), "Sand"), ((210, 170, 110), "Sandstone"),
     ((190, 140, 90), "Sandstone"), (200, 120, 60), (250, 220, 150), (90, 50, 20), (250, 200, 90), "desert"),
    ("World03_VinewoodJungle", "VINEWOOD JUNGLE", ((52, 132, 56), "Grass"), ((120, 90, 60), "Mud"),
     ((84, 64, 44), "Ground"), (40, 100, 60), (230, 150, 40), (255, 240, 120), (30, 80, 40), "jungle"),
    ("World04_FrostbitePeaks", "FROSTBITE PEAKS", ((236, 244, 255), "Snow"), ((170, 210, 240), "Ice"),
     ((150, 170, 200), "Glacier"), (90, 150, 220), (240, 250, 255), (40, 80, 160), (220, 240, 255), "snow"),
    ("World05_MagmaRift", "MAGMA RIFT", ((60, 44, 44), "Basalt"), ((90, 60, 50), "Slate"),
     ((50, 30, 30), "Basalt"), (110, 40, 30), (255, 140, 40), (255, 220, 120), (120, 30, 20), "volcano"),
    ("World06_CoralReef", "CORAL REEF", ((246, 214, 190), "Sand"), ((110, 200, 230), "SmoothPlastic"),
     ((90, 150, 200), "Rock"), (40, 150, 200), (255, 130, 150), (255, 255, 255), (30, 120, 190), "reef"),
    ("World07_CandyKingdom", "CANDY KINGDOM", ((255, 190, 220), "SmoothPlastic"), ((255, 250, 250), "SmoothPlastic"),
     ((200, 120, 170), "SmoothPlastic"), (240, 120, 180), (130, 220, 255), (255, 255, 255), (230, 80, 160), "candy"),
    ("World08_NeonMetro", "NEON METRO", ((36, 36, 52), "Asphalt"), ((60, 60, 84), "DiamondPlate"),
     ((30, 30, 44), "Metal"), (30, 30, 60), (0, 255, 200), (0, 255, 220), (20, 20, 40), "neon"),
    ("World09_CrystalCaverns", "CRYSTAL CAVERNS", ((90, 80, 120), "Slate"), ((140, 120, 180), "Marble"),
     ((60, 50, 90), "Slate"), (80, 60, 140), (120, 255, 240), (200, 160, 255), (50, 30, 90), "crystal"),
    ("World10_CosmicVoid", "COSMIC VOID", ((28, 20, 48), "SmoothPlastic"), ((70, 50, 120), "Neon"),
     ((20, 14, 34), "SmoothPlastic"), (40, 20, 80), (255, 220, 80), (255, 230, 120), (30, 10, 60), "cosmic"),
]

HUB_HALF = 70
ISLAND_HALF = 50       # world island spans x -50..50
WORLD_LEN = 170
BRIDGE_LEN = 24
ROAD_HALF = 16         # gates / bridges span x -16..16
WALL_H = 80


# ------------------------------------------------------------------ small shape helpers
def _cyl(m, name, x, y0, zc, h, d, col, mat="SmoothPlastic", collide=True, **kw):
    return part(m, name, vcyl(x, y0 + h / 2, zc), (h, d, d), col, mat, shape="cyl", collide=collide, **kw)


def _ball(m, name, x, y, zc, d, col, mat="SmoothPlastic", collide=True, **kw):
    return part(m, name, P(x, y, zc), (d, d, d), col, mat, shape="ball", collide=collide, **kw)


def _box(m, name, x, y0, zc, sx, sy, sz, col, mat="SmoothPlastic", yaw=0.0, tilt=(0.0, 0.0), collide=True, **kw):
    return part(m, name, P(x, y0 + sy / 2, zc) * Y(yaw) * A(tilt[0], 0, tilt[1]), (sx, sy, sz), col, mat,
                collide=collide, **kw)


R = random.uniform


# ------------------------------------------------------------------ themed decor (one prop each)
def d_meadow(z, x, zc):
    k = random.random()
    if k < 0.5:
        tree(z, x, 0, zc, s=R(0.9, 1.25))
    elif k < 0.8:
        m = model(z.pr, N(f"{z.tag}_Flowers"))
        for _ in range(5):
            fx, fz = x + R(-2.5, 2.5), zc + R(-2.5, 2.5)
            _cyl(m, "Stem", fx, 0, fz, 1.6, 0.25, (60, 150, 60), collide=False)
            _ball(m, "Bloom", fx, 1.8, fz, 0.9, random.choice([(255, 90, 120), (255, 220, 60), (250, 250, 250),
                                                               (170, 110, 255)]), collide=False)
    else:
        _box(z.pr, N(f"{z.tag}_Rock"), x, 0, zc, R(3, 6), R(2, 4), R(3, 6), (150, 150, 156), "Slate", yaw=R(0, 90))


def d_desert(z, x, zc):
    k = random.random()
    if k < 0.5:
        m = model(z.pr, N(f"{z.tag}_Cactus"))
        h = R(7, 11)
        _cyl(m, "Trunk", x, 0, zc, h, 2.0, (70, 150, 70), "Grass")
        for sg in (-1, 1):
            ay = R(3, h - 3)
            _box(m, "ArmOut", x + sg * 1.8, ay, zc, 2.2, 1.2, 1.2, (70, 150, 70), "Grass", collide=False)
            _cyl(m, "ArmUp", x + sg * 2.6, ay, zc, R(2.5, 4), 1.2, (70, 150, 70), "Grass", collide=False)
    elif k < 0.75:
        m = model(z.pr, N(f"{z.tag}_Pyramid"))
        s = R(10, 16)
        for i in range(4):
            w = s * (1 - i * 0.24)
            _box(m, "Step", x, i * s * 0.2, zc, w, s * 0.2, w, (226, 190, 120), "Sandstone")
    else:
        _box(z.pr, N(f"{z.tag}_DuneRock"), x, 0, zc, R(4, 7), R(2, 4), R(4, 7), (200, 150, 100), "Sandstone",
             yaw=R(0, 90))


def d_jungle(z, x, zc):
    k = random.random()
    if k < 0.55:
        tree(z, x, 0, zc, s=R(1.3, 1.7))
    elif k < 0.85:
        m = model(z.pr, N(f"{z.tag}_Bush"))
        for _ in range(3):
            _ball(m, "Leaves", x + R(-2, 2), R(1.5, 2.5), zc + R(-2, 2), R(3, 4.5), (40, 120, 50), collide=False,
                  shadow=True)
    else:
        m = model(z.pr, N(f"{z.tag}_Totem"))
        for i in range(3):
            _box(m, "Block", x, i * 3, zc, 3, 3, 3, [(150, 100, 60), (200, 80, 50), (60, 140, 120)][i], "Wood")
        _box(m, "Eyes", x, 6.8, zc - 1.55, 2, 0.6, 0.1, (255, 230, 80), "Neon", collide=False)


def d_snow(z, x, zc):
    k = random.random()
    if k < 0.5:
        m = model(z.pr, N(f"{z.tag}_Pine"))
        s = R(0.9, 1.3)
        _cyl(m, "Trunk", x, 0, zc, 3 * s, 1.2 * s, (100, 70, 45), "Wood")
        for i, w in enumerate((7, 5.4, 3.8, 2.2)):
            _box(m, "Tier", x, (2.5 + i * 2.2) * s, zc, w * s, 2.4 * s, w * s, (40, 110, 70), "Grass", yaw=45 * i,
                 collide=(i == 0))
            _box(m, "Snow", x, (4.6 + i * 2.2) * s, zc, w * 0.7 * s, 0.4 * s, w * 0.7 * s, (250, 252, 255), "Snow",
                 yaw=45 * i, collide=False)
    elif k < 0.75:
        m = model(z.pr, N(f"{z.tag}_Snowman"))
        _ball(m, "Base", x, 2, zc, 4, (250, 252, 255), "Snow")
        _ball(m, "Body", x, 4.8, zc, 3, (250, 252, 255), "Snow")
        _ball(m, "Head", x, 7, zc, 2.1, (250, 252, 255), "Snow")
        _box(m, "Nose", x, 6.9, zc - 1.4, 0.4, 0.4, 1.2, (255, 140, 40), collide=False)
    else:
        m = model(z.pr, N(f"{z.tag}_IceSpikes"))
        for _ in range(3):
            _box(m, "Spike", x + R(-2, 2), 0, zc + R(-2, 2), 1.6, R(5, 9), 1.6, (170, 220, 255), "Ice",
                 tilt=(R(-15, 15), R(-15, 15)), transp=0.2)


def d_volcano(z, x, zc):
    k = random.random()
    if k < 0.35:
        part(z.dt, N(f"{z.tag}_LavaPool"), P(x, 0.05, zc) * A(0, 0, 90), (0.1, R(6, 10), R(6, 10)),
             (255, 110, 30), "Neon", shape="cyl", collide=False, shadow=False)
    elif k < 0.7:
        m = model(z.pr, N(f"{z.tag}_MiniVolcano"))
        for i, d in enumerate((12, 9, 6)):
            _cyl(m, "Cone", x, i * 3, zc, 3, d, (70, 50, 48), "Basalt")
        _cyl(m, "Crater", x, 9, zc, 0.3, 4, (255, 120, 30), "Neon", collide=False)
    else:
        m = model(z.pr, N(f"{z.tag}_BasaltColumns"))
        for _ in range(4):
            _cyl(m, "Column", x + R(-2.5, 2.5), 0, zc + R(-2.5, 2.5), R(3, 8), R(1.5, 2.5), (60, 48, 48), "Basalt")


def d_reef(z, x, zc):
    k = random.random()
    if k < 0.5:
        m = model(z.pr, N(f"{z.tag}_Coral"))
        col = random.choice([(255, 110, 130), (255, 170, 60), (180, 100, 255), (80, 220, 200)])
        for _ in range(5):
            _box(m, "Branch", x + R(-1.5, 1.5), 0, zc + R(-1.5, 1.5), 0.9, R(3, 7), 0.9, col,
                 tilt=(R(-25, 25), R(-25, 25)), collide=False)
        _ball(m, "Core", x, 0.8, zc, 2.4, col)
    elif k < 0.75:
        m = model(z.pr, N(f"{z.tag}_Shell"))
        _ball(m, "Shell", x, 1.2, zc, 3.2, (255, 200, 210), "Marble")
        _ball(m, "Pearl", x, 2.6, zc, 1.0, (250, 250, 250), "Glass", collide=False, refl=0.4)
    else:
        m = model(z.pr, N(f"{z.tag}_Kelp"))
        for _ in range(4):
            _cyl(m, "Strand", x + R(-1.5, 1.5), 0, zc + R(-1.5, 1.5), R(6, 11), 0.5, (40, 160, 90), collide=False)


def d_candy(z, x, zc):
    k = random.random()
    if k < 0.4:
        m = model(z.pr, N(f"{z.tag}_Lollipop"))
        h = R(7, 10)
        _cyl(m, "Stick", x, 0, zc, h, 0.6, (250, 250, 250))
        part(m, "Candy", P(x, h + 2, zc) * A(90, 0, 0) * A(0, 0, 90), (0.8, 5, 5),
             random.choice([(255, 80, 140), (120, 200, 255), (255, 220, 70), (160, 110, 255)]), "SmoothPlastic",
             shape="cyl", collide=False)
    elif k < 0.7:
        m = model(z.pr, N(f"{z.tag}_CandyCane"))
        for i in range(5):
            _cyl(m, "Stripe", x, i * 1.6, zc, 1.6, 1.2, (230, 40, 50) if i % 2 == 0 else (250, 250, 250))
        _box(m, "Hook", x + 1, 8, zc, 2.8, 1.2, 1.2, (230, 40, 50), collide=False)
    else:
        m = model(z.pr, N(f"{z.tag}_Gumdrops"))
        for _ in range(4):
            _ball(m, "Gumdrop", x + R(-2, 2), 0.8, zc + R(-2, 2), R(1.6, 2.6),
                  random.choice([(255, 90, 90), (90, 220, 120), (255, 200, 60), (150, 120, 255)]))


def d_neon(z, x, zc):
    k = random.random()
    col = random.choice([(0, 255, 220), (255, 60, 200), (120, 120, 255), (255, 230, 60)])
    if k < 0.5:
        m = model(z.pr, N(f"{z.tag}_NeonTower"))
        h = R(14, 30)
        _box(m, "Mass", x, 0, zc, 5, h, 5, (30, 30, 46), "Metal")
        for yy in range(3, int(h) - 1, 4):
            _box(m, "Strip", x, yy, zc, 5.2, 0.4, 5.2, col, "Neon", collide=False, shadow=False)
    elif k < 0.8:
        m = model(z.pr, N(f"{z.tag}_NeonArch"))
        for sg in (-1, 1):
            _box(m, "Leg", x + sg * 3, 0, zc, 0.6, 8, 0.6, col, "Neon", collide=False, shadow=False)
        _box(m, "Top", x, 8, zc, 6.6, 0.6, 0.6, col, "Neon", collide=False, shadow=False)
    else:
        m = model(z.pr, N(f"{z.tag}_Billboard"))
        _cyl(m, "Pole", x, 0, zc, 8, 0.6, (50, 50, 60), "Metal")
        _box(m, "Screen", x, 8, zc, 6, 3.5, 0.4, col, "Neon", collide=False, shadow=False)


def d_crystal(z, x, zc):
    m = model(z.pr, N(f"{z.tag}_Crystals"))
    col = random.choice([(120, 255, 240), (200, 120, 255), (255, 120, 220), (120, 180, 255)])
    for i in range(random.randint(3, 5)):
        _box(m, "Crystal", x + R(-2, 2), 0, zc + R(-2, 2), R(1.2, 2), R(4, 10), R(1.2, 2), col,
             "Glass" if i % 2 else "Neon", yaw=R(0, 90), tilt=(R(-20, 20), R(-20, 20)), collide=(i == 0),
             transp=0.15 if i % 2 else 0.0)


def d_cosmic(z, x, zc):
    k = random.random()
    if k < 0.45:
        m = model(z.pr, N(f"{z.tag}_Planet"))
        d = R(4, 7)
        y = R(8, 14)
        col = random.choice([(255, 140, 80), (120, 200, 255), (200, 120, 255), (120, 230, 140)])
        _ball(m, "Planet", x, y, zc, d, col, collide=False, shadow=True)
        part(m, "Ring", P(x, y, zc) * A(20, 0, 70), (0.2, d * 1.8, d * 1.8), (240, 230, 200), "Neon", shape="cyl",
             collide=False, transp=0.3, shadow=False)
    elif k < 0.75:
        m = model(z.pr, N(f"{z.tag}_Stars"))
        for _ in range(5):
            _ball(m, "Star", x + R(-3, 3), R(3, 12), zc + R(-3, 3), R(0.5, 1.2), (255, 245, 180), "Neon",
                  collide=False, shadow=False)
    else:
        _box(z.pr, N(f"{z.tag}_Meteor"), x, 0, zc, R(3, 6), R(3, 5), R(3, 6), (70, 60, 90), "CrackedLava",
             yaw=R(0, 90))


DECOR = {"meadow": d_meadow, "desert": d_desert, "jungle": d_jungle, "snow": d_snow, "volcano": d_volcano,
         "reef": d_reef, "candy": d_candy, "neon": d_neon, "crystal": d_crystal, "cosmic": d_cosmic}


def train_zone(m, cx, cz, L, Wd):
    """Invisible touch volume over a court - game scripts detect players standing on the court with it."""
    part(m, "TrainZone", P(cx, 3.2, cz), (L, 6, Wd), (255, 255, 255), "SmoothPlastic", collide=False, transp=1.0,
         touch=True, query=False, shadow=False)


# ------------------------------------------------------------------ HUB
def build_hub(z, spawn_folder, BND):
    S, D = z.st, z.dt
    H = HUB_HALF
    rect = (-H, H, -H, H)
    bx(S, "Hub_Floor", -H, H, -2, 0, -H, H, C["pave"], "Brick")
    bx(S, "Hub_IslandBase", -H + 6, H - 6, -18, -2, -H + 6, H - 6, (150, 150, 160), "Concrete")
    bx(S, "Hub_Plaza_Inlay", -40, 12, 0, 0.1, -50, 30, (206, 200, 226), "Slate")
    for (x0, x1, z0, z1) in [(-H, -ROAD_HALF - 3, -H, -62), (-H, -62, -62, 62), (-H, H, 62, H)]:
        bx(S, N("Hub_GrassBed"), x0, x1, 0, 0.6, z0, z1, C["grass"], "Grass")
    for (x, zz) in [(-65.5, -50), (-65.5, -15), (-65.5, 20), (-65.5, 50), (-50, 65.5), (-20, 65.5), (10, 65.5),
                    (40, 65.5), (-40, -65.5)]:
        tree(z, x, 0.6, zz, s=0.78)

    facade(z, "N", rect, 0, 10, [(-ROAD_HALF, ROAD_HALF, None)])
    facade(z, "S", rect, 0, 10)
    facade(z, "W", rect, 0, 10)
    facade(z, "E", rect, 0, 10)

    # --- rebirth courts: one column on the east side, long axis X, banners face the plaza (-X)
    L, Wd, cx = 36, 14, 40
    zs = [45 - i * 18 for i in range(len(REBIRTH_COURTS))]
    for (label, surf), cz in zip(REBIRTH_COURTS, zs):
        m = court(z, cx, 0, cz, L, Wd, surface=surf, key=dk(surf, 0.7))
        m.name = "RebirthCourt_" + label.replace(" ", "")
        train_zone(m, cx, cz, L, Wd)
        bx(m, "Curb", cx - L / 2 - 4, cx + L / 2 + 2, 0, 0.3, cz - Wd / 2 - 0.6, cz - Wd / 2, C["concrete_l"],
           "Concrete", collide=False)
        sign(z, "Banner", P(cx - L / 2 - 4.5, 6.5, cz) * Y(90), 12, 3, label, fg=(255, 255, 255), bg=dk(surf, 0.6),
             parent=m)
        for sz in (-4.5, 4.5):
            _cyl(m, "BannerPost", cx - L / 2 - 4.2, 0, cz + sz, 8, 0.5, C["metal_d"], "Metal")

    # --- spawns: 8 pads, south-west of the plaza
    from kit import SPAWNS
    i = 0
    for zz in (40, 52):
        for x in (-46, -34, -22, -10):
            i += 1
            nm = f"SpawnLocation_{i:02d}"
            p = part(spawn_folder, nm, P(x, 0.2, zz), (6, 0.4, 6), (62, 132, 222), "SmoothPlastic",
                     cls="SpawnLocation", touch=True)
            p.set("bool", "Neutral", True)
            p.set("bool", "AllowTeamChangeOnTouch", False)
            p.set("bool", "Enabled", True)
            p.set("int", "Duration", 0)
            SPAWNS.append((nm, (x, 0.4, zz)))

    # --- dressing on the west half
    for (x, zz, yw) in [(-56, 10, -90), (-56, -20, -90), (-56, -45, -90)]:
        bench(z, x, zz, yw)
    for (x, zz) in [(-48, -10), (-48, -35)]:
        planter(z, x, zz, tree=False)
    for (x, zz) in [(-66, -40), (-66, 0), (-66, 40)]:
        streetlamp(z, x, zz, -90, y=0.6)

    # --- north gate to the corridor
    g = model(S, "Hub_WorldsGate")
    for sg in (-1, 1):
        bx(g, "Pillar", sg * ROAD_HALF, sg * (ROAD_HALF + 3), 0, 26, -H, -H + 3, (62, 132, 222), "SmoothPlastic")
        glow(z, N("Hub_GateGlow"), P(sg * (ROAD_HALF - 0.2), 12, -H + 3.3), (0.4, 24, 0.4), C["amber"])
    bx(g, "Header", -ROAD_HALF, ROAD_HALF, 22, 26, -H, -H + 3, (62, 132, 222), "SmoothPlastic")
    sign(z, "Hub_Sign_HussCity", P(0, 24, -H + 3.2) * Y(180), 30, 3.6, "HUSS CITY", fg=(255, 255, 255),
         bg=(242, 122, 42), parent=g)
    sign(z, "Hub_Sign_Worlds", P(0, 18.5, -H + 3.2) * Y(180), 22, 2.6, "WORLDS  >>", fg=(255, 220, 60),
         bg=(40, 70, 150), parent=g)
    for zz in (24, 12, 0, -12, -24, -36, -48, -60):
        chevron(z, -14, 0.1, zz, 0, col=(255, 210, 40))
    hazard_strip(D, "Hub_GateLine", -ROAD_HALF, ROAD_HALF, -H + 0.5, -H + 1.5, 0.0)

    # --- boundaries (gate opening only)
    for (x0, x1, z0, z1) in [(-H - 1, H + 1, H, H + 1), (-H - 1, -H, -H, H), (H, H + 1, -H, H),
                             (-H - 1, -ROAD_HALF, -H - 1, -H), (ROAD_HALF, H + 1, -H - 1, -H)]:
        invisible(BND, N("Boundary_Hub"), x0, x1, -4, WALL_H, z0, z1)


# ------------------------------------------------------------------ CORRIDOR
def _gate(z, idx, title, z1, fg, bg):
    g = model(z.st, f"{z.tag}_Gate")
    for sg in (-1, 1):
        bx(g, "Pillar", sg * ROAD_HALF, sg * (ROAD_HALF + 2.5), 0, 22, z1 - 2, z1 + 1, bg, "SmoothPlastic")
    bx(g, "Header", -ROAD_HALF - 2.5, ROAD_HALF + 2.5, 18, 22, z1 - 2, z1 + 1, bg, "SmoothPlastic")
    sign(z, f"{z.tag}_Sign_Name", P(0, 15.5, z1 + 1.2) * Y(180), 26, 3.4, title, fg=fg, bg=dk(bg, 0.8), parent=g)
    sign(z, f"{z.tag}_Sign_Number", P(0, 20, z1 + 1.2) * Y(180), 12, 2.2, f"WORLD {idx}", fg=(255, 255, 255),
         bg=dk(bg, 0.6), parent=g)


def build_world(z, idx, spec, z1, BND, last):
    _, title, floor, path, base, surf, key, fg, bg, kind = spec
    S = z.st
    z0 = z1 - WORLD_LEN
    W = ISLAND_HALF
    bx(S, f"{z.tag}_Floor", -W, W, -2, 0, z0, z1, floor[0], floor[1])
    bx(S, f"{z.tag}_IslandBase", -W + 4, W - 4, -16, -2, z0 + 4, z1 - 4, base[0], base[1])
    bx(S, f"{z.tag}_IslandRoot", -W + 16, W - 16, -30, -16, z0 + 20, z1 - 20, dk(base[0], 0.8), base[1])
    bx(S, f"{z.tag}_Path", -10, 10, 0, 0.1, z0, z1, path[0], path[1], collide=False)
    _gate(z, idx, title, z1, fg, bg)

    # training courts: alternating sides of the path, names are placeholders
    L, Wd = 30, 18
    slots = [(-30, z1 - 45), (30, z1 - 45), (-30, z1 - 120), (30, z1 - 120)][:COURTS_PER_WORLD]
    for k, (cx, cz) in enumerate(slots, 1):
        m = court(z, cx, 0, cz, L, Wd, surface=surf, key=key)
        m.name = f"{z.tag}_TrainingCourt_{k}"
        train_zone(m, cx, cz, L, Wd)
        face = Y(-90) if cx < 0 else Y(90)  # banner faces the path
        bx_x = cx + (L / 2 + 3.5 if cx < 0 else -(L / 2 + 3.5))
        sign(z, "Banner", P(bx_x, 6.5, cz) * face, 12, 2.6, f"COURT {k}", fg=fg, bg=dk(bg, 0.8), parent=m)
        for sz in (-4.5, 4.5):
            _cyl(m, "BannerPost", bx_x + (0.3 if cx < 0 else -0.3), 0, cz + sz, 8, 0.5, C["metal_d"], "Metal")

    # decor in the free bands between courts (path x -10..10 stays clear)
    deco = DECOR[kind]
    for (za, zb, n) in [(z1 - 30, z1 - 8, 4), (z1 - 103, z1 - 60, 6), (z0 + 8, z1 - 136, 6)]:
        for _ in range(n):
            deco(z, random.choice((-1, 1)) * R(16, 44), R(za, zb))
    for zz in (z1 - 20, z1 - 82, z0 + 20):
        for sg in (-1, 1):
            deco(z, sg * 46, zz)

    # sky decor floating beside the island (unreachable, purely visual)
    for _ in range(4):
        sg = random.choice((-1, 1))
        x, zz, y = sg * R(66, 90), R(z0 + 10, z1 - 10), R(-10, 20)
        bx(z.pr, N(f"{z.tag}_SkyIsland"), x - 8, x + 8, y - 6, y, zz - 8, zz + 8, base[0], base[1], collide=False)
        bx(z.pr, N(f"{z.tag}_SkyIslandTop"), x - 8, x + 8, y, y + 0.6, zz - 8, zz + 8, floor[0], floor[1],
           collide=False)

    # boundaries: island sides + ends (openings for the road)
    invisible(BND, N(f"Boundary_{z.tag}"), -W - 1, -W, -4, WALL_H, z0, z1)
    invisible(BND, N(f"Boundary_{z.tag}"), W, W + 1, -4, WALL_H, z0, z1)
    for (x0, x1) in [(-W - 1, -ROAD_HALF), (ROAD_HALF, W + 1)]:
        invisible(BND, N(f"Boundary_{z.tag}"), x0, x1, -4, WALL_H, z1, z1 + 1)
        if not last:
            invisible(BND, N(f"Boundary_{z.tag}"), x0, x1, -4, WALL_H, z0 - 1, z0)
    if last:
        invisible(BND, N(f"Boundary_{z.tag}"), -W - 1, W + 1, -4, WALL_H, z0 - 1, z0)
        sign(z, f"{z.tag}_Sign_End", P(0, 8, z0 + 0.4) * Y(180), 24, 3, "MORE WORLDS SOON", fg=fg, bg=dk(bg, 0.8))
    return z0


def bridge(z, za, zb, BND, col, mat, name):
    """Road from z=za (south) to z=zb (north, zb < za)."""
    bx(z.st, name, -ROAD_HALF, ROAD_HALF, -2, 0, zb, za, col, mat)
    bx(z.st, name + "_Under", -ROAD_HALF + 3, ROAD_HALF - 3, -8, -2, zb, za, dk(col, 0.7), mat)
    railing(z.st, -ROAD_HALF, -ROAD_HALF + 0.6, 0, zb, za)
    railing(z.st, ROAD_HALF - 0.6, ROAD_HALF, 0, zb, za)
    invisible(BND, N("Boundary_Bridge"), -ROAD_HALF - 1, -ROAD_HALF, -4, WALL_H, zb, za)
    invisible(BND, N("Boundary_Bridge"), ROAD_HALF, ROAD_HALF + 1, -4, WALL_H, zb, za)


def build_corridor(mapf, lightf, npcf, BND):
    z1 = -HUB_HALF - BRIDGE_LEN
    zones = []
    for i, spec in enumerate(WORLDS):
        z = Zone(spec[0], spec[0].split("_")[0], mapf, lightf, npcf)
        za = -HUB_HALF if i == 0 else z1 + BRIDGE_LEN
        bridge(z, za, z1, BND, (180, 180, 196), "Concrete", f"{z.tag}_Bridge")
        z0 = build_world(z, i + 1, spec, z1, BND, last=(i == len(WORLDS) - 1))
        z1 = z0 - BRIDGE_LEN
        zones.append(z)
    return zones
