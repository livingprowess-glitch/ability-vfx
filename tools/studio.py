#!/usr/bin/env python
"""Command-line client for the official Roblox Studio MCP (StudioMCP.exe, stdio JSON-RPC).

Lets any session (or a script) talk to Studio without the MCP being registered in that session,
and lets big results go straight to a file instead of through the model's context.

  studio.py list                               # open Studio instances (id, place)
  studio.py state                              # get_studio_state
  studio.py lua  <file.luau> [-o out] [-D k=v] # execute_luau in the Edit datamodel; -D replaces __k__ in the source
  studio.py eval "<luau>"    [-o out]
  studio.py call <tool> '<json args>' [-o out]
  studio.py read <dotted.script.path> [-o out] # script_read, whole file

Options: --studio <id> (default: the only open Studio, or $RBX_STUDIO_ID), --timeout <s> (default 120).
execute_luau returns whatever the code `return`s (a string). It times out at ~30 s inside Studio while the
code keeps running: for long jobs stash the result in _G and fetch it with a second call.
"""
import argparse, json, os, subprocess, sys, threading, queue

BAT = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "mcp.bat")


class Client:
    def __init__(self, timeout=120):
        self.timeout = timeout
        self.p = subprocess.Popen(["cmd.exe", "/c", BAT], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, cwd=os.path.dirname(BAT))
        self.q = queue.Queue()
        threading.Thread(target=self._pump, daemon=True).start()
        self.n = 0
        self.req("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                "clientInfo": {"name": "ability-vfx-cli", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _pump(self):
        for line in self.p.stdout:
            line = line.strip()
            if line:
                try:
                    self.q.put(json.loads(line.decode("utf-8", "replace")))
                except ValueError:
                    pass
        self.q.put(None)

    def send(self, msg):
        self.p.stdin.write((json.dumps(msg) + "\n").encode("utf-8"))
        self.p.stdin.flush()

    def req(self, method, params):
        self.n += 1
        mid = self.n
        self.send({"jsonrpc": "2.0", "id": mid, "method": method, "params": params})
        while True:
            try:
                m = self.q.get(timeout=self.timeout)
            except queue.Empty:
                raise SystemExit(f"timeout after {self.timeout}s waiting for {method}")
            if m is None:
                raise SystemExit("StudioMCP closed the connection")
            if m.get("id") == mid:
                if "error" in m:
                    raise SystemExit("MCP error: " + json.dumps(m["error"]))
                return m["result"]

    def call(self, tool, args):
        r = self.req("tools/call", {"name": tool, "arguments": args})
        parts = [c.get("text", "") for c in r.get("content", []) if c.get("type") == "text"]
        text = "\n".join(parts)
        if r.get("isError"):
            raise SystemExit("TOOL ERROR: " + text)
        return text

    def close(self):
        try:
            self.p.stdin.close()
            self.p.terminate()
        except Exception:
            pass


def pick_studio(c, wanted):
    if wanted:
        return wanted
    if os.environ.get("RBX_STUDIO_ID"):
        return os.environ["RBX_STUDIO_ID"]
    txt = c.call("list_roblox_studios", {})
    try:
        data = json.loads(txt)
        items = data if isinstance(data, list) else data.get("studios") or data.get("instances") or []
        ids = [str(i.get("studio_id") or i.get("id")) for i in items if isinstance(i, dict)]
    except ValueError:
        ids = []
    if len(ids) == 1:
        return ids[0]
    raise SystemExit("Pass --studio <id>. Open Studios:\n" + txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("op", choices=["list", "state", "lua", "eval", "call", "read", "tools"])
    ap.add_argument("a", nargs="?")
    ap.add_argument("b", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("-D", action="append", default=[])
    ap.add_argument("--studio")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--datamodel", default="Edit")
    o = ap.parse_args()
    c = Client(o.timeout)
    try:
        if o.op == "tools":
            res = json.dumps(c.req("tools/list", {}), indent=1)
        elif o.op == "list":
            res = c.call("list_roblox_studios", {})
        else:
            sid = pick_studio(c, o.studio)
            base = {"studio_id": sid}
            if o.op == "state":
                res = c.call("get_studio_state", base)
            elif o.op in ("lua", "eval"):
                code = open(o.a, encoding="utf-8").read() if o.op == "lua" else o.a
                for d in o.D:
                    k, v = d.split("=", 1)
                    code = code.replace("__" + k + "__", v)
                args = dict(base, code=code)
                if o.datamodel:
                    args["datamodel_type"] = o.datamodel
                res = c.call("execute_luau", args)
            elif o.op == "read":
                res = c.call("script_read", dict(base, target_file=o.a, should_read_entire_file=True))
            else:
                res = c.call(o.a, dict(base, **json.loads(o.b or "{}")))
    finally:
        c.close()
    if o.out:
        with open(o.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(res)
        print(f"{len(res)} chars -> {o.out}")
        print(res[:300])
    else:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(res)


if __name__ == "__main__":
    main()
