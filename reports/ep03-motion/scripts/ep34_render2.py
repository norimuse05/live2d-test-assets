import sys, os, time, importlib.util
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py"); amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
import ep34_lib as L
DOC = sys.argv[1]; SIZE = int(os.environ.get("SIZE", "1012")); ROOT = os.environ.get("ROOT", "C:/live2d-test/claude-work/ep34/frames")
for n in sys.argv[2].split(","):
    D = L.CLIPS[n][3]; d = f"{ROOT}/{n}"; os.makedirs(d, exist_ok=True)
    for f in range(int(round(D*30))):
        p = f"{d}/f{f:04d}.png"
        if not os.path.exists(p): amp.call("cubism_native_render_png", {"document_uid":DOC,"path":p,"width":SIZE,"height":SIZE,"base_pose":"default","parameters":(L.params_zoom if os.environ.get("ZOOM") else L.params)(n, f/30)})
    amp.call("cubism_native_release_renderers", {"document_uid":DOC}); print("done", n, flush=True); time.sleep(3)
amp.p.kill()
