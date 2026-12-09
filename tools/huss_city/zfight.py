"""Find z-fighting: two visible axis-aligned parts with coplanar, same-facing, overlapping faces."""
from collections import defaultdict

EPS = 0.004
CELL = 16.0


def _aabb(cf, size):
    R = cf.R
    for i in range(3):
        for j in range(3):
            v = abs(R[i][j])
            if 1e-4 < v < 0.9999:
                return None          # rotated -> skip
    h = [abs(R[i][0]) * size[0] / 2 + abs(R[i][1]) * size[1] / 2 + abs(R[i][2]) * size[2] / 2 for i in range(3)]
    return [cf.p[i] - h[i] for i in range(3)], [cf.p[i] + h[i] for i in range(3)]


def _covered(boxes, grid, p):
    for idx in grid.get((int(p[0] // CELL), int(p[2] // CELL)), ()):
        lo, hi = boxes[idx][0], boxes[idx][1]
        if lo[0] < p[0] < hi[0] and lo[1] < p[1] < hi[1] and lo[2] < p[2] < hi[2]:
            return True
    return False


def find(visible, min_area=0.05):
    boxes = []
    for cf, size, name, col, mat, parent in visible:
        bb = _aabb(cf, size)
        if bb:
            boxes.append((bb[0], bb[1], name, col, mat, parent))
    grid = defaultdict(list)
    for idx, (lo, hi, *_r) in enumerate(boxes):
        for gx in range(int(lo[0] // CELL), int(hi[0] // CELL) + 1):
            for gz in range(int(lo[2] // CELL), int(hi[2] // CELL) + 1):
                grid[(gx, gz)].append(idx)
    seen, hits = set(), []
    for cell in grid.values():
        for a_i in range(len(cell)):
            for b_i in range(a_i + 1, len(cell)):
                a, b = cell[a_i], cell[b_i]
                key = (a, b) if a < b else (b, a)
                if key in seen:
                    continue
                seen.add(key)
                A, B = boxes[a], boxes[b]
                for ax in range(3):
                    o1, o2 = [k for k in range(3) if k != ax]
                    w1 = min(A[1][o1], B[1][o1]) - max(A[0][o1], B[0][o1])
                    w2 = min(A[1][o2], B[1][o2]) - max(A[0][o2], B[0][o2])
                    if w1 * w2 < min_area or w1 <= 0 or w2 <= 0:
                        continue
                    for side in (0, 1):
                        if abs(A[side][ax] - B[side][ax]) < EPS:
                            # visible only if the space just outside the shared face is empty
                            pt = [0.0, 0.0, 0.0]
                            pt[ax] = A[side][ax] + (0.05 if side == 1 else -0.05)
                            pt[o1] = (max(A[0][o1], B[0][o1]) + min(A[1][o1], B[1][o1])) / 2
                            pt[o2] = (max(A[0][o2], B[0][o2]) + min(A[1][o2], B[1][o2])) / 2
                            if _covered(boxes, grid, pt):
                                continue
                            same = A[3] == B[3] and A[4] == B[4]
                            hits.append((w1 * w2, A[2], A[5], B[2], B[5], "xyz"[ax] + ("-" if side == 0 else "+"),
                                         round(A[side][ax], 2), same))
    return hits


def report(visible, limit=40):
    hits = find(visible)
    bad = [h for h in hits if not h[7]]
    bad.sort(key=lambda h: -h[0])
    print(f"ZFIGHT: {len(bad)} coplanar overlaps with different colour/material ({len(hits) - len(bad)} same-look)")
    for h in bad[:limit]:
        print(f"  {h[0]:8.1f} st^2  {h[2]}/{h[1]}  <->  {h[4]}/{h[3]}  face {h[5]} @ {h[6]}")
    return bad
