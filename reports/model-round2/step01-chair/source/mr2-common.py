import sys,json,asyncio,hashlib,gzip,time
from pathlib import Path
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\model-round2');E=Path(r'C:\live2d-test\ep01-results');REPO=Path(r'C:\live2d-test\assets')
def read(p):
 try:return json.loads(Path(p).read_text(encoding='utf-8-sig'))
 except UnicodeDecodeError:return json.loads(Path(p).read_text(encoding='cp932'))
def put(p,d):p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def kv(f):return {k:v for row in f['keys'] for k,v in row.items()}
async def raw(s,name,args):
 r=await s.call_tool('cubism_native_'+name,args)
 if r.isError:raise RuntimeError(str(r.content))
 return r.structuredContent if r.structuredContent is not None else json.loads(r.content[0].text)
async def snapshot(s,u,model,tag,originals=None,export_pixels=True):
 inv=await m.call(s,'objects',dict(document_uid=u));items=originals or [o for o in inv['objects'] if 'chair' not in o['name'].lower()];records=[];summaries=[];target=O/'snapshots'/tag/model;target.mkdir(parents=True,exist_ok=True)
 for i,o in enumerate(items):
  obj=await raw(s,'object',dict(document_uid=u,object_guid=o['guid']));records.append(obj);r=dict(guid=o['guid'],name=o['name'],type=o['type'],object_sha256=digest(obj))
  if export_pixels and o['type']=='CArtMeshSource':
   path=target/(o['guid']+'.png')
   if not path.exists():await m.call(s,'export_mesh_texture',dict(document_uid=u,object_guid=o['guid'],path=str(path)))
   im=Image.open(path).convert('RGBA');r.update(texture_rgba_sha256=hashlib.sha256(im.tobytes()).hexdigest(),texture_size=im.size)
  summaries.append(r)
  if i%35==0:print('SNAPSHOT',tag,model,i,len(items),flush=True)
 packed=json.dumps(records,separators=(',',':')).encode();(target/'objects.json.gz').write_bytes(gzip.compress(packed));put(target/'index.json',dict(objects=summaries,inventory=inv))
 return summaries
async def render(s,u,directory,poses,size=896):
 if (directory/'render-manifest.json').exists():return
 await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=u,directory=str(directory),poses=poses,base_pose='default',request_id='mr2_'+hashlib.sha256(str(directory).encode()).hexdigest()[:24],width=size,height=size)))
def composite(im,bg='#503C28'):
 im=im.convert('RGBA');b=Image.new('RGBA',im.size,bg);b.alpha_composite(im);return b.convert('RGB')
