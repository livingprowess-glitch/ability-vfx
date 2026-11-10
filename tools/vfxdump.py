#!/usr/bin/env python
"""Compact, readable dump of a VFX subtree from an rbxlx_extract.py output folder.

  vfxdump.py <Dotted.Path.Prefix> [--raw <dir>] [--depth N] [--classes A,B] [--grep text] [--max N]

One line per instance, indented by depth, engine-default properties omitted.
  NumberSequence  ->  t:v  t:v(+-envelope) ...
  ColorSequence   ->  t:#rrggbb ...
  CFrame          ->  pos(x,y,z) rot(rx,ry,rz) in degrees (Roblox ToOrientation order)
  attributes      ->  @Name=value   (EmitCount, EmitDelay, MeshEmit curves, ...)
"""
import argparse, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ENUMS = {
    "EmissionDirection": ["Right", "Top", "Back", "Left", "Bottom", "Front"],
    "Orientation": ["FacingCamera", "FacingCameraWorldUp", "VelocityParallel", "VelocityPerpendicular"],
    "FlipbookLayout": ["None", "Grid2x2", "Grid4x4", "Grid8x8", "Custom"],
    "FlipbookMode": ["Loop", "OneShot", "PingPong", "Random"],
    "Shape": ["Box", "Sphere", "Cylinder", "Disc"],
    "ShapeStyle": ["Volume", "Surface"],
    "ShapeInOut": ["Outward", "Inward", "InAndOut"],
    "TextureMode": ["Stretch", "Wrap", "Static"],
    "Face": ["Right", "Top", "Back", "Left", "Bottom", "Front"],
}
MATERIAL = {256: "Plastic", 272: "SmoothPlastic", 288: "Neon", 1568: "Glass", 1584: "ForceField", 1280: "Metal",
            800: "Slate", 816: "Concrete", 832: "Marble", 1088: "Fabric", 1536: "Ice", 512: "Wood", 848: "Granite",
            1040: "DiamondPlate", 1072: "Foil", 2304: "CrackedLava", 1312: "Sand", 1328: "Snow", 804: "Rock", 836: "Basalt"}
DEF = {
    "ParticleEmitter": {"Acceleration": [0, 0, 0], "Brightness": 1, "Drag": 0, "EmissionDirection": 1, "Enabled": True,
                        "FlipbookFramerate": [1, 1], "FlipbookLayout": 0, "FlipbookMode": 0, "FlipbookStartRandom": False,
                        "LightEmission": 0, "LightInfluence": 1, "LockedToPart": False, "Orientation": 0, "Rate": 20,
                        "RotSpeed": [0, 0], "Rotation": [0, 0], "Shape": 0, "ShapeInOut": 0, "ShapeStyle": 0, "ShapePartial": 1,
                        "Speed": [5, 5], "SpreadAngle": [0, 0], "Squash": [[0, 0, 0], [1, 0, 0]], "TimeScale": 1,
                        "VelocityInheritance": 0, "ZOffset": 0, "WindAffectsDrag": False, "FlipbookIncompatible": None,
                        "VelocitySpread": 0},
    "Beam": {"Brightness": 1, "CurveSize0": 0, "CurveSize1": 0, "Enabled": True, "FaceCamera": False, "LightEmission": 0,
             "LightInfluence": 1, "Segments": 10, "TextureLength": 1, "TextureMode": 0, "TextureSpeed": 1, "Width0": 1,
             "Width1": 1, "ZOffset": 0},
    "Trail": {"Brightness": 1, "Enabled": True, "FaceCamera": False, "LightEmission": 0, "LightInfluence": 1,
              "Lifetime": 2, "MaxLength": 0, "MinLength": 0.1, "TextureLength": 1, "TextureMode": 0},
}
PART_KEEP = ["Size", "size", "CFrame", "Color3uint8", "Color", "Material", "Transparency", "Reflectance", "MeshId", "MeshID",
             "TextureID", "TextureId", "Scale", "Offset", "VertexColor", "MeshType", "Shape", "shape", "Anchored", "CanCollide",
             "CastShadow", "DoubleSided"]
ALWAYS_SKIP = {"Archivable", "AttributesSerialize", "Locked", "Massless", "RootPriority", "CollisionGroupId", "CollisionGroup",
               "CanTouch", "CanQuery", "CustomPhysicalProperties", "Velocity", "RotVelocity", "TopSurface", "BottomSurface",
               "LeftSurface", "RightSurface", "FrontSurface", "BackSurface", "formFactorRaw", "EnableFluidForces",
               "AudioCanCollide", "PivotOffset", "MaterialVariantSerialized", "LevelOfDetail", "ModelStreamingMode",
               "WorldPivotData", "NeedsPivotMigration", "ScaleFactor", "Visible", "FlipbookIncompatible", "Texture_Size",
               "CollisionFidelity", "RenderFidelity", "FluidFidelity", "Sharpness?", "TexturePack"}


def num(x):
    if isinstance(x, float):
        s = f"{x:.3f}".rstrip("0").rstrip(".")
        return s if s not in ("-0", "") else "0"
    return str(x)


