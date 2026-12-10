exec(open('tmp/mr2-common.py',encoding='utf-8').read())
B=Path(r'C:\live2d-test\ep01-v3-breath-fix');T=Path(r'C:\live2d-test\ep01-v3-retiming');OUT=REPO/'reports/ep01-v3-breath-fix'
@m.asynccontextmanager
async def breath_client():
 p=m.StdioServerParameters(command=str(m.ROOT/'native-mcp/Cubism53-Native-MCP/runtime/python/python.exe'),args=['-B',str(m.ROOT/'native-mcp/Cubism53-Native-MCP/app/launcher.py'),'serve','--profile-file',str(m.ROOT/'config/Cubism53MCP/profiles/default/settings.json')],env={'CUBISM53_EDITOR_PID':'21832'})
 async with m.stdio_client(p) as (r,w):
  async with m.ClientSession(r,w) as s:
   await s.initialize();yield s
m.client=breath_client
