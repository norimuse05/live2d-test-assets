import json, subprocess, threading
PY = "C:/live2d-test/native-mcp/Cubism53-Native-MCP/runtime/python/python.exe"
p = subprocess.Popen([PY,"-B","C:/live2d-test/native-mcp/Cubism53-Native-MCP/app/launcher.py","serve","--profile-file","C:/live2d-test/config/Cubism53MCP/profiles/default/settings.json"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
_n = [0]
def rpc(m, a=None):
    _n[0] += 1
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":_n[0],"method":m,"params":a or {}})+"\n"); p.stdin.flush()
    while True:
        l = p.stdout.readline()
        if not l: raise RuntimeError("mcp closed")
        r = json.loads(l)
        if r.get("id") == _n[0]: return r
def call(name, a):
    r = rpc("tools/call", {"name":name,"arguments":a}); 
    if "result" not in r: raise RuntimeError(str(r)[:500])
    t = r["result"]["content"][0]["text"]
    if r["result"].get("isError"): raise RuntimeError(name+": "+t[:500])
    try: return json.loads(t)
    except Exception: return t
rpc("initialize", {"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"ep07","version":"1"}})
p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n"); p.stdin.flush()
def render(doc, path, params, size=1012):
    return call("cubism_native_render_png", {"document_uid":doc,"path":path,"width":size,"height":size,"base_pose":"default","parameters":params})
