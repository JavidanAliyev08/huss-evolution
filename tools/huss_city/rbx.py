"""Minimal Roblox XML (.rbxlx / .rbxmx) writer + CFrame math + part helpers."""
import math
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- math
I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def _mm(A, B):
    return tuple(tuple(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3)) for i in range(3))


def _mv(A, v):
    return (A[0][0] * v[0] + A[0][1] * v[1] + A[0][2] * v[2],
            A[1][0] * v[0] + A[1][1] * v[1] + A[1][2] * v[2],
            A[2][0] * v[0] + A[2][1] * v[1] + A[2][2] * v[2])


class CF:
    __slots__ = ("p", "R")

    def __init__(self, p=(0.0, 0.0, 0.0), R=I3):
        self.p = (float(p[0]), float(p[1]), float(p[2]))
        self.R = R

    def __mul__(self, o):
        q = _mv(self.R, o.p)
        return CF((self.p[0] + q[0], self.p[1] + q[1], self.p[2] + q[2]), _mm(self.R, o.R))

    def point(self, v):
        q = _mv(self.R, v)
        return (self.p[0] + q[0], self.p[1] + q[1], self.p[2] + q[2])


def P(x, y, z):
    return CF((x, y, z))


def _rx(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def _ry(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def _rz(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def A(rx=0.0, ry=0.0, rz=0.0):
    """Same composition as CFrame.Angles(rx, ry, rz) (degrees)."""
    return CF((0, 0, 0), _mm(_mm(_rx(rx), _ry(ry)), _rz(rz)))


def Y(deg):
    return A(0, deg, 0)


def _norm(v):
    l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return (v[0] / l, v[1] / l, v[2] / l)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def from_axes(pos, right, up, back):
    R = ((right[0], up[0], back[0]), (right[1], up[1], back[1]), (right[2], up[2], back[2]))
    return CF(pos, R)


def yaw_toward(dx, dz):
    """Yaw (deg) whose lookVector points along (dx, dz)."""
    return math.degrees(math.atan2(-dx, -dz))


# ---------------------------------------------------------------- instances
class Inst:
    __slots__ = ("cls", "name", "props", "children")

    def __init__(self, cls, name, parent=None):
        self.cls, self.name, self.props, self.children = cls, name, [], []
        if parent is not None:
            parent.children.append(self)

    def set(self, typ, key, val):
        self.props.append((typ, key, val))
        return self


def _n(v):
    s = f"{round(float(v), 4):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "", "-") else s


def _prop(typ, key, v):
    if typ == "bool":
        return f'<bool name="{key}">{"true" if v else "false"}</bool>'
    if typ == "float":
        return f'<float name="{key}">{_n(v)}</float>'
    if typ == "int":
        return f'<int name="{key}">{int(v)}</int>'
    if typ == "token":
        return f'<token name="{key}">{int(v)}</token>'
    if typ == "string":
        return f'<string name="{key}">{escape(v)}</string>'
    if typ == "Vector3":
        return f'<Vector3 name="{key}"><X>{_n(v[0])}</X><Y>{_n(v[1])}</Y><Z>{_n(v[2])}</Z></Vector3>'
    if typ == "Vector2":
        return f'<Vector2 name="{key}"><X>{_n(v[0])}</X><Y>{_n(v[1])}</Y></Vector2>'
    if typ == "CFrame":
        p, R = v.p, v.R
        r = "".join(f"<R{i}{j}>{_n(round(R[i][j], 6))}</R{i}{j}>" for i in range(3) for j in range(3))
        return f'<CoordinateFrame name="{key}"><X>{_n(p[0])}</X><Y>{_n(p[1])}</Y><Z>{_n(p[2])}</Z>{r}</CoordinateFrame>'
    if typ == "Color3uint8":
        n = 0xFF000000 | (int(v[0]) << 16) | (int(v[1]) << 8) | int(v[2])
        return f'<Color3uint8 name="{key}">{n}</Color3uint8>'
    if typ == "Color3":
        return f'<Color3 name="{key}"><R>{_n(v[0])}</R><G>{_n(v[1])}</G><B>{_n(v[2])}</B></Color3>'
    if typ == "UDim2":
        return (f'<UDim2 name="{key}"><XS>{_n(v[0])}</XS><XO>{int(v[1])}</XO>'
                f'<YS>{_n(v[2])}</YS><YO>{int(v[3])}</YO></UDim2>')
    raise ValueError(typ)


def serialize(roots):
    out = ['<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" '
           'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">',
           '<External>null</External>', '<External>nil</External>']
    counter = [0]

    def walk(inst, depth):
        counter[0] += 1
        out.append(f'<Item class="{inst.cls}" referent="RBX{counter[0]:032X}"><Properties>')
        out.append(_prop("string", "Name", inst.name))
        for t, k, v in inst.props:
            out.append(_prop(t, k, v))
        out.append("</Properties>")
        for c in inst.children:
            walk(c, depth + 1)
        out.append("</Item>")

    for r in roots:
        walk(r, 0)
    out.append("</roblox>")
    return "\n".join(out), counter[0]


# ---------------------------------------------------------------- enums
MAT = {"Plastic": 256, "SmoothPlastic": 272, "Neon": 288, "Wood": 512, "WoodPlanks": 528, "Marble": 784,
       "Basalt": 788, "Slate": 800, "Concrete": 816, "Granite": 832, "Pavement": 836, "Brick": 848,
       "Pebble": 864, "Cobblestone": 880, "Rock": 896, "CorrodedMetal": 1040, "DiamondPlate": 1056,
       "Foil": 1072, "Metal": 1088, "Grass": 1280, "Fabric": 1312, "Asphalt": 1376, "Glass": 1568,
       "CrackedLava": 804, "Sandstone": 912, "Sand": 1296, "Snow": 1328, "Mud": 1344, "Ground": 1360,
       "Ice": 1536, "Glacier": 1552}
FACE = {"Right": 0, "Top": 1, "Back": 2, "Left": 3, "Bottom": 4, "Front": 5}
SHAPE = {"ball": 0, "block": 1, "cyl": 2}
