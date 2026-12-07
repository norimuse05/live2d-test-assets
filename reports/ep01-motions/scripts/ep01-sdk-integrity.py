import json,hashlib,shutil
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');index=json.loads((O/'motions/index.json').read_text());results=[]
for model in ['front','right','left']:
 root=O/'sdk'/model;motions=root/'motions';motions.mkdir(exist_ok=True);entries=[];normal=[]
 for row in index:
  if row['model']!=model:continue
  raw=O/'motions'/row['motion3'];data=json.loads(raw.read_text());duration=row['duration'];old=data['Meta']['Duration'];segments=points=0
  for curve in data['Curves']:
   src=curve['Segments'];parts=[];i=2
   while i<len(src):
    code=src[i];count=7 if code==1 else 3;parts.append(src[i:i+count]);i+=count
   assert i==len(src)
   if parts and parts[-1][-2]>duration+1e-5:
    last=parts.pop();prev=parts[-1][-2:] if parts else src[:2];assert last[0] in [0,2,3] and abs(last[-1]-prev[-1])<1e-5 and abs(prev[0]-duration)<1e-5,(row['name'],curve['Id'],last,prev)
   curve['Segments']=src[:2]+[x for p in parts for x in p];segments+=len(parts);points+=1+sum(3 if p[0]==1 else 1 for p in parts)
  data['Meta'].update(Duration=duration,Loop=False,CurveCount=len(data['Curves']),TotalSegmentCount=segments,TotalPointCount=points)
  dest=motions/raw.name;dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n');entries.append(dict(File='motions/'+dest.name,FadeInTime=0,FadeOutTime=0));normal.append(dict(name=row['name'],native_duration=old,normalized_duration=duration,action='only redundant terminal hold removed if present; original Native file retained'))
 modelpath=root/('secchan_ep01_'+model+'.model3.json');modeldata=json.loads(modelpath.read_text());modeldata['FileReferences']['Motions']={'EP01':entries};modelpath.write_text(json.dumps(modeldata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n');refs=modeldata['FileReferences'];paths=[refs['Moc']]+refs['Textures']+[r['File'] for r in entries]
 for path in paths:assert (root/path).is_file(),path
 moc=root/refs['Moc'];assert moc.read_bytes()[:4]==b'MOC3'
 results.append(dict(model=model,moc_header='MOC3',native_sdk_export=True,model3_references_resolve=True,normalization=normal,files=[dict(path=p,bytes=(root/p).stat().st_size,sha256=hashlib.sha256((root/p).read_bytes()).hexdigest()) for p in paths],independent_sdk_playback='not yet tested; export/reference checks alone do not verify independent playback'))
(O/'audit/sdk-integrity.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print('SDK FILE INTEGRITY',len(results),flush=True)
