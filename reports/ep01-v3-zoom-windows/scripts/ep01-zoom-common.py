exec(open('tmp/ep01-v3-common.py',encoding='utf-8').read())
Z=Path(r'C:\live2d-test\ep01-v3-zoom-windows');T=Path(r'C:\live2d-test\ep01-v3-retiming');OUT=REPO/'reports/ep01-v3-zoom-windows'
SCENES=['02_neck','03_shoulders','04_wrists_grip']
def scene_poses(scene):
 rows=read(T/'motions'/(scene+'-poses.json'))
 for f,row in enumerate(rows):
  p=row['parameters'].copy()
  if scene=='04_wrists_grip':
   for side in 'RL':
    p['ExWristRoll'+side]=round(p.get('ExWristRoll'+side,0)*20/18,6)
    p['ExWristPitch'+side]=round(p.get('ExWristPitch'+side,0)*4/3,6)
  yield dict(name='p_'+digest(p)[:24],parameters=p,frame=f)
