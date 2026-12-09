"""Export the generated instance tree as a self-contained Studio plugin (JSON embedded in Luau)."""
import json
import os
import time

PROP_NAME = {"size": "Size", "Color3uint8": "Color", "shape": "Shape"}


def _r(v):
    return round(float(v), 4)


def _node(inst):
    props = []
    for typ, key, v in inst.props:
        k = PROP_NAME.get(key, key)
        if typ == "CFrame":
            props.append(["cf", k, [_r(x) for x in v.p] + [round(v.R[i][j], 6) for i in range(3) for j in range(3)]])
        elif typ == "Vector3":
            props.append(["v3", k, [_r(x) for x in v]])
        elif typ == "Color3uint8":
            props.append(["rgb", k, [int(x) for x in v]])
        elif typ == "Color3":
            props.append(["c3", k, [_r(x) for x in v]])
        elif typ == "UDim2":
            props.append(["u2", k, [_r(x) for x in v]])
        elif typ == "Vector2":
            props.append(["v2", k, [_r(x) for x in v]])
        elif typ == "token":
            props.append(["enum", k, int(v)])
        elif typ == "float":
            props.append(["n", k, _r(v)])
        else:
            props.append(["n", k, v])
    return [inst.cls, inst.name, props, [_node(c) for c in inst.children]]


def write_plugin(root_inst, template_path, out_path):
    data = json.dumps(_node(root_inst), separators=(",", ":"))
    assert "]==]" not in data
    with open(template_path, encoding="utf-8") as f:
        src = f.read()
    src = src.replace("@@STAMP@@", time.strftime("%Y%m%d%H%M%S")).replace("@@DATA@@", data)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    return os.path.getsize(out_path)
