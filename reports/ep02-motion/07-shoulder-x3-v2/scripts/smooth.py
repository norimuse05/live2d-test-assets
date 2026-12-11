import importlib.util, sys, os
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
SP = "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/"
amp = load("amp_lib", SP + "amp_lib.py"); cv = load("curves_lib", SP + "curves_lib.py")
K = float(sys.argv[1]); PASSES = int(sys.argv[2]); TAG = sys.argv[3]
OUT = "C:/live2d-test/claude-work/shoulder-amp/v2/smooth"; os.makedirs(OUT, exist_ok=True)
NX, NY = 15, 16
forms = amp.snap["WARP"]
d = [f for f in forms if f["keys"][0]["ExShoulderCircleX"]==0 and f["keys"][0]["ExShoulderCircleY"]==0][0]["positions"]
def blur(field):
    out = []
    for j in range(NY):
        for i in range(NX):
            acc = 0; w = 0
            for dj in (-1,0,1):
                for di in (-1,0,1):
                    ii, jj = i+di, j+dj
                    if 0 <= ii < NX and 0 <= jj < NY:
                        ww = 2 if (di==0 and dj==0) else 1
                        acc += field[jj*NX+ii]*ww; w += ww
            out.append(acc/w)
    return out
for f in forms:
    kk = f["keys"][0]
    if kk["ExShoulderCircleX"]==0 and kk["ExShoulderCircleY"]==0: continue
    dx = [f["positions"][2*i]-d[2*i] for i in range(NX*NY)]; dy = [f["positions"][2*i+1]-d[2*i+1] for i in range(NX*NY)]
    for _ in range(PASSES): dx = blur(dx); dy = blur(dy)
    pos = []
    for i in range(NX*NY): pos += [d[2*i]+K*dx[i], d[2*i+1]+K*dy[i]]
    amp.call("cubism_native_set_form_positions", {"document_uid":amp.DOC,"object_guid":amp.WARP,"form_guid":f["guid"],"positions":pos,"compact":True})
for fr in range(0, 240, 30):
    amp.call("cubism_native_render_png", {"document_uid":amp.DOC,"path":f"{OUT}/{TAG}_f{fr:03d}.png","width":1012,"height":1012,"base_pose":"default","parameters":cv.params(8 + fr/30.0)})
amp.call("cubism_native_release_renderers", {"document_uid":amp.DOC})
print("done", TAG)
amp.p.kill()
