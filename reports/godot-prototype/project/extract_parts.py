# PSD から部品PNGを project/parts/ に書き出す（parts/ はコミットしない）
import os
from psd_tools import PSDImage
R=os.path.join(os.path.dirname(__file__),'..','..','..')
p=PSDImage.open(os.path.join(R,'reports/full-body/phase1/r2/materials/secchan_fullbody_final_cubism.psd'))
out=os.path.join(os.path.dirname(__file__),'parts');os.makedirs(out,exist_ok=True)
for l in p.descendants():
    if not l.is_group(): l.composite().save(os.path.join(out,l.name+'.png'))

# v3: カーディガン左前身頃の、脇の下で腕に隠れていた細い縁（PSD座標 x>1046, 715<y<875）を消す
import json
import numpy as np
from PIL import Image
P={q['name']:q for q in json.load(open(os.path.join(os.path.dirname(__file__),'parts.json')))}
n='cardigan_front_l';q=P[n];f=os.path.join(out,n+'.png')
im=np.array(Image.open(f).convert('RGBA'))
ys,xs=np.mgrid[0:im.shape[0],0:im.shape[1]]
m=(xs+q['x']>1046)&(ys+q['y']>715)&(ys+q['y']<875)
im[...,3][m]=0
Image.fromarray(im).save(f)
