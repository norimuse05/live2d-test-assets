import sys, os, time
sys.path.insert(0, "C:/live2d-test/claude-work/ep07pc/scripts")
import cubmcp as mcp, ep07_motion as M
DOC = sys.argv[1]; stills = len(sys.argv) > 3
for n in sys.argv[2].split(","):
    d = "C:/live2d-test/claude-work/ep07pc/" + ("test" if stills else "frames/"+n); os.makedirs(d, exist_ok=True)
    fs = [int(x) for x in sys.argv[3].split(",")] if stills else range(M.CLIPS[n][0]*30)
    for f in fs:
        q = f"{d}/{n+'-' if stills else ''}f{f:04d}.png"
        if stills or not os.path.exists(q): mcp.render(DOC, q, M.params(n, f/30))
    mcp.call("cubism_native_release_renderers", {"document_uid":DOC}); print("done", n, flush=True); time.sleep(2)
mcp.p.kill()
