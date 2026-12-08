exec(open('tmp/mr2-common.py',encoding='utf-8').read())
import shutil
async def main():
 states=read(O/'stage1r3-state.json');progress=read(O/'stage1r3/progress.json');art=read(O/'chair-art-v3/manifest.json');out=O/'stage1r3b';out.mkdir(exist_ok=True);u=states['front'];r=next(r for r in progress['front']['new_chairs'] if r['name']=='yeswood_front_back')
 async with m.client() as s:
  response=await m.call(s,'replace_mesh_texture',dict(document_uid=u,object_guid=r['guid'],path=r['png']));put(out/'texture-replacement.json',response)
  originals=read(O/'snapshots/before-chair/front/index.json')['inventory']['objects'];originals=[o for o in originals if 'chair' not in o['name'].lower()];after=await snapshot(s,u,'front','after-chair-color-final',originals);assert digest(after)==digest(read(O/'snapshots/before-chair/front/index.json')['objects'])
  path=out/'secchan_round2_step01_color_final_front.cmo3';await m.call(s,'save_as_new',dict(document_uid=u,path=str(path)));progress['front'].update(path=str(path),sha256=sha(path))
  progress['front']['poses'].append(dict(name='chair_grip_heel_up',parameters={'ExExerciseActive':1,'ExHandsLap':.35,'ExArmArtR':0,'ExArmArtL':0,'ExHeelUpR':1,'ExHeelUpL':1}))
  await render(s,u,O/'renders/chair-shadow-v3b-front',progress['front']['poses']);chair=(await m.call(s,'create_blank_project',dict(width=1792,height=1792)))['document_uid']
  for i,a in enumerate(art['front']['layers']):await m.call(s,'import_png',dict(document_uid=chair,name=a['name'],path=a['png'],affine=a['affine'],draw_order=90+i))
  await m.call(s,'save_as_new',dict(document_uid=chair,path=str(out/'audit_chair_only_front.cmo3')));await render(s,chair,O/'renders/chair-shadow-v3b-underlay-front',[dict(name='chair_only',parameters={})]);await m.call(s,'close_saved',dict(document_uid=chair,wait_seconds=15));await m.call(s,'release_renderers',dict(document_uid=u))
 for model in ['right','left']:
  for prefix in ['chair-shadow-v3-','chair-shadow-v3-underlay-']:shutil.copytree(O/'renders'/(prefix+model),O/'renders'/(prefix.replace('v3','v3b')+model),dirs_exist_ok=True)
 put(out/'progress.json',progress);put(O/'stage1r3b-state.json',states);print('FINAL CHAIR COLOR READY',flush=True)
asyncio.run(main())
