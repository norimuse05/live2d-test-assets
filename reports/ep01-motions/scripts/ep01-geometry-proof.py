"""Prove bit-identical keyform geometry and opacity dominance before reducing repeated evaluations."""
import sys,json,asyncio,hashlib,struct
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python');import numpy as np
O=m.ROOT/'ep01-results'
async def main():
 async with m.client() as s:
  for model,path in [('front',O/'state.json'),('right',O/'side/right-state.json'),('left',O/'side/left-state.json')]:
   U=json.loads(path.read_text())['uid'];inv=await m.call(s,'objects',dict(document_uid=U));groups={};details={}
   for meta in inv['objects']:
    if meta['type']!='CArtMeshSource' or not meta['visible_in_hierarchy']:continue
    g=meta['guid'];o=await m.call(s,'object',dict(document_uid=U,object_guid=g));table={}
    for f in o['forms']:
     for keys in f['keys']:
      key=json.dumps(sorted(keys.items()),separators=(',',':'));table[key]=(np.asarray(f['positions'],dtype='<f4').tobytes(),float(f['opacity']))
    if not table:
     assert len(o['forms'])==1
     f=o['forms'][0];table['[]']=(np.asarray(f['positions'],dtype='<f4').tobytes(),float(f['opacity']))
    h=hashlib.sha256();h.update(o['parent_guid'].encode());h.update(np.asarray(o['indices'],dtype='<i4').tobytes());h.update(np.asarray(o['source_positions'],dtype='<f4').tobytes())
    for key,(positions,opacity) in sorted(table.items()):h.update(key.encode());h.update(positions)
    sha=h.hexdigest();groups.setdefault(sha,[]).append(g);active=[value[1] for key,value in table.items() if dict(json.loads(key)).get('ExExerciseActive')==1]
    details[g]=dict(name=o['name'],geometry_sha256=sha,parent_guid=o['parent_guid'],key_entries=len(table),hidden_at_exercise_active_1=bool(active) and max(abs(x) for x in active)<1e-8,opacities={k:v[1] for k,v in table.items()})
    print('PROOF',model,o['name'],flush=True)
   aliases=[]
   for sha,members in groups.items():
    canonical=None
    for candidate in sorted(members,key=lambda g:('_neutral_' not in details[g]['name'],g)):
     cop=details[candidate]['opacities']
     if all(all(details[g]['opacities'][k]<=cop[k]+1e-8 for k in cop) for g in members):canonical=candidate;break
    if canonical is None:
     remaining=set(members)
     while remaining:
      covers={candidate:[g for g in remaining if all(details[g]['opacities'][k]<=details[candidate]['opacities'][k]+1e-8 for k in details[candidate]['opacities'])] for candidate in remaining};chosen=max(remaining,key=lambda g:(len(covers[g]),'_neutral_' in details[g]['name']));covered=covers[chosen];aliases.append(dict(canonical=chosen,members=covered,geometry_sha256=sha,opacity_dominance=True));remaining.difference_update(covered)
    else:aliases.append(dict(canonical=canonical,members=members,geometry_sha256=sha,opacity_dominance=True))
   for d in details.values():del d['opacities']
   source=O/('secchan_ep01_'+model+'.cmo3');report=dict(model=model,document_uid=U,cmo3_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),proof='exact float32 keyform positions, source positions, topology, parent and parameter coordinates; canonical opacity >= every alias at all grid keys',full_visible_meshes=len(details),unique_geometry_groups=len(aliases),groups=aliases,objects=details)
   (O/'audit'/(model+'-geometry-equivalence.json')).write_text(json.dumps(report,indent=2));print('PROVEN GROUPS',model,len(details),len(aliases),flush=True)
asyncio.run(main())
