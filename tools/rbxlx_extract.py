#!/usr/bin/env python
"""Extract a subtree of a .rbxlx place file to plain files, with no Studio needed.

  rbxlx_extract.py <place.rbxlx> <outdir> <Root.Dotted.Path> [more roots...]

Writes into <outdir>:
  index.tsv        every instance in the whole place: path <TAB> class      (to resolve references)
  tree.txt         indented tree of the extracted roots, with class and script line counts
  scripts/*.luau   source of every script under the roots (file name = dotted path)
  instances.jsonl  one JSON object per instance under the roots: path, class, props, attrs

Streaming parser: a 75 MB place needs well under 1 GB of RAM.
Property values are decoded to plain JSON: NumberSequence -> [[t, v, envelope], ...],
ColorSequence -> [[t, r, g, b], ...] (0-1 floats), NumberRange -> [min, max],
CFrame -> {"p": [x, y, z], "r": [9 floats]}, Content -> the asset string, tokens stay ints.
"""
import base64, json, os, re, struct, sys
import xml.etree.ElementTree as ET

SKIP_PROPS = {"SourceAssetId", "Tags", "UniqueId", "HistoryId", "DefinesCapabilities", "Capabilities",
              "ScriptGuid", "ModelMeshData", "PhysicalConfigData", "InitialSize", "ModelMeshCFrame",
              "ModelMeshSize", "LinkedSource", "PhysicsData", "MeshData", "ChildData", "AeroMeshData",
              "FluidFidelityInternal", "VertexCount", "HasJointOffset", "HasSkinnedMesh", "JointOffset"}


def floats(text):
    return [float(x) for x in (text or "").split()]


def rd_str(b, i):
    n = struct.unpack_from("<I", b, i)[0]
    return b[i + 4:i + 4 + n].decode("utf-8", "replace"), i + 4 + n


def decode_attrs(b64):
    """Decode AttributesSerialize. Returns {name: value}; stops quietly at an unknown type."""
    try:
        b = base64.b64decode(b64 or "")
    except Exception:
        return {}
    if len(b) < 4:
        return {}
    out, i = {}, 4
    n = struct.unpack_from("<I", b, 0)[0]
    try:
        for _ in range(n):
            key, i = rd_str(b, i)
            t = b[i]; i += 1
            if t == 0x02:
                v, i = rd_str(b, i)
            elif t == 0x03:
                v = bool(b[i]); i += 1
            elif t == 0x04:
                v = struct.unpack_from("<i", b, i)[0]; i += 4
            elif t == 0x05:
                v = round(struct.unpack_from("<f", b, i)[0], 5); i += 4
            elif t == 0x06:
                v = struct.unpack_from("<d", b, i)[0]; i += 8
            elif t == 0x09:
                v = {"UDim": list(struct.unpack_from("<fi", b, i))}; i += 8
            elif t == 0x0A:
                v = {"UDim2": list(struct.unpack_from("<fifi", b, i))}; i += 16
            elif t == 0x0E:
                v = {"BrickColor": struct.unpack_from("<I", b, i)[0]}; i += 4
            elif t == 0x0F:
                v = {"Color3": [round(x, 4) for x in struct.unpack_from("<fff", b, i)]}; i += 12
            elif t == 0x10:
                v = {"Vector2": [round(x, 4) for x in struct.unpack_from("<ff", b, i)]}; i += 8
            elif t == 0x11:
                v = {"Vector3": [round(x, 4) for x in struct.unpack_from("<fff", b, i)]}; i += 12
            elif t == 0x14:
                p = struct.unpack_from("<fff", b, i); i += 12
                rid = b[i]; i += 1
                r = None
                if rid == 0:
                    r = [round(x, 5) for x in struct.unpack_from("<9f", b, i)]; i += 36
                v = {"CFrame": {"p": [round(x, 4) for x in p], "r": r, "rotId": rid}}
            elif t == 0x17:
                c = struct.unpack_from("<I", b, i)[0]; i += 4
                v = {"NumberSequence": []}
                for _ in range(c):
                    env, tm, val = struct.unpack_from("<fff", b, i); i += 12
                    v["NumberSequence"].append([round(tm, 4), round(val, 4), round(env, 4)])
            elif t == 0x19:
                c = struct.unpack_from("<I", b, i)[0]; i += 4
                v = {"ColorSequence": []}
                for _ in range(c):
                    env, tm, r_, g_, b_ = struct.unpack_from("<fffff", b, i); i += 20
                    v["ColorSequence"].append([round(tm, 4), round(r_, 4), round(g_, 4), round(b_, 4)])
            elif t == 0x1B:
                v = {"NumberRange": [round(x, 4) for x in struct.unpack_from("<ff", b, i)]}; i += 8
            elif t == 0x1C:
                v = {"Rect": list(struct.unpack_from("<ffff", b, i))}; i += 16
            else:
                out["__undecoded_type"] = hex(t)
                break
            out[key] = v
    except (struct.error, IndexError):
        out["__truncated"] = True
    return out


