"""Prove unchanged render dependencies before reusing the R5 body geometry audit."""
import sys,json,asyncio,hashlib,gzip
sys.path.insert(0,r'C:\live2d-test');import model_work as m
O=m.ROOT/'ep01-results'
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
async def capture(s,U):
 inv=await m.call(s,'objects',dict(document_uid=U));meta={o['guid']:o for o in inv['objects']};visible={g for g,o in meta.items() if o['type']=='CArtMeshSource' and o['visible_in_hierarchy']};needed=set(visible);todo=list(needed)
 while todo:
  g=todo.pop()
  for p in ['parent_guid','parent_part_guid']:
   parent=meta[g].get(p)
   if parent in meta and parent not in needed:needed.add(parent);todo.append(parent)
 data={}
 for g in sorted(needed):data[g]=await m.call(s,'object',dict(document_uid=U,object_guid=g,geometry=True))
 return dict(objects=data,visible_meshes=sorted(visible),parameters=inv['parameters'])
async def main():
 U=json.loads((O/'state.json').read_text())['uid'];beforepath=O/'secchan_ep01_front.cmo3';afterpath=O/'backups/ep01_step48_hand_moment_retarget.cmo3';assert beforepath.exists() and afterpath.exists()
 async with m.client() as s:
  old=await m.call(s,'open_project',dict(path=str(beforepath),wait_seconds=30));oldU=old['document_uid'];assert oldU!=U
  try:a=await capture(s,oldU);b=await capture(s,U)
  finally:await m.call(s,'close_saved',dict(document_uid=oldU,wait_seconds=30))
 assert a['visible_meshes']==b['visible_meshes'];assert a['parameters']==b['parameters'];assert a['objects'].keys()==b['objects'].keys();changed=[g for g in a['objects'] if digest(a['objects'][g])!=digest(b['objects'][g])];allowed={r['warp'] for r in json.loads((O/'audit/flat-hand-art.json').read_text())};assert set(changed)<=allowed,[(g,a['objects'][g]['name']) for g in changed if g not in allowed]
 affected=[]
 for g in b['visible_meshes']:
  p=g;seen=set()
  while p in b['objects'] and p not in seen:
   if p in changed:affected.append(g);break
   seen.add(p);p=b['objects'][p].get('parent_guid')
 assert len(affected)==10,(len(changed),len(affected));proof=dict(status='PASS',before_cmo3_sha256=hashlib.sha256(beforepath.read_bytes()).hexdigest(),after_cmo3_sha256=hashlib.sha256(afterpath.read_bytes()).hexdigest(),method='full Native numeric object records for every visible ArtMesh, all ancestor deformers and Parts; parameter definitions and visibility identical; only 10 declared hand-plane keyform objects differ',checked_objects=len(a['objects']),visible_meshes=len(a['visible_meshes']),changed_objects=[dict(guid=g,name=b['objects'][g]['name'],before_sha256=digest(a['objects'][g]),after_sha256=digest(b['objects'][g])) for g in changed],affected_art_meshes=[dict(guid=g,name=b['objects'][g]['name']) for g in affected],unchanged_art_meshes=len(a['visible_meshes'])-len(affected))
 with gzip.open(O/'audit/r5-r6-native-dependency-snapshots.json.gz','wt',encoding='utf-8') as f:json.dump(dict(before=a,after=b),f)
 (O/'audit/r5-r6-dependency-proof.json').write_text(json.dumps(proof,indent=2));print('PROVEN HAND-ONLY CHANGE',proof['checked_objects'],'objects;',len(changed),'hand warps;',proof['unchanged_art_meshes'],'unaffected meshes',flush=True)
asyncio.run(main())
