import json, subprocess, sys
PY = "C:/live2d-test/native-mcp/Cubism53-Native-MCP/runtime/python/python.exe"
ARGS = ["-B", "C:/live2d-test/native-mcp/Cubism53-Native-MCP/app/launcher.py", "serve",
        "--profile-file", "C:/live2d-test/config/Cubism53MCP/profiles/default/settings.json"]
# usage: mcpcall.py calls.json   (list of [toolname, {args}])
calls = json.load(open(sys.argv[1], encoding="utf-8"))
p = subprocess.Popen([PY] + ARGS, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
def send(o): p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()
def wait(i):
    while True:
        line = p.stdout.readline()
        if not line: return None
        m = json.loads(line)
        if m.get("id") == i: return m
send({"jsonrpc":"2.0","id":0,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"cli","version":"1"}}})
wait(0)
send({"jsonrpc":"2.0","method":"notifications/initialized"})
for n,(name,a) in enumerate(calls, start=1):
    send({"jsonrpc":"2.0","id":n,"method":"tools/call","params":{"name":name,"arguments":a}})
    r = wait(n)
    print("=== " + name)
    if r and "result" in r:
        for c in r["result"].get("content", []):
            txt = c.get("text", c.get("type"))
            if len(sys.argv) > 2:
                open(sys.argv[2] + "." + str(n) + ".json", "w", encoding="utf-8").write(txt)
            print(txt[:6000])
    else:
        print(json.dumps(r, ensure_ascii=False)[:3000])
p.kill()