def decode_prop(el):
    tag, text = el.tag, el.text
    if tag in ("string", "ProtectedString"):
        return text or ""
    if tag == "bool":
        return text == "true"
    if tag in ("int", "int64", "token"):
        return int(text or 0)
    if tag in ("float", "double"):
        try:
            return round(float(text), 6)
        except (TypeError, ValueError):
            return text
    if tag == "Content" or tag == "ContentId":
        for c in el:
            if c.tag in ("url", "uri"):
                return c.text or ""
        return ""
    if tag == "NumberSequence":
        f = floats(text)
        return [[round(f[k], 4), round(f[k + 1], 4), round(f[k + 2], 4)] for k in range(0, len(f) - 2, 3)]
    if tag == "ColorSequence":
        f = floats(text)
        return [[round(f[k], 4), round(f[k + 1], 4), round(f[k + 2], 4), round(f[k + 3], 4)] for k in range(0, len(f) - 4, 5)]
    if tag == "NumberRange":
        return [round(x, 4) for x in floats(text)]
    if tag in ("Color3",):
        d = {c.tag: float(c.text or 0) for c in el}
        if d:
            return [round(d.get("R", 0), 4), round(d.get("G", 0), 4), round(d.get("B", 0), 4)]
        v = int(text or 0)
        return [round(((v >> 16) & 255) / 255, 4), round(((v >> 8) & 255) / 255, 4), round((v & 255) / 255, 4)]
    if tag == "Color3uint8":
        v = int(text or 0)
        return [round(((v >> 16) & 255) / 255, 4), round(((v >> 8) & 255) / 255, 4), round((v & 255) / 255, 4)]
    if tag in ("Vector3", "Vector2", "Vector3int16", "Vector2int16"):
        d = {c.tag: float(c.text or 0) for c in el}
        return [round(d.get(k, 0), 4) for k in ("X", "Y", "Z") if k in d]
    if tag in ("CoordinateFrame", "OptionalCoordinateFrame"):
        src = el
        if tag == "OptionalCoordinateFrame":
            src = el.find("CFrame")
            if src is None:
                return None
        d = {c.tag: float(c.text or 0) for c in src}
        return {"p": [round(d.get(k, 0), 4) for k in ("X", "Y", "Z")],
                "r": [round(d.get(k, 0), 5) for k in ("R00", "R01", "R02", "R10", "R11", "R12", "R20", "R21", "R22")]}
    if tag in ("UDim2",):
        d = {c.tag: float(c.text or 0) for c in el}
        return [d.get("XS", 0), d.get("XO", 0), d.get("YS", 0), d.get("YO", 0)]
    if tag == "UDim":
        d = {c.tag: float(c.text or 0) for c in el}
        return [d.get("S", 0), d.get("O", 0)]
    if tag == "Ref":
        return {"ref": text}
    if tag == "BinaryString":
        return None
    if tag == "PhysicalProperties":
        return None
    if tag == "Font":
        d = {c.tag: (c.text or "") for c in el}
        fam = el.find("Family")
        return {"family": (fam.find("url").text if fam is not None and fam.find("url") is not None else ""), "weight": d.get("Weight"), "style": d.get("Style")}
    if tag == "Rect2D":
        return None
    return (text or "").strip() or None


def main():
    place, outdir, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(os.path.join(outdir, "scripts"), exist_ok=True)
    stack = []          # dicts: cls, name, path, inroot
    idx = open(os.path.join(outdir, "index.tsv"), "w", encoding="utf-8", newline="\n")
    inst = open(os.path.join(outdir, "instances.jsonl"), "w", encoding="utf-8", newline="\n")
    tree = []
    nscripts = ninst = 0
    refs = {}
    depth_props = 0
    for ev, el in ET.iterparse(place, events=("start", "end")):
        if ev == "start":
            if el.tag == "Item":
                stack.append({"cls": el.get("class"), "ref": el.get("referent"), "name": None, "path": None, "inroot": False})
            continue
        if el.tag == "Properties" and stack:
            node = stack[-1]
            name = None
            for p in el:
                if p.get("name") == "Name":
                    name = p.text or ""
                    break
            node["name"] = name if name is not None else node["cls"]
            parent = stack[-2] if len(stack) > 1 else None
            node["path"] = (parent["path"] + "." if parent else "") + node["name"]
            # top-level services are saved by class name
            if parent is None:
                node["path"] = node["name"]
            idx.write(node["path"] + "\t" + node["cls"] + "\n")
            refs[node["ref"]] = node["path"]
            node["inroot"] = any(node["path"] == r or node["path"].startswith(r + ".") for r in roots)
            if node["inroot"]:
                props, attrs, source = {}, {}, None
                for p in el:
                    pn = p.get("name")
                    if pn in SKIP_PROPS or pn == "Name":
                        continue
                    if pn == "AttributesSerialize":
                        attrs = decode_attrs(p.text)
                        continue
                    if pn == "Source":
                        source = p.text or ""
                        continue
                    v = decode_prop(p)
                    if v is not None:
                        props[pn] = v
                rec = {"path": node["path"], "class": node["cls"], "props": props}
                if attrs:
                    rec["attrs"] = attrs
                extra = ""
                if source is not None:
                    fn = re.sub(r'[<>:"/\\|?*]', "_", node["path"]) + ".luau"
                    with open(os.path.join(outdir, "scripts", fn), "w", encoding="utf-8", newline="\n") as f:
                        f.write(source)
                    rec["script"] = fn
                    rec["lines"] = source.count("\n") + 1
                    extra = f"  [{rec['lines']} lines]"
                    nscripts += 1
                inst.write(json.dumps(rec, ensure_ascii=False) + "\n")
                ninst += 1
                rootdepth = min(len(r.split(".")) for r in roots if node["path"] == r or node["path"].startswith(r + "."))
                tree.append("  " * (len(node["path"].split(".")) - rootdepth) + f"{node['name']}  <{node['cls']}>{extra}")
            el.clear()
        elif el.tag == "Item":
            stack.pop()
            el.clear()
    idx.close(); inst.close()
    with open(os.path.join(outdir, "tree.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(tree) + "\n")
    with open(os.path.join(outdir, "refs.json"), "w", encoding="utf-8") as f:
        json.dump(refs, f)
    print(f"{ninst} instances, {nscripts} scripts under {roots} -> {outdir}")


if __name__ == "__main__":
    main()
