"""Huss City - environment-only map generator.

Run:  python tools/huss_city/build_map.py
Out:  src/_build/HussCity.build.lua  (KFF Sync runs it in Studio Edit mode -> map rebuilds automatically)
      HussCity_Map.rbxmx         (insertable model: Map, SpawnLocations, NPCSpawnMarkers, Lighting folder + preset)
      HussCity_Layout.png        (top-down walkability render from the QA pass)
      HussCity_Markers.md        (every spawn / marker position)
No Script / LocalScript / ModuleScript instances are generated.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rbx import Inst, serialize, P  # noqa: E402
import kit  # noqa: E402
from kit import Zone, folder, invisible, MARKERS, SPAWNS, STATS  # noqa: E402
from zones_worlds import build_hub, build_corridor  # noqa: E402
import qa  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def lighting_service(cls="Lighting", name="Lighting"):
    L = Inst(cls, name)
    if cls == "Lighting":
        L.set("Color3", "Ambient", (0.4, 0.4, 0.44))
        L.set("Color3", "OutdoorAmbient", (0.5, 0.5, 0.54))
        L.set("float", "Brightness", 2)
        L.set("string", "TimeOfDay", "14:00:00")
        L.set("float", "GeographicLatitude", 41.7)
        L.set("float", "EnvironmentDiffuseScale", 1)
        L.set("float", "EnvironmentSpecularScale", 1)
        L.set("bool", "GlobalShadows", True)
        L.set("float", "ShadowSoftness", 0.3)
        L.set("token", "Technology", 4)  # Future
        L.set("float", "ExposureCompensation", 0)
        L.set("Color3", "ColorShift_Top", (0.1, 0.08, 0.05))
        L.set("Color3", "ColorShift_Bottom", (0, 0, 0))
        L.set("Color3", "FogColor", (0.75, 0.85, 1.0))
        L.set("float", "FogEnd", 100000)
        L.set("float", "FogStart", 0)
    a = Inst("Atmosphere", "Atmosphere", L)
    a.set("float", "Density", 0.25)
    a.set("float", "Offset", 0.25)
    a.set("Color3", "Color", (0.78, 0.87, 1.0))
    a.set("Color3", "Decay", (0.42, 0.6, 0.8))
    a.set("float", "Glare", 0)
    a.set("float", "Haze", 0.6)
    cc = Inst("ColorCorrectionEffect", "ColorCorrection", L)
    cc.set("float", "Brightness", 0)
    cc.set("float", "Contrast", 0.05)
    cc.set("float", "Saturation", 0.1)
    cc.set("Color3", "TintColor", (1.0, 1.0, 1.0))
    cc.set("bool", "Enabled", True)
    bl = Inst("BloomEffect", "Bloom", L)
    bl.set("float", "Intensity", 0.3)
    bl.set("float", "Size", 20)
    bl.set("float", "Threshold", 2.5)
    bl.set("bool", "Enabled", True)
    return L


def build():
    ws = Inst("Workspace", "Workspace")
    mapf = folder(ws, "Map")
    spawnf = folder(ws, "SpawnLocations")
    npcf = folder(ws, "NPCSpawnMarkers")
    lightf = folder(ws, "Lighting")
    hub = Zone("Hub", "Hub", mapf, lightf, npcf)
    BND = folder(mapf, "Boundaries")

    build_hub(hub, spawnf, BND)
    build_corridor(mapf, lightf, npcf, BND)
    return ws, mapf, spawnf, npcf, lightf


def main():
    ws, mapf, spawnf, npcf, lightf = build()
    lighting = lighting_service()

    _, n_inst = serialize([ws, lighting])

    preset = lighting_service("Folder", "LightingPreset_MoveChildrenToLighting")
    xml2, _ = serialize([mapf, spawnf, npcf, lightf, preset])
    with open(os.path.join(ROOT, "HussCity_Map.rbxmx"), "w", encoding="utf-8") as f:
        f.write(xml2)

    # KFF Sync build script: Studio rebuilds the map automatically whenever this file changes
    bundle = Inst("Folder", "HussCity_Import")
    bundle.children.extend([mapf, spawnf, npcf, lightf, preset])
    import luau_export
    out_dir = os.path.join(ROOT, "src", "_build")
    os.makedirs(out_dir, exist_ok=True)
    size = luau_export.write_plugin(bundle, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                        "build_template.lua"),
                                    os.path.join(out_dir, "HussCity.build.lua"))
    print(f"HussCity.build.lua: {size // 1024} KB")

    print(f"instances={n_inst} parts={STATS['parts']} lights={STATS['lights']} surfaceguis={STATS['guis']} "
          f"colliders={len(kit.COLLIDERS)} markers={len(MARKERS)} spawns={len(SPAWNS)}")
    import zfight
    zfight.report(kit.VISIBLE, limit=60)
    # QA grid covers whatever the generator built
    xs = [cf.p[0] for cf, *_ in kit.COLLIDERS]
    zs = [cf.p[2] for cf, *_ in kit.COLLIDERS]
    qa.XMIN, qa.XMAX = int(min(xs)) - 20, int(max(xs)) + 20
    qa.ZMIN, qa.ZMAX = int(min(zs)) - 20, int(max(zs)) + 20
    qa.W, qa.H = qa.XMAX - qa.XMIN, qa.ZMAX - qa.ZMIN
    ok = qa.run(kit.COLLIDERS, MARKERS, SPAWNS, os.path.join(ROOT, "HussCity_Layout.png"),
                os.path.join(ROOT, "HussCity_Markers.md"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
