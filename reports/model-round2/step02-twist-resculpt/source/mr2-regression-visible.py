exec(open('tmp/mr2-common.py',encoding='utf-8').read())
stage=sys.argv[1];baseline_stage=read(O/f'stage{stage}'/'ep01-regression-summary.json').get('baseline_stage','1r3b');report={};backgrounds={'wall':[80,60,40],'floor':[56,42,28],'white':[255,255,255],'black':[0,0,0]}
for model in ['front','right','left']:
 baseline={r['name']:r['image'] for r in read(O/f'stage{baseline_stage}'/f'{model}-unique-poses.json')};rows=read(O/f'stage{stage}'/f'{model}-unique-poses.json');out=[]
 for r in rows:
  row=dict(name=r['name'],raw_RGBA_max_difference=r['maximum_channel_difference'],raw_RGBA_different_pixels=r['difference_pixels'],backgrounds={})
  if r['difference_pixels']:
   a=np.array(Image.open(r['image']).convert('RGBA'),dtype=np.int32);b=np.array(Image.open(baseline[r['name']]).convert('RGBA'),dtype=np.int32);mask=np.any(a!=b,axis=2)&((a[:,:,3]>0)|(b[:,:,3]>0));a=a[mask];b=b[mask]
   for name,c in backgrounds.items():
    c=np.array(c);aa=(a[:,:3]*a[:,3:4]+c*(255-a[:,3:4])+127)//255;bb=(b[:,:3]*b[:,3:4]+c*(255-b[:,3:4])+127)//255;delta=np.max(abs(aa-bb),axis=1);row['backgrounds'][name]=dict(maximum=int(delta.max(initial=0)),different_pixels=int(np.count_nonzero(delta)),pixels_over_2=int(np.count_nonzero(delta>2)))
  else:row['backgrounds']={n:dict(maximum=0,different_pixels=0,pixels_over_2=0) for n in backgrounds}
  out.append(row)
 summary={n:dict(maximum=max(r['backgrounds'][n]['maximum'] for r in out),different_pixels=sum(r['backgrounds'][n]['different_pixels'] for r in out),pixels_over_2=sum(r['backgrounds'][n]['pixels_over_2'] for r in out)) for n in backgrounds};report[model]=dict(unique_poses=len(rows),composite_differences=summary,rows=out);print('VISIBLE REGRESSION',stage,model,summary,flush=True)
put(O/f'stage{stage}'/'ep01-visible-regression.json',dict(stage=stage,baseline_stage=baseline_stage,method='Composited RGB at the 896x896 Native proof resolution. Source RGBA is composited over wall, floor, white and black using alpha. Alpha-zero RGB is not visible color. All poses are actual new-model rerenders, not inferred geometry.',models=report))
