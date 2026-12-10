exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
import shutil
ROOT=B;B=ROOT/'final';B.mkdir(exist_ok=True)
shutil.copytree(ROOT/'before',B/'before',dirs_exist_ok=True)
shutil.copy2(ROOT/'candidate-C-tuck.json',B/'candidate-C-tuck.json')
exec(open('tmp/ep04-s2-cycle.py',encoding='utf-8').read().split('\n',1)[1])