def hexc(r, g, b):
    hdr = max(r, g, b)
    s = "#%02x%02x%02x" % tuple(max(0, min(255, round(c * 255))) for c in (r, g, b))
    return s + (f"(HDR x{hdr:.2f})" if hdr > 1.001 else "")


def euler(r):
    # Roblox CFrame:ToOrientation(): rx = asin(-r12), ry = atan2(r02, r22), rz = atan2(r10, r11)
    rx = math.asin(max(-1, min(1, -r[5])))
    ry = math.atan2(r[2], r[8])
    rz = math.atan2(r[3], r[4])
    return tuple(round(math.degrees(a), 1) for a in (rx, ry, rz))


def fmt(k, v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if k in ENUMS and isinstance(v, int) and 0 <= v < len(ENUMS[k]):
        return ENUMS[k][v]
    if k == "Material" and isinstance(v, int):
        return MATERIAL.get(v, str(v))
    if isinstance(v, dict):
        if "p" in v and "r" in v:
            p = ",".join(num(x) for x in v["p"])
            if v["r"]:
                e = euler(v["r"])
                return f"pos({p})" + ("" if e == (0, 0, 0) else f" rot({num(e[0])},{num(e[1])},{num(e[2])})")
            return f"pos({p})"
        if len(v) == 1:
            kk, vv = next(iter(v.items()))
            return fmt(kk, vv) if kk in ("NumberSequence", "ColorSequence", "CFrame") else f"{kk}{json.dumps(vv)}"
        if "ref" in v:
            return "->" + str(v["ref"])
        return json.dumps(v)
    if isinstance(v, list):
        if v and isinstance(v[0], list):
            if len(v[0]) == 4:
                return " ".join(f"{num(a[0])}:{hexc(a[1], a[2], a[3])}" for a in v)
            return " ".join(f"{num(a[0])}:{num(a[1])}" + (f"(+-{num(a[2])})" if a[2] else "") for a in v)
        if k in ("Color3uint8", "Color", "Color3", "VertexColor") and len(v) == 3 and k != "VertexColor":
            return hexc(*v)
        if len(v) == 2 and v[0] == v[1]:
            return num(v[0])
        return "(" + ",".join(num(x) for x in v) + ")"
    if isinstance(v, str):
        return v.replace("rbxassetid://", "id:").replace("http://www.roblox.com/asset/?id=", "id:")[:160]
    return num(v)


def line(rec, refs):
    c, p = rec["class"], rec["props"]
    d = DEF.get(c, {})
    out = []
    keys = list(p.keys())
    if c in ("Part", "MeshPart", "SpecialMesh", "UnionOperation", "WedgePart", "BlockMesh", "CylinderMesh"):
        keys = [k for k in PART_KEEP if k in p]
    for k in keys:
        v = p[k]
        if k in ALWAYS_SKIP or v is None or v == "" or (k in d and (d[k] == v or d[k] is None)):
            continue
        if isinstance(v, bool) and v is False and k not in d:
            continue
        if k in ("Anchored", "CanCollide", "CastShadow") and c in ("Part", "MeshPart"):
            continue
        if isinstance(v, dict) and "ref" in v:
            if v["ref"] in (None, "null"):
                continue
            out.append(f"{k}->{refs.get(v['ref'], v['ref'])}")
            continue
        if k == "Transparency" and v == 0 and c in ("Part", "MeshPart", "Decal"):
            continue
        out.append(f"{k}={fmt(k, v)}")
    for k, v in rec.get("attrs", {}).items():
        out.append(f"@{k}={fmt(k, v)}")
    if "script" in rec:
        out.append(f"[{rec['lines']} lines: scripts/{rec['script']}]")
    return "  ".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix")
    ap.add_argument("--raw", default=os.path.join(HERE, "..", "_study", "raw"))
    ap.add_argument("--depth", type=int, default=99)
    ap.add_argument("--classes")
    ap.add_argument("--grep")
    ap.add_argument("--max", type=int, default=100000)
    o = ap.parse_args()
    try:
        refs = json.load(open(os.path.join(o.raw, "refs.json"), encoding="utf-8"))
    except OSError:
        refs = {}
    classes = set(o.classes.split(",")) if o.classes else None
    base = o.prefix.count(".")
    n = 0
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    with open(os.path.join(o.raw, "instances.jsonl"), encoding="utf-8") as f:
        for l in f:
            if o.prefix not in l:
                continue
            r = json.loads(l)
            path = r["path"]
            if not (path == o.prefix or path.startswith(o.prefix + ".")):
                continue
            dep = path.count(".") - base
            if dep > o.depth or (classes and r["class"] not in classes):
                continue
            s = "  " * dep + f"{path.rsplit('.', 1)[-1]} <{r['class']}>  " + line(r, refs)
            if o.grep and o.grep.lower() not in s.lower():
                continue
            print(s)
            n += 1
            if n >= o.max:
                print(f"... stopped at --max {o.max}")
                break


if __name__ == "__main__":
    main()
