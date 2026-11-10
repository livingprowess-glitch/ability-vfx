#!/usr/bin/env python
"""Download Roblox asset thumbnails (textures, decals, meshes) into a folder as <id>.png.

  fetch_thumbs.py <outdir> <id> [<id> ...]          # ids on the command line
  fetch_thumbs.py <outdir> --file ids.txt [--size 150x150]

Uses the public thumbnails API (no login, only asset ids are sent). Skips ids already on disk.
Writes <outdir>/_state.tsv: id <TAB> state (Completed / Blocked / Pending / Error / InReview).
A texture is drawn on transparency exactly as uploaded; a mesh comes back as Roblox's grey render.
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://thumbnails.roblox.com/v1/assets?assetIds={ids}&size={size}&format=Png&isCircular=false"
UA = {"User-Agent": "Mozilla/5.0 (asset-catalog)"}


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except Exception as e:  # noqa
            err = e
            time.sleep(1.5 * (k + 1))
    raise err


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    size = "150x150"
    if "--size" in args:
        i = args.index("--size"); size = args[i + 1]; del args[i:i + 2]
    if "--file" in args:
        i = args.index("--file")
        ids = [l.split()[0] for l in open(args[i + 1], encoding="utf-8") if l.strip()]
    else:
        ids = args
    os.makedirs(out, exist_ok=True)
    state_path = os.path.join(out, "_state.tsv")
    state = {}
    if os.path.exists(state_path):
        for l in open(state_path, encoding="utf-8"):
            a = l.rstrip("\n").split("\t")
            if len(a) == 2:
                state[a[0]] = a[1]
    todo = [i for i in dict.fromkeys(ids) if not os.path.exists(os.path.join(out, i + ".png")) and state.get(i) != "Blocked"]
    print(f"{len(ids)} ids, {len(todo)} to fetch")
    jobs = []
    for k in range(0, len(todo), 50):
        chunk = todo[k:k + 50]
        pending = chunk
        for attempt in range(4):
            try:
                data = json.loads(get(API.format(ids=",".join(pending), size=size)))["data"]
            except Exception as e:  # noqa
                print("batch error", e); time.sleep(5); continue
            again = []
            for d in data:
                i = str(d["targetId"]); st = d.get("state", "Error")
                state[i] = st
                if st == "Completed" and d.get("imageUrl"):
                    jobs.append((i, d["imageUrl"]))
                elif st == "Pending":
                    again.append(i)
            if not again:
                break
            pending = again
            time.sleep(2)
        time.sleep(0.35)
        if (k // 50) % 10 == 0:
            print(f"  resolved {k + len(chunk)}/{len(todo)}", flush=True)

    def dl(job):
        i, url = job
        try:
            b = get(url)
            with open(os.path.join(out, i + ".png"), "wb") as f:
                f.write(b)
            return True
        except Exception:
            state[i] = "Error"
            return False

    with ThreadPoolExecutor(12) as ex:
        ok = sum(ex.map(dl, jobs))
    with open(state_path, "w", encoding="utf-8", newline="\n") as f:
        for i, s in sorted(state.items()):
            f.write(f"{i}\t{s}\n")
    print(f"downloaded {ok}/{len(jobs)}; states: " + ", ".join(f"{s}={list(state.values()).count(s)}" for s in sorted(set(state.values()))))


if __name__ == "__main__":
    main()
