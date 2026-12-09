exec(open('tmp/ep01-zoom-native.py',encoding='utf-8').read().rsplit('asyncio.run(main())',1)[0])
import shutil
ORIGINAL=Z;Z=ORIGINAL/'shoulder-r2';Z.mkdir(exist_ok=True);ACTIVE_SCENES=['03_shoulders']
for folder in ['source-objects','landmarks']:
 if not (Z/folder).exists():shutil.copytree(ORIGINAL/folder,Z/folder)
shutil.copy2(ORIGINAL/'source-inventory.json',Z/'source-inventory.json');put(Z/'state.json',dict(uid=read(ORIGINAL/'shoulder-probe-state.json')['uid'],shoulder_field='smoothstep(y500..670), Gaussian x602/x1189 sigma200, amplitudes42/32 Native pixels'))
asyncio.run(main())
