# three passes per clip: full / no forearms+hands / forearms+hands only (wrist caps off, as ball-press-6s)
import sys, os, time
sys.path.insert(0, "C:/live2d-test/claude-work/ep07pc/scripts")
import cubmcp as mcp, ep07_motion as M
DOC = "54ecd21f5da2449d9db745a742765ea5"
CAPS = ["96540ff7-9b81-4efa-bb79-c6b169cfcf15","d435daee-a9fe-4eeb-9a04-de8c69b5ae50"]
ARMS = ["b655cac2-4a31-4e00-b33d-3d52d9fda3c2","372c60be-5f07-404f-bb7c-7c7728f75e59","e070921b-32db-4c10-976d-791f2e0c6486","14523c1d-a7a2-48c6-abf8-de3b6d5e3791","b1ee77f8-922e-433e-aa7a-0edf89c9f816","a47287d0-ff34-4ace-b916-7cf024c01566","f01ba7a1-f6f7-4733-b662-2e4122c05a1a","659bd86d-2419-4ff0-b0f9-a7c95fd915cd","3f8516d5-300e-4cc6-bc48-53ce43209e97","a3f3e8c6-e44e-4398-b80f-feb8b2dbd53a"]
objs = mcp.call("cubism_native_objects", {"document_uid":DOC,"sections":["objects"]})["objects"]
vis = [o["guid"] for o in objs if "Mesh" in o["type"] and o.get("visible", True)]
def show(gs, v):
    for g in gs: mcp.call("cubism_native_set_visibility", {"document_uid":DOC,"object_guid":g,"visible":v})
def run(layer):
    for n in ("ball-in-3s","ball-out-3s"):
        d = f"C:/live2d-test/claude-work/ep07pc/frames/{n}"; os.makedirs(d, exist_ok=True)
        for f in range(90):
            q = f"{d}/{layer}{f:04d}.png"
            if not os.path.exists(q): mcp.render(DOC, q, M.params(n, f/30))
    mcp.call("cubism_native_release_renderers", {"document_uid":DOC}); print("done", layer, flush=True); time.sleep(2)
run("full")
for layer, hide in (("noarms", ARMS+CAPS), ("arms", [g for g in vis if g not in ARMS])):
    hide = [g for g in hide if g in vis]; print("hide", len(hide), flush=True)
    try: show(hide, False); run(layer)
    finally: show(hide, True)
mcp.render(DOC, "C:/live2d-test/claude-work/ep07pc/test/after.png", M.params("ball-in-3s", 0))
mcp.p.kill(); print("ALLDONE")
