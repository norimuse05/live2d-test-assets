import json, subprocess, sys, math, os
PY = "C:/live2d-test/native-mcp/Cubism53-Native-MCP/runtime/python/python.exe"
ARGS = ["-B", "C:/live2d-test/native-mcp/Cubism53-Native-MCP/app/launcher.py", "serve",
        "--profile-file", "C:/live2d-test/config/Cubism53MCP/profiles/default/settings.json"]
DOC = "894df8b3c9904a20a86bfc397fa35efe"
ELB = {"R": "f15bb424-4da7-4514-bea6-5649cd83dccd", "L": "43db8c71-c2d8-4781-a427-93f41583d12f"}
WARP = "38a7c2eb-0b00-4f47-8d2f-dfaf280ad4a6"
OUT = "C:/live2d-test/claude-work/shoulder-amp/amp"
os.makedirs(OUT, exist_ok=True)
p = subprocess.Popen([PY] + ARGS, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
nid = [0]
def rpc(method, params=None):
    nid[0] += 1; i = nid[0]
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":i,"method":method,"params":params or {}}) + "\n"); p.stdin.flush()
    while True:
        m = json.loads(p.stdout.readline())
        if m.get("id") == i: return m
def call(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    txt = r["result"]["content"][0]["text"]
    if r["result"].get("isError"): raise RuntimeError(name + ": " + txt[:500])
    try: return json.loads(txt)
    except Exception: return txt
rpc("initialize", {"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"amp","version":"1"}})
p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n"); p.stdin.flush()

# snapshot originals once
snap_path = OUT + "/original_forms.json"
if os.path.exists(snap_path):
    snap = json.load(open(snap_path))
else:
    snap = {s: call("cubism_native_object", {"document_uid":DOC,"object_guid":g,"geometry":True})["forms"] for s,g in ELB.items()}
    snap["WARP"] = call("cubism_native_object", {"document_uid":DOC,"object_guid":WARP,"geometry":True})["forms"]
    json.dump(snap, open(snap_path,"w"))

def keyof(k, drop=("ExShoulderCircleX","ExShoulderCircleY")):
    return tuple(sorted((a,b) for a,b in k.items() if a not in drop))

def apply_amp(kx, ky):
    for s,g in ELB.items():
        forms = snap[s]
        base = {keyof(f["keys"][0]): f["rotation"] for f in forms
                if f["keys"][0]["ExShoulderCircleX"]==0 and f["keys"][0]["ExShoulderCircleY"]==0}
        for f in forms:
            k = f["keys"][0]
            if k["ExShoulderCircleX"]==0 and k["ExShoulderCircleY"]==0: continue
            b = base[keyof(k)]; r = f["rotation"]
            nx = b["origin_x"] + kx*(r["origin_x"]-b["origin_x"])
            ny = b["origin_y"] + ky*(r["origin_y"]-b["origin_y"])
            call("cubism_native_set_form_properties", {"document_uid":DOC,"object_guid":g,"form_guid":f["guid"],
                 "properties":{"origin_x":nx,"origin_y":ny},"compact":True})
    forms = snap["WARP"]
    d = [f for f in forms if f["keys"][0]["ExShoulderCircleX"]==0 and f["keys"][0]["ExShoulderCircleY"]==0][0]["positions"]
    for f in forms:
        k = f["keys"][0]
        if k["ExShoulderCircleX"]==0 and k["ExShoulderCircleY"]==0: continue
        pos = []
        for i in range(0, len(d), 2):
            pos.append(d[i] + kx*(f["positions"][i]-d[i])); pos.append(d[i+1] + ky*(f["positions"][i+1]-d[i+1]))
        call("cubism_native_set_form_positions", {"document_uid":DOC,"object_guid":WARP,"form_guid":f["guid"],"positions":pos,"compact":True})

BASE = {"ExExerciseActive":1,"ExShoulderPose":1,"ExHandsLap":0,"ExArmArtR":3,"ExArmArtL":3,
        "ExElbowCoverR":1,"ExElbowCoverL":1,"ExWristCoverR":1,"ExWristCoverL":1}
variants = [tuple(map(float, v.split("x"))) for v in sys.argv[1:]]  # e.g. 1x1 2x2 3x3
for kx, ky in variants:
    apply_amp(kx, ky)
    tag = f"k{kx:g}x{ky:g}"
    for a in range(0, 360, 45):
        th = math.radians(a); prm = dict(BASE); prm["ExShoulderCircleX"]=round(math.cos(th),4); prm["ExShoulderCircleY"]=round(math.sin(th),4)
        call("cubism_native_render_png", {"document_uid":DOC,"path":f"{OUT}/{tag}_{a:03d}.png","width":768,"height":768,"base_pose":"default","parameters":prm})
    print("done", tag, flush=True)
apply_amp(1, 1)  # restore copy to original values
print("restored")
p.kill()
