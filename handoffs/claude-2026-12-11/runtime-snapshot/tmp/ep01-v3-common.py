exec(open('tmp/mr2-common.py',encoding='utf-8').read())
# Select only the editor launched for this render task; leave other editors alone.
@m.asynccontextmanager
async def render_client():
 p=m.StdioServerParameters(command=str(m.ROOT/'native-mcp/Cubism53-Native-MCP/runtime/python/python.exe'),args=['-B',str(m.ROOT/'native-mcp/Cubism53-Native-MCP/app/launcher.py'),'serve','--profile-file',str(m.ROOT/'config/Cubism53MCP/profiles/default/settings.json')],env={'CUBISM53_EDITOR_PID':'27720'})
 async with m.stdio_client(p) as (r,w):
  async with m.ClientSession(r,w) as s:
   await s.initialize();yield s
m.client=render_client
