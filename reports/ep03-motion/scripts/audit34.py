import json, sys, os, importlib.util
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py")
amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
import sys; sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad"); pass
OUT = "C:/live2d-test/claude-work/ep34/audit"
os.makedirs(OUT, exist_ok=True)
DOC = sys.argv[1]; import idle_lib as I
objs = amp.call("cubism_native_objects", {"document_uid":DOC,"sections":["objects"]})["objects"]
meshes = [o for o in objs if "Mesh" in o["type"] and o.get("visible_in_hierarchy", True) and "chair" not in o["name"].lower()]
print("meshes", len(meshes), flush=True)
topo = {}
for o in meshes:
    d = amp.call("cubism_native_object", {"document_uid":DOC,"object_guid":o["guid"],"geometry":True})
    if len(topo) == 0: print("mesh keys", list(d.keys()), flush=True)
    idx = d.get("indices") or d.get("triangles")
    if not idx: continue
    topo[o["guid"]] = {"name": o["name"], "idx": [idx[i:i+3] for i in range(0, len(idx), 3)]}
print("with topology", len(topo), flush=True)
def area(p, t):
    (x0,y0),(x1,y1),(x2,y2) = p[t[0]], p[t[1]], p[t[2]]
    return (x1-x0)*(y2-y0) - (y1-y0)*(x2-x0)
import ep01_lib as E
poses = []
import ep34_lib as L
for k in sys.argv[2].split(","):
    D = L.CLIPS[k][3]
    for f in range(int(round(D*30))):
        poses.append({"name": f"{k}_f{f:04d}", "parameters": L.params(k, f/30)})
guids = list(topo)
ref = {}
r0 = amp.call("cubism_native_evaluate", {"document_uid":DOC,"object_guids":guids,"poses":[{"name":"ref","parameters":poses[0]["parameters"]}],"base_pose":"default"})
for o in r0["poses"][0]["objects"]:
    pts = o["canvas_positions"]; p = [(pts[i], pts[i+1]) for i in range(0, len(pts), 2)]
    ref[o["guid"]] = [area(p, t) for t in topo[o["guid"]]["idx"]]
inv_total = deg_total = 0; rows = []
for s in range(0, len(poses), 15):
    data = amp.call("cubism_native_evaluate", {"document_uid":DOC,"object_guids":guids,"poses":poses[s:s+15],"base_pose":"default"})
    for p in data["poses"]:
        issues = []; minr = 1e30
        for o in p["objects"]:
            if o.get("opacity", 1) < .01: continue
            pts = o["canvas_positions"]; q = [(pts[i], pts[i+1]) for i in range(0, len(pts), 2)]
            inv = deg = 0
            for t, r in zip(topo[o["guid"]]["idx"], ref[o["guid"]]):
                if abs(r) <= .05: continue
                a = area(q, t); rat = a / r; minr = min(minr, rat)
                if rat < -.0001: inv += 1
                if abs(a) < 1e-4: deg += 1
            if inv or deg: issues.append({"name": topo[o["guid"]]["name"], "inverted": inv, "degenerate": deg})
            inv_total += inv; deg_total += deg
        rows.append({"name": p["name"], "minimum_area_ratio": minr, "issues": issues})
    print("audited", s + 15, flush=True)
res = {"model": sys.argv[3], "clips": sys.argv[2], "poses": len(rows), "meshes": len(topo), "inverted": inv_total, "degenerate": deg_total,
       "min_area_ratio": min(r["minimum_area_ratio"] for r in rows), "rows": rows}
json.dump(res, open(OUT + "/geometry-audit-" + sys.argv[3] + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("RESULT poses", len(rows), "inverted", inv_total, "degenerate", deg_total, "min_ratio", res["min_area_ratio"])
amp.p.kill()
