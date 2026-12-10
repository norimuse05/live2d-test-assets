exec(open('tmp/ep04-common.py',encoding='utf-8').read())
import math
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def stretch(t):
 q=smooth(t/4) if t<4 else 1 if t<5 else smooth((9-t)/4)
 p=dict(read(B/'base.json'));w=smooth((q-.25)/.75)
 p.update(ExHandsLap=1-smooth(q/.22),ExExerciseActive=1 if q<.25 else 0,ExArmArtR=4,ExArmArtL=4,ExArmRaiseR=30*w,ExArmRaiseL=30*w,ExElbowR=0,ExElbowL=0,ExTrialAnkleCircleR=0)
 return {k:round(v,3) for k,v in p.items()}
def ankle(t):return dict(read(B/'base.json'),ExMarchR=.5,ExAnkleR=0,ExTrialAnkleCircleR=round(t/4,6))
async def main():
 motions=B/'motions';motions.mkdir(exist_ok=True);mapping={};unique={};allrows={};audit={};inv=read(B/'inventory.json')
 vis=[o for o in inv['objects'] if o['type']=='CArtMeshSource' and o.get('visible') and o.get('visible_in_hierarchy')];idx={};names={o['guid']:o['name'] for o in vis}
 async with m.client() as s:
  for i,o in enumerate(vis):
   obj=await raw(s,'object',dict(document_uid=U,object_guid=o['guid']));idx[o['guid']]=np.array(obj['indices']).reshape(-1,3)
   if o['name'] in ['foot_r','foot_l']:put(B/'objects'/(o['name']+'-candidate.json'),obj)
  ref=(await raw(s,'evaluate',dict(document_uid=U,object_guids=list(idx),poses=[dict(name='base',parameters=dict(read(B/'base.json'),ExTrialAnkleCircleR=0))],base_pose='default')))['poses'][0]
  areas={}
  def area(x,tri):
   q=x[tri];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
  for o in ref['objects']:areas[o['guid']]=area(np.array(o['canvas_positions']).reshape(-1,2),idx[o['guid']])
  for scene,seconds,fn in [('stretch',9,stretch),('ankle',4,ankle)]:
   planned=[dict(name=f'f{f:04d}',parameters=fn(f/30)) for f in range(seconds*30+1)];allrows[scene]=planned
   # Native timeline readback is the source of final render poses.
   sc=await m.call(s,'create_animation_scene',dict(model_document_uid=U,name='ep04_trial_'+scene,fps=30,duration_frames=len(planned)));aid=sc['document_uid'];tr=sc['model_track_guid'];step={'ExExerciseActive','ExArmArtR','ExArmArtL'}
   edits=[dict(track_guid=tr,parameter_id=pid,keys=[dict(frame=f,value=p['parameters'][pid],interpolation='step' if pid in step else 'linear') for f,p in enumerate(planned)]) for pid in planned[0]['parameters']]
   await m.call(s,'batch_edit_timeline',dict(document_uid=aid,edits=edits));err=0
   for pid in planned[0]['parameters']:
    got=await raw(s,'sample_timeline_parameters',dict(document_uid=aid,track_guid=tr,parameter_id=pid,frames=list(range(len(planned)))))
    for row in got['samples']:
     f=row['frame'];err=max(err,abs(row['value']-planned[f]['parameters'][pid]));planned[f]['parameters'][pid]=row['value']
   await m.call(s,'save_as_new',dict(document_uid=aid,path=str(motions/(scene+'.can3'))));await m.call(s,'export_motion3',dict(document_uid=aid,track_guid=tr,path=str(motions/(scene+'.motion3.json'))));await m.call(s,'close_saved',dict(document_uid=aid,wait_seconds=20))
   put(motions/(scene+'-poses.json'),planned);mapping[scene]=[];geom=[];bad=[];minimum=1;maxother=0;refxy={o['guid']:np.array(o['canvas_positions']).reshape(-1,2) for o in ref['objects']}
   for i in range(0,len(planned),12):
    ev=await raw(s,'evaluate',dict(document_uid=U,object_guids=list(idx),poses=planned[i:i+12],base_pose='default'))
    for row in ev['poses']:
     f=int(row['name'][1:]);nvis=0
     for o in row['objects']:
      g=o['guid'];x=np.array(o['canvas_positions']).reshape(-1,2)
      if scene=='ankle' and names[g] not in ['foot_r','shin_r','thigh_r']:maxother=max(maxother,float(np.linalg.norm(x-refxy[g],axis=1).max())*1019/1792)
      if o['opacity']<.99:continue
      ar=area(x,idx[g]);base=areas[g];ok=np.abs(base)>1e-6;rat=ar[ok]/base[ok];minimum=min(minimum,float(rat.min()))
      if np.any(rat<=0):bad.append(dict(frame=f,object=names[g],inverted=int((rat<0).sum()),degenerate=int((rat==0).sum())))
      nvis+=1
     geom.append(row)
    print('GEOMETRY',scene,min(i+12,len(planned)),len(planned),flush=True)
   (B/(scene+'-geometry.json.gz')).write_bytes(gzip.compress(json.dumps(geom,separators=(',',':')).encode()))
   audit[scene]=dict(frames=seconds*30,endpoint_samples=len(planned),native_readback_max_error=err,visible_inverted_or_degenerate_candidates=bad,minimum_signed_area_ratio=minimum,other_body_max_displacement_1080p=maxother if scene=='ankle' else None)
   for p in planned:
    name='p_'+digest(p['parameters'])[:24];unique[name]=dict(name=name,parameters=p['parameters']);mapping[scene].append(name)
  put(B/'cycle-audit.json',audit);put(B/'frame-map.json',mapping);put(B/'unique-poses.json',list(unique.values()));index={}
  for i in range(0,len(unique),45):
   ps=list(unique.values())[i:i+45];dest=B/'renders'/f'b{i:04d}';await render(s,U,dest,ps,1024);await m.call(s,'release_renderers',dict(document_uid=U))
   for p in ps:index[p['name']]=str(dest/(p['name']+'.png'))
   put(B/'render-index-progress.json',index);print('RENDERS',min(i+45,len(unique)),len(unique),flush=True)
  put(B/'render-index.json',index)
  meta=await m.call(s,'export_mesh_texture',dict(document_uid=U,object_guid=next(o['guid'] for o in vis if o['name']=='foot_r'),path=str(B/'foot_r-after.png')))
  put(B/'source-preservation.json',dict(source=str(SOURCE),source_sha256=sha(SOURCE),source_unchanged=sha(SOURCE)=='fc8cf7a7aa0013223e75d28d54d205deb2a395fcf6c15bbeb2232311178fd3ce',foot_texture_unchanged=Image.open(B/'foot_r.png').tobytes()==Image.open(B/'foot_r-after.png').tobytes(),foot_topology_unchanged=read(B/'objects/foot_r.json')['indices']==read(B/'objects/foot_r-candidate.json')['indices'],background_sha256=sha(BG)))
 print('CYCLES COMPLETE',json.dumps(audit),flush=True)
asyncio.run(main())
