"""Walkability QA: rasterises every collidable part onto a 1-stud grid, finds standable surfaces,
flood-fills from the SpawnLocations and checks markers / spawns. Also renders a top-down PNG."""
import math
import struct
import zlib
from collections import deque

INF = 0.8          # character radius inflation for obstacles
CLEAR = 5.0        # head room needed to stand
STEP_JUMP = 2.6    # step-up allowed with a normal jump
STEP_WALK = 1.1    # step-up allowed without jumping
XMIN, XMAX, ZMIN, ZMAX = -80, 380, -450, 310
W, H = XMAX - XMIN, ZMAX - ZMIN


def _point_in(cf, size, p, pad=0.0):
    R, c = cf.R, cf.p
    d = (p[0] - c[0], p[1] - c[1], p[2] - c[2])
    for k in range(3):
        l = R[0][k] * d[0] + R[1][k] * d[1] + R[2][k] * d[2]
        if abs(l) > size[k] / 2 + pad:
            return False
    return True


def rasterise(colliders):
    cells = [None] * (W * H)
    for cf, size, name, _ in colliders:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        R, c = cf.R, cf.p
        ex = abs(R[0][0]) * (hx + INF) + abs(R[0][1]) * hy + abs(R[0][2]) * (hz + INF)
        ez = abs(R[2][0]) * (hx + INF) + abs(R[2][1]) * hy + abs(R[2][2]) * (hz + INF)
        i0 = max(0, int(math.floor(c[0] - ex - XMIN)))
        i1 = min(W - 1, int(math.floor(c[0] + ex - XMIN)))
        j0 = max(0, int(math.floor(c[2] - ez - ZMIN)))
        j1 = min(H - 1, int(math.floor(c[2] + ez - ZMIN)))
        if i0 > i1 or j0 > j1:
            continue
        yaw_only = abs(R[1][1]) > 0.99999
        hxi, hzi = hx + INF, hz + INF
        for i in range(i0, i1 + 1):
            dx = XMIN + i + 0.5 - c[0]
            for j in range(j0, j1 + 1):
                dz = ZMIN + j + 0.5 - c[2]
                if yaw_only:
                    if abs(R[0][0] * dx + R[2][0] * dz) > hxi or abs(R[0][2] * dx + R[2][2] * dz) > hzi:
                        continue
                    iv = (c[1] - hy, c[1] + hy)
                else:
                    tmin, tmax, ok = -1e9, 1e9, True
                    for k, hk in ((0, hxi), (1, hy), (2, hzi)):
                        o = R[0][k] * dx - R[1][k] * c[1] + R[2][k] * dz
                        dk = R[1][k]
                        if abs(dk) < 1e-9:
                            if abs(o) > hk:
                                ok = False
                                break
                        else:
                            t1, t2 = (-hk - o) / dk, (hk - o) / dk
                            if t1 > t2:
                                t1, t2 = t2, t1
                            if t1 > tmin: tmin = t1
                            if t2 < tmax: tmax = t2
                            if tmin > tmax:
                                ok = False
                                break
                    if not ok:
                        continue
                    iv = (tmin, tmax)
                idx = j * W + i
                L = cells[idx]
                if L is None:
                    cells[idx] = [iv]
                else:
                    L.append(iv)
    surf = [None] * (W * H)
    for idx, L in enumerate(cells):
        if L is None:
            continue
        L.sort()
        M = []
        for a, b in L:
            if M and a <= M[-1][1] + 0.05:
                if b > M[-1][1]:
                    M[-1][1] = b
            else:
                M.append([a, b])
        cells[idx] = M
        tops = []
        for k, (a, b) in enumerate(M):
            nxt = M[k + 1][0] if k + 1 < len(M) else 1e9
            if nxt - b >= CLEAR:
                tops.append(b)
        surf[idx] = tops
    return cells, surf


def cell_of(x, z):
    i, j = int(math.floor(x - XMIN)), int(math.floor(z - ZMIN))
    if 0 <= i < W and 0 <= j < H:
        return j * W + i
    return None


def flood(cells, surf, seeds, step, parents=None):
    seen = set(seeds)
    dq = deque(seeds)
    while dq:
        idx, t = dq.popleft()
        i, j = idx % W, idx // W
        for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if not (0 <= ni < W and 0 <= nj < H):
                continue
            n = nj * W + ni
            tops = surf[n]
            if not tops:
                continue
            # land on the highest solid at or below step height; it must itself be standable
            cand = None
            for a, b in cells[n]:
                if b <= t + step + 1e-6 and (cand is None or b > cand):
                    cand = b
            if cand is None or cand not in tops:
                continue
            base = max(t, cand)
            blocked = False
            for a, b in cells[n]:
                if b > t + step + 1e-6 and a < base + CLEAR:
                    blocked = True
                    break
            if blocked:
                continue
            key = (n, cand)
            if key not in seen:
                seen.add(key)
                dq.append(key)
                if parents is not None:
                    parents[key] = (idx, t)
    return seen


def find_node(surf, x, y, z, tol=0.8):
    idx = cell_of(x, z)
    if idx is None or not surf[idx]:
        return None
    best = None
    for t in surf[idx]:
        if abs(t - y) <= tol and (best is None or abs(t - y) < abs(best - y)):
            best = t
    return None if best is None else (idx, best)


