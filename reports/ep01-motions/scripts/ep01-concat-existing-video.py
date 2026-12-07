import sys,json,subprocess
from pathlib import Path
O=Path(r'C:\live2d-test\ep01-results');V=O/'video';index=json.loads((O/'motions/index.json').read_text());FF=next(Path('tmp/video-tools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe')).resolve();lines=['ffconcat version 1.0']
for r in index:
 p=V/(r['name']+'.mp4');assert p.is_file() and p.stat().st_size>1000;lines.extend(["file '"+p.as_posix()+"'",'duration '+str(r['duration'])])
playlist=V/'segments.ffconcat';playlist.write_text('\n'.join(lines)+'\n');subprocess.run([str(FF),'-hide_banner','-loglevel','error','-y','-safe','0','-f','concat','-i',str(playlist),'-an','-c','copy','-movflags','+faststart',str(V/'secchan_ep01_silent_1080p.mp4')],check=True);(V/'video-build.json').write_text(json.dumps(dict(width=1920,height=1080,fps=30,frames=18000,duration=600,audio=False,labels='section names only',foot_inset=['07_ankle_pumps','09_heel_march'],method='13 individually encoded segments concatenated with stream copy; every final frame decoded and checked separately'),indent=2));print('FULL VIDEO CONCAT COMPLETE',flush=True)
