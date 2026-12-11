import sys, os, time, importlib.util
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py"); amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
import idle_lib as I
DOC = sys.argv[1]
for name in sys.argv[2].split(","):
    D = 6.0 if name.startswith("shrug") else 40.0
    d = f"C:/live2d-test/claude-work/idle/frames/{name}"; os.makedirs(d, exist_ok=True)
    for f in range(int(D*30)):
        path = f"{d}/f{f:04d}.png"
        if os.path.exists(path): continue
        amp.call("cubism_native_render_png", {"document_uid":DOC,"path":path,"width":1012,"height":1012,"base_pose":"default","parameters":I.params(name, f/30)})
        if f % 300 == 299: amp.call("cubism_native_release_renderers", {"document_uid":DOC}); time.sleep(2)
    amp.call("cubism_native_release_renderers", {"document_uid":DOC})
    print("done", name, flush=True); time.sleep(3)
amp.p.kill()
