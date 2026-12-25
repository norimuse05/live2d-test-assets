# p1_render.py name[,name] [frame,frame]  : render figure PNGs (transparent), log ms/frame
import sys, os, time, json
sys.path.insert(0, "C:/live2d-test/claude-work/stockpile/scripts")
import p1_lib as P
import cubmcp as mcp
ROOT="C:/live2d-test/claude-work/stockpile"
docs=json.load(open(ROOT+"/docs.json"))
for n in sys.argv[1].split(","):
    c=P.P1[n]; D,m=P.L.CLIPS[c][3:5]
    zoom="feet" in n; size=(4096 if m=="front" else 3613) if zoom else 1012
    d=f"{ROOT}/frames/{n}"; os.makedirs(d,exist_ok=True)
    fs=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(int(D*30))
    t0=time.time(); k=0
    for f in fs:
        q=f"{d}/f{f:04d}.png"
        if os.path.exists(q): continue
        mcp.render(docs[m],q,P.params(c,f/30),size); k+=1; time.sleep(0.05)
    t=time.time()-t0; t1=time.time()
    mcp.call("cubism_native_release_renderers",{"document_uid":docs[m]})
    print(json.dumps({"clip":n,"size":size,"rendered":k,"sec":round(t,1),"sec_per_frame":round(t/max(k,1),3),"release_sec":round(time.time()-t1,2)}),flush=True)
    time.sleep(2)
mcp.p.kill()
