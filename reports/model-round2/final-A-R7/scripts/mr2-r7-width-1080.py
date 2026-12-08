exec(open('tmp/mr2-common.py',encoding='utf-8').read())
T=O/'final-instructions/R7-work';V=T/'evidence';keys=read(T/'key-poses.json')
def widths(p):
 a=np.array(Image.open(p).convert('RGB')).astype(int);r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];mask=(g>110)&(b-g>10)&(b-r>20);out=[]
 for y in range(371,531):
  xs=np.flatnonzero(mask[y,700:1350]);out.append(float(np.ptp(xs)+1) if len(xs) else 0)
 return np.array(out)
neutral=next(p for p in keys if p['name']=='key_0_0');nw=widths(V/(neutral['name']+'.png'));valid=nw>=17;rows=[]
for p in keys:
 if not p['name'].startswith('key_'):continue
 w=widths(V/(p['name']+'.png'));ratio=w[valid]/nw[valid];i=int(np.argmin(ratio));rows.append(dict(name=p['name'],q=p['parameters']['ExTorsoTwist'],minimum_ratio=float(ratio[i]),row_1080p=int(np.arange(371,531)[valid][i]),neutral_width_px=float(nw[valid][i]),width_px=float(w[valid][i])))
put(T/'visible-shirt-width-1080p.json',dict(method='Actual 1920x1080 PNG; blue envelope rows371..530, x700..1349, all neutral widths>=17px; same retained rows at every key. Includes AA threshold effects.',rows=rows));print(rows)
