# PSD から部品PNGを project/parts/ に書き出す（parts/ はコミットしない）
import os
from psd_tools import PSDImage
R=os.path.join(os.path.dirname(__file__),'..','..','..')
p=PSDImage.open(os.path.join(R,'reports/full-body/phase1/r2/materials/secchan_fullbody_final_cubism.psd'))
out=os.path.join(os.path.dirname(__file__),'parts');os.makedirs(out,exist_ok=True)
for l in p.descendants():
    if not l.is_group(): l.composite().save(os.path.join(out,l.name+'.png'))
