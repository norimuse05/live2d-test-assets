import asyncio,json,time
from pathlib import Path
from contextlib import asynccontextmanager
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(r'C:\live2d-test')
UID='b0f1f95086124210a3c0539bef8f0ec1'
@asynccontextmanager
async def client():
 p=StdioServerParameters(command=str(ROOT/'native-mcp/Cubism53-Native-MCP/runtime/python/python.exe'),args=['-B',str(ROOT/'native-mcp/Cubism53-Native-MCP/app/launcher.py'),'serve','--profile-file',str(ROOT/'config/Cubism53MCP/profiles/default/settings.json')])
 async with stdio_client(p) as (r,w):
  async with ClientSession(r,w) as s:
   await s.initialize();yield s
async def call(s,name,args={},label=None):
 r=await s.call_tool('cubism_native_'+name,args)
 d=r.structuredContent
 if d is None:
  try:d=json.loads(r.content[0].text)
  except:d=r.model_dump()
 (ROOT/'logs').mkdir(exist_ok=True)
 (ROOT/'logs'/f'{time.time_ns()}-{label or name}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 if r.isError:raise RuntimeError(str(d))
 return d
async def job(s,d):
 if 'job_id' not in d:return d
 while d.get('state') in ('queued','running'):
  await asyncio.sleep(.3);d=await call(s,'job_status',{'job_id':d['job_id']})
 if d.get('state')!='succeeded':raise RuntimeError(str(d))
 return d
async def render(s,directory,poses,request):
 return await job(s,await call(s,'render_pose_set',dict(document_uid=UID,directory=directory,poses=poses,request_id=request,width=560,height=1120)))
async def main():
 async with client() as s:
  d=await call(s,'objects',{'document_uid':UID})
  (ROOT/'objects-initial.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
  for o in d['objects']:
   if o['type']!='CArtMeshSource':continue
   result=await call(s,'auto_generate_mesh',dict(document_uid=UID,object_guid=o['guid'],preset='large' if o['name'] in ['face','eye_r','eye_l','mouth','nose','brow_r','brow_l'] else 'medium'))
   if 'job_id' in result:await job(s,result)
   print('MESH '+o['name'],flush=True)
  print(await call(s,'save_as_new',dict(document_uid=UID,path='granny_step02_mesh.cmo3')),flush=True)
  print(await render(s,'renders/step02',[dict(name='meshed',parameters={})],'step02-mesh'),flush=True)
if __name__=='__main__':asyncio.run(main())
