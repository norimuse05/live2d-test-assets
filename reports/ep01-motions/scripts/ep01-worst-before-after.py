import sys,json,asyncio,hashlib
sys.path.insert(0,r'C:\live2d-test');import model_work as m
sys.path.insert(0,r'C:\live2d-test\tools\material-python')
from PIL import Image,ImageDraw,ImageFont
O=m.ROOT/'ep01-results';A=O/'audit';E=O/'evidence/r4-r5-worst-comparison';E.mkdir(parents=True,exist_ok=True)
async def main():
 index=json.loads((O/'motions/index.json').read_text());worst=json.loads((A/'temporal-change-candidates.json').read_text());unique={p['name']:p for p in json.loads((A/'front-unique-poses.json').read_text())};records=[];poses=[]
 for seg in index:
  if seg['model']!='front':continue
  row=worst[seg['name']][0];f=row['frame'];old=json.loads((O/'revisions/r4/motions'/seg['poses']).read_text())[f]['parameters'];new=json.loads((O/'motions'/seg['poses']).read_text())[f]['parameters'];error=max(abs(v-new[k]) for k,v in old.items());assert error<1e-8,(seg['name'],f,error);name=seg['name']+f'_f{f:05d}';poses.append(dict(name=name,parameters=old));records.append(dict(segment=seg['name'],frame=f,global_frame=row['global_frame'],global_seconds=row['global_frame']/30,common_control_difference=error,added_internal_controls={k:v for k,v in new.items() if k not in old},public_controls={k:v for k,v in old.items() if k.startswith('Ex') or k.startswith('ParamAngle')},comparison_name=name,after_image=unique[row['pose']]['image'],alpha_change_from_previous_px=row['alpha_change_from_previous_px']))
 async with m.client() as s:
  d=await m.call(s,'open_project',dict(path=str(O/'revisions/r4/secchan_ep01_front_r4.cmo3'),wait_seconds=30));U=d['document_uid'];directory=O/'renders/r4-worst-frame-comparison';await m.job(s,await m.call(s,'render_pose_set',dict(document_uid=U,directory=str(directory),poses=poses,base_pose='default',request_id='ep01-r4-worst-frame-comparison',width=1024,height=1024)));await m.call(s,'close_saved',dict(document_uid=U,wait_seconds=30))
 font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',26)
 for r in records:
  before=directory/(r['comparison_name']+'.png');pair=Image.new('RGB',(2048,1080),'#f8f7f1');draw=ImageDraw.Draw(pair)
  for col,(label,path) in enumerate([('修正前 R4',before),('修正後 R6',r['after_image'])]):
   im=Image.open(path).convert('RGBA');bg=Image.new('RGBA',im.size,'#f8f7f1');bg.alpha_composite(im);pair.paste(bg.convert('RGB'),(col*1024,56));draw.text((col*1024+20,10),label+' / '+r['segment']+' / frame '+str(r['frame']),font=font,fill='#24392d')
  out=E/(r['comparison_name']+'.jpg');pair.save(out,quality=96);r['comparison_file']=str(out);r['before_png_rgba_sha256']=hashlib.sha256(Image.open(before).convert('RGBA').tobytes()).hexdigest();r['after_png_rgba_sha256']=hashlib.sha256(Image.open(r['after_image']).convert('RGBA').tobytes()).hexdigest()
 (A/'worst-before-after.json').write_text(json.dumps(dict(method='same segment/frame; unchanged public CAN3 values verified; R4 and R6 Native renders at 1024; additional R6 art/cover drivers listed explicitly; temporal alpha-change outliers are candidates, not an automatic visual pass',rows=records),ensure_ascii=False,indent=2));print('WORST SAME-FRAME COMPARISONS',len(records),flush=True)
asyncio.run(main())