def write_png(path, w, h, px, scale=2):
    rows = []
    for j in range(h):
        row = bytearray()
        for i in range(w):
            row += px[j * w + i] * scale
        rows.append(bytes(row))
    raw = b"".join(b"\x00" + r for r in rows for _ in range(scale))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w * scale, h * scale, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def run(colliders, markers, spawns, png_path, md_path):
    cells, surf = rasterise(colliders)
    seeds = []
    problems = []
    for name, (x, y, z) in spawns:
        n = find_node(surf, x, y, z)
        if n is None:
            problems.append(f"SPAWN {name}: no standable surface")
        else:
            seeds.append(n)
        # clearance: nothing solid in a 7x7x7 box above the pad (other spawns excluded)
        hit = None
        for cf, size, cname, is_spawn in colliders:
            if is_spawn:
                continue
            if abs(cf.p[0] - x) > 60 or abs(cf.p[2] - z) > 60:
                continue
            for dx in (-3, -1.5, 0, 1.5, 3):
                for dz in (-3, -1.5, 0, 1.5, 3):
                    for dy in (1, 3, 5, 7):
                        if _point_in(cf, size, (x + dx, y + dy, z + dz)):
                            hit = cname
                            break
                    if hit: break
                if hit: break
            if hit:
                break
        if hit:
            problems.append(f"SPAWN {name}: obstructed by {hit}")

    reach_j = flood(cells, surf, seeds, STEP_JUMP)
    parents = {}
    reach_w = flood(cells, surf, seeds, STEP_WALK, parents)
    reached_cells = {}
    for idx, t in reach_j:
        if idx not in reached_cells or t > reached_cells[idx]:
            reached_cells[idx] = t
    walk_cells = {idx for idx, _ in reach_w}

    lines = ["# Huss City - spawn & marker positions", "",
             "Coordinates are studs (X, Y = floor top the marker sits on, Z). North = -Z.", "",
             "| Name | Zone folder | Kind | X | Y | Z | Reachable |", "|---|---|---|---|---|---|---|"]
    for name, (x, y, z) in spawns:
        lines.append(f"| {name} | SpawnLocations | Player spawn | {x:g} | {y:g} | {z:g} | yes |")
    by_zone = {}
    for zone, name, kind, (x, y, z) in markers:
        by_zone.setdefault(zone, []).append(kind)
        n = find_node(surf, x, y, z)
        status = "yes"
        if n is None:
            problems.append(f"MARKER {name}: no standable surface at y={y} (tops={surf[cell_of(x, z)]})")
            status = "NO SURFACE"
        elif n not in reach_j:
            problems.append(f"MARKER {name}: unreachable")
            status = "UNREACHABLE"
        elif n[0] not in walk_cells:
            status = "jump needed"
        for cf, size, cname, _ in colliders:
            if abs(cf.p[0] - x) > 80 or abs(cf.p[2] - z) > 80:
                continue
            if any(_point_in(cf, size, (x, y + dy, z)) for dy in (0.6, 2.5, 4.5)):
                problems.append(f"MARKER {name}: inside collider {cname}")
                status = "INSIDE " + cname
                break
        lines.append(f"| {name} | NPCSpawnMarkers/{zone} | {kind} | {x:g} | {y:g} | {z:g} | {status} |")

    boss = [m for m in markers if m[2] == "Boss"]
    boss_walk = False
    if boss:
        bn = find_node(surf, *boss[0][3])
        boss_walk = bn is not None and bn in reach_w
        if not boss_walk:
            problems.append("PATH: boss arena not reachable from hub without jumping")
        else:
            path, node = [], bn
            while node in parents:
                path.append(node)
                node = parents[node]
            path.reverse()
            pts = [(XMIN + n % W + 0.5, round(t, 1), ZMIN + n // W + 0.5) for n, t in path[::45]]
            print(f"QA: shortest walk-only route spawn->boss = {len(path)} studs; waypoints:")
            print("    " + " ".join(f"({x:.0f},{y:g},{z:.0f})" for x, y, z in pts))

    # render
    px = [b"\x0a\x0a\x0c"] * (W * H)
    for idx in range(W * H):
        if surf[idx] is None:
            continue
        if idx in reached_cells:
            t = reached_cells[idx]
            v = max(0.0, min(1.0, (t + 26) / 40.0))
            if t < -8:
                col = (40 + int(60 * v), 90 + int(90 * v), 150 + int(80 * v))
            else:
                col = (60 + int(120 * v), 150 + int(90 * v), 60 + int(50 * v))
            if idx not in walk_cells:
                col = (220, 170, 60)
            px[idx] = bytes(col)
        elif surf[idx]:
            px[idx] = b"\x46\x28\x28"
        else:
            px[idx] = b"\x5a\x5a\x5a"
    kc = {"Enemy": b"\xff\x30\x30", "MiniBoss": b"\xd0\x40\xff", "Boss": b"\xff\xe0\x20", "NPC": b"\x40\xe0\xff"}
    pts = [(x, z, kc[k]) for _, _, k, (x, y, z) in markers] + [(x, z, b"\xff\xff\xff") for _, (x, y, z) in spawns]
    for x, z, c in pts:
        for di in range(-2, 3):
            for dj in range(-2, 3):
                idx = cell_of(x + di, z + dj)
                if idx is not None:
                    px[idx] = c
    write_png(png_path, W, H, px)

    lines += ["", "## Counts per zone", ""]
    for zone, kinds in by_zone.items():
        summary = ", ".join(f"{k}: {kinds.count(k)}" for k in ("NPC", "Enemy", "MiniBoss", "Boss") if kinds.count(k))
        lines.append(f"- **{zone}** - {summary}")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"QA: reachable cells (jump)={len(reached_cells)}  (walk-only)={len(walk_cells)}  "
          f"boss reachable without jumping={boss_walk}")
    if problems:
        print(f"QA: {len(problems)} problem(s):")
        for p in problems:
            print("  - " + p)
    else:
        print("QA: all spawns clear, all markers reachable, no markers inside geometry")
    return not problems
