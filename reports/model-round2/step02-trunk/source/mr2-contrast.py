exec(open('tmp/mr2-common.py',encoding='utf-8').read())
from scipy import ndimage as ndi
from collections import Counter
REV=sys.argv[1] if len(sys.argv)>1 else 'v2';CFG=read(sys.argv[2]) if len(sys.argv)>2 else {};T=Path(CFG['output_directory']) if CFG else O/('stage1r'+REV[1:]);V=T/'contrast';V.mkdir(exist_ok=True);R=REPO/'reviews/background-v2'
def luminance(rgb):
 v=np.asarray(rgb,dtype=float)/255;v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4);Y=v@np.array([.2126729,.7151522,.0721750]);f=np.where(Y>(6/29)**3,np.cbrt(Y),Y/(3*(6/29)**2)+4/29);return 116*f-16
old=REPO/'reviews/background-v1';a=np.array(Image.open(old/'prototype-frame-v1.png').convert('RGB'))[::4,::4].reshape(-1,3);b=np.array(Image.open(old/'prototype-frame-v1-yellowsim.png').convert('RGB'))[::4,::4].reshape(-1,3);M=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0]
def yellow(a):return np.clip(np.rint(np.c_[np.asarray(a).reshape(-1,3),np.ones(np.asarray(a).reshape(-1,3).shape[0])]@M),0,255).astype(np.uint8).reshape(np.asarray(a).shape)
fit=yellow(a);fiterror=abs(fit.astype(float)-b);out=dict(method='sRGB D65 L*. E1=abs(L*foreground-L*actual Native chair+room underlayer), E5=same after recovered yellow transform. Core masks eroded 1 pixel. Median and p5 reported; trim/seat exceptions kept separately. Character never hidden for underlay; separate Native chair-only model used.',yellow_affine=M.tolist(),yellow_fit_max_rgb_error=float(fiterror.max()),yellow_fit_mean_rgb_error=float(fiterror.mean()),frames=[])
font=ImageFont.truetype(r'C:\Windows\Fonts\YuGothB.ttc',24);sheets=[]
models=CFG['models'] if CFG else read(T/'progress.json')
for model,p in models.items():
 under=Image.open(p.get('underlay',O/'renders'/('chair-shadow-'+REV+'-underlay-'+model)/'chair_only.png')).convert('RGBA');size=1019 if model=='front' else 888;dest=(450,30) if model=='front' else ((503 if model=='right' else 809),98);under=under.resize((size,size),Image.Resampling.LANCZOS);ul=Image.new('RGBA',(1920,1080));ul.alpha_composite(under,dest);ua=np.array(ul)[:,:,3];bg=Image.open(R/'bg-livingroom-v2.png').convert('RGBA');underbg=bg.copy();underbg.alpha_composite(ul);underrgb=np.array(underbg.convert('RGB'));uy=yellow(underrgb);Lu=luminance(underrgb);Luy=luminance(uy)
 for pose in p['poses']:
  name=model+'-'+pose['name'];fg=Image.open(pose.get('image',O/'renders'/('chair-shadow-'+REV+'-'+model)/(pose['name']+'.png'))).convert('RGBA').resize((size,size),Image.Resampling.LANCZOS);layer=Image.new('RGBA',(1920,1080));layer.alpha_composite(fg,dest);fa=np.array(layer);actual=bg.copy();actual.alpha_composite(layer);rgb=np.array(actual.convert('RGB'));yrgb=yellow(rgb);L=luminance(rgb);Ly=luminance(yrgb);rr,gg,bb=[fa[:,:,c].astype(float) for c in range(3)];valid=fa[:,:,3]>250
  masks={'red':valid&(rr>150)&(gg<140)&(bb<140)&(gg<rr*.65)&(rr-gg>80),'blue':valid&(bb>135)&(bb-rr>70)&(bb-gg>65),'sleeve_green':valid&(gg-rr>12)&(gg-bb>25)&(L>40)&(L<92)}
  yy,xx=np.indices(valid.shape)
  if model=='front':
   sleeve_roi=(((xx>=798)&(xx<=872))|((xx>=1050)&(xx<=1120)))&(yy>=430)&(yy<=575)
   if pose['name'] in ['arms_side','raise150']:sleeve_roi=(((xx<875)&(xx>500))|((xx>1040)&(xx<1450)))&(yy<430)&(yy>150)
  else:sleeve_roi=((xx>=1148)&(xx<=1178)&(yy>=525)&(yy<=582)) if model=='right' else ((xx>=1022)&(xx<=1052)&(yy>=525)&(yy<=582))
  masks['sleeve_local']=masks['sleeve_green']&sleeve_roi
  for key,mask in list(masks.items()):
   labels,n=ndi.label(mask);areas=np.bincount(labels.ravel());keep=[i for i in range(1,n+1) if areas[i]>8 and (key.startswith('sleeve') or areas[i]<1600)];mask=np.isin(labels,keep);masks[key]=ndi.binary_erosion(mask,iterations=1)
  visible_chair=(ua>250)&(np.max(abs(rgb.astype(float)-underrgb.astype(float)),axis=2)<2);dist,nearest=ndi.distance_transform_edt(~visible_chair,return_indices=True)
  record=dict(name=name,parameters=pose['parameters'],regions=[]);marked=rgb.copy()
  for key,mask in masks.items():
   marked[mask]=[255,0,255] if not key.startswith('sleeve') else [255,255,0]
   for kind,sel,backL,backLy,backRGB in [('under_chair',mask&(ua>250),Lu,Luy,underrgb),('near_visible_chair_12px',mask&(dist<12),Lu[tuple(nearest)],Luy[tuple(nearest)],underrgb[tuple(nearest)]),('wall_or_room',mask&(ua<5),Lu,Luy,underrgb)]:
    n=int(sel.sum())
    if n<5:continue
    e1=abs(L[sel]-backL[sel]);e5=abs(Ly[sel]-backLy[sel]);colors=Counter(map(tuple,backRGB[sel])).most_common(8)
    yy,xx=np.nonzero(sel);row=dict(region=key,kind=kind,pixels=n,pixel_bbox=[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],foreground_median_rgb=np.median(rgb[sel],axis=0).tolist(),E1_median=float(np.median(e1)),E1_p5=float(np.percentile(e1,5)),E1_min=float(e1.min()),E5_median=float(np.median(e5)),E5_p5=float(np.percentile(e5,5)),E5_min=float(e5.min()),median_pass=bool(np.median(e1)>=20 and np.median(e5)>=15),p5_pass=bool(np.percentile(e1,5)>=20 and np.percentile(e5,5)>=15),underlayer_colors=[dict(rgb=list(map(int,c)),pixels=int(nc)) for c,nc in colors]);record['regions'].append(row)
   if not key.startswith('sleeve') and mask.any():ys,xs=np.nonzero(mask);box=(max(0,int(xs.min())-25),max(0,int(ys.min())-25),min(1920,int(xs.max())+26),min(1080,int(ys.max())+26));actual.convert('RGB').crop(box).resize(((box[2]-box[0])*4,(box[3]-box[1])*4)).save(V/(name+'-'+key+'-actual-4x.png'))
  actual.convert('RGB').save(V/(name+'.png'));Image.fromarray(yrgb).save(V/(name+'-yellow.png'));actual.convert('RGB').resize((240,135),Image.Resampling.LANCZOS).save(V/(name+'-240w.png'));Image.fromarray(yrgb).resize((240,135),Image.Resampling.LANCZOS).save(V/(name+'-yellow-240w.png'));Image.fromarray(marked).save(V/(name+'-mask.png'));out['frames'].append(record);sheets.append((name,actual.convert('RGB').resize((480,270))))
  print(name,[(r['region'],r['kind'],round(r['E1_median'],2),round(r['E5_median'],2),r['median_pass']) for r in record['regions']],flush=True)
sheet=Image.new('RGB',(480*3,300*((len(sheets)+2)//3)),'#201C18');d=ImageDraw.Draw(sheet)
for i,(n,im) in enumerate(sheets):x=i%3*480;y=i//3*300;sheet.paste(im,(x,y));d.text((x+4,y+272),n,font=font,fill='white')
sheet.save(V/'actual-composite-contact.png');put(T/'contrast-measurements.json',out)
