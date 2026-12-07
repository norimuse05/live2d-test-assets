"""Decode every encoded frame; make viewer-size movement and transition evidence."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('tmp/video-tools').resolve()));sys.path.insert(0,r'C:\live2d-test\tools\material-python')
import av
import numpy as np
from PIL import Image,ImageDraw,ImageFont
O=Path(r'C:\live2d-test\ep01-results');E=O/'evidence/encoded-video';E.mkdir(parents=True,exist_ok=True);V=O/'video/secchan_ep01_silent_1080p.mp4';index=json.loads((O/'motions/index.json').read_text());worst=json.loads((O/'audit/temporal-change-candidates.json').read_text());wanted={};font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',18);small_cases={'05_forward_raise':270,'04_wrists_grip':780,'08_knee_right':240,'08_knee_left':240,'09_heel_march':855,'10_cooldown':270};small_images={}
for seg in index:
 N=seg['preview_frames'];base=round(seg['global_start']*30)
 # Dense enough to read one cycle, hand departure/return, plus temporal outliers.
 times=[0,.5,1,2,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10,15,20,25,26,28,29,30,31,32,33,34,35,36,37,38,39,40,45,49,50,55,59]
 ids={min(N-1,round(t*30)) for t in times if t<=seg['duration']};ids.update(min(N-1,r['frame']) for r in worst[seg['name']]);ids.update(max(0,min(N-1,r['frame']-1)) for r in worst[seg['name']]);ids.add(N-1)
 if seg['name'] in small_cases:ids.add(small_cases[seg['name']])
 wanted[seg['name']]=dict(base=base,frames=sorted(ids),cells={})
needed={r['base']+f:(name,f) for name,r in wanted.items() for f in r['frames']};frame_map={r['global_frame']:r for r in json.loads((O/'audit/all-frame-map.json').read_text()) if not r['endpoint']};modelshas={m:hashlib.sha256((O/('secchan_ep01_'+m+'.cmo3')).read_bytes()).hexdigest() for m in ['front','right','left']};errors=[];container=av.open(str(V));streams=list(container.streams);stream_types=[s.type for s in streams];vs=container.streams.video[0];assert len(container.streams.audio)==0;assert vs.width==1920 and vs.height==1080;assert float(vs.average_rate)==30;count=0;last=-1
for frame in container.decode(video=0):
 assert frame.pts is not None
 sec=float(frame.pts*frame.time_base);assert abs(sec-count/30)<1e-4,(count,sec)
 if count in needed:
  name,f=needed[count];im=frame.to_image();thumb=im.resize((320,180),Image.Resampling.LANCZOS);wanted[name]['cells'][f]=thumb
  if small_cases.get(name)==f:small_images[name]=im.resize((640,360),Image.Resampling.LANCZOS)
  r=frame_map[count];expected=O/'video/composed'/(r['model']+'_'+modelshas[r['model']][:12])/(r['segment']+'_'+r['pose']+'.png');ref=Image.open(expected).convert('RGB');aa=np.asarray(im)[::4,::4].astype(np.int16);bb=np.asarray(ref)[::4,::4].astype(np.int16);mae=float(np.abs(aa-bb).mean());assert mae<4,(count,mae);errors.append(dict(global_frame=count,source_composed_image=str(expected),sampled_rgb_mean_absolute_error=mae))
  # Preserve same-frame full-size encoded before/after candidates for visual review.
  top=worst[name][0]['frame']
  if f in [max(0,top-1),min(top,wanted[name]['frames'][-1])]:im.save(E/(name+f'-frame-{f:05d}.png'))
 count+=1;last=sec
container.close();assert count==18000,(count,last)
for name,r in wanted.items():
 ids=r['frames'];assert len(r['cells'])==len(ids);sheet=Image.new('RGB',(1600,((len(ids)+4)//5)*210),'white');d=ImageDraw.Draw(sheet)
 for i,f in enumerate(ids):x=(i%5)*320;y=(i//5)*210;sheet.paste(r['cells'][f],(x,y+28));d.text((x+5,y+3),f'{name}  f{f} / {f/30:.2f}s',font=font,fill='black')
 sheet.save(E/(name+'-decoded-sequence.jpg'),quality=94);print('ENCODED CONTACT',name,len(ids),flush=True)
small=Image.new('RGB',(1920,780),'white');sd=ImageDraw.Draw(small)
for i,(name,f) in enumerate(small_cases.items()):x=i%3*640;y=i//3*390;small.paste(small_images[name],(x,y+28));sd.text((x+8,y+3),name+' / 640x360',font=font,fill='black')
small.save(E/'small-display-360p-sheet.jpg',quality=95)
report=dict(status='DECODE_PASS_VISUAL_REVIEW_SEPARATE',file=V.name,sha256=hashlib.sha256(V.read_bytes()).hexdigest(),bytes=V.stat().st_size,width=1920,height=1080,fps=30,decoded_frames=count,last_timestamp=last,duration_seconds=count/30,audio_streams=0,stream_types=stream_types,selected_visual_frames=sum(len(r['frames']) for r in wanted.values()),maximum_sampled_rgb_mean_absolute_error=max(r['sampled_rgb_mean_absolute_error'] for r in errors),source_frame_checks=errors,method='All encoded frames decoded with timestamp checks; selected frames compared against their intended composed PNG (lossy-codec tolerance, not pixel equality); dense movement/transition contact sheets plus alpha-change outliers; visual judgement separate')
(O/'audit/encoded-video-verification.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='source_frame_checks'}),flush=True)
