import sys,json,shutil,hashlib,re
from pathlib import Path
O=Path(r'C:\live2d-test\full-body-results\phase1');R=Path(r'C:\live2d-test\assets\reports\full-body');T=R/'phase1'
for p in ['materials','inspection','audit','scripts','art-inputs','art-output','source-a','history/pass01','history/pass02']:(T/p).mkdir(parents=True,exist_ok=True)
def cp(source,target):shutil.copy2(source,target)
for p in (O/'materials').glob('*.psd'):cp(p,T/'materials'/p.name)
for p in (O/'materials').glob('chair_*.svg'):cp(p,T/'materials'/p.name)
cp(O/'materials/original-foreground-mask.png',T/'audit/original-foreground-mask.png')
for n in ['assembly-audit.json','base-claim-audit.json','psd-validation.json','gate-status.json']:cp(O/n,T/'audit'/n)
cp(O/'inspection/hole-candidates.json',T/'audit/hole-candidates.json')
for p in (O/'inspection').glob('*.png'):cp(p,T/'inspection'/p.name)
for d in ['art-inputs','art-output','source-a']:
 for p in (O/d).glob('*.png'):cp(p,T/d/p.name)
for d in ['pass01','pass02']:
 for p in (O/'backups'/d).iterdir():
  if p.is_file():cp(p,T/'history'/d/p.name)
for n in ['fullbody-phase1-base.py','fullbody-phase1-assemble.py','fullbody-inspect.py','fullbody-phase1-package.py','fullbody-publish-phase1.py']:cp(Path('tmp')/n,T/'scripts'/n)
report=Path('tmp/fullbody-report-phase1.md').read_text(encoding='utf-8');(T/'report.md').write_text(report,encoding='utf-8')
(R/'report.md').write_text('# 全身化の最新状況\n\n**フェーズ1は不合格で停止。フェーズ2・3は未着手です。**\n\n45パーツを3背景で検品しました。中立合成の原画前景内差分は0pxですが、顔の隠れ下地の継ぎ目、服の延長部分の粗さと未分類の微小欠損が残っています。これは今回Codexが作った分離・補完ドラフトの問題で、承認済みマスターの不良と断定するものではありません。\n\n[フェーズ1報告とMUSEへの引き継ぎ](phase1/report.md)\n\n[顔の検品証拠](phase1/inspection/face-gate-failure.png)\n\n[単独表示の全パーツ一覧](phase1/report.md#全レイヤーの証拠)\n\nPSDは `DRAFT_NOT_APPROVED_` 付きのレビュー用です。素材ゲート未通過のため、cmo3・モーション・SDK書き出し・確認動画は今回作成していません。\n',encoding='utf-8')
(R/'.gitattributes').write_text('* text=auto eol=lf\n*.png -text\n*.psd -text\n',encoding='utf-8',newline='\n')
# Hash the exact LF text representation that Git will store.
for p in R.rglob('*'):
 if p.is_file() and p.suffix in ['.md','.json','.py','.svg']:
  text=p.read_text(encoding='utf-8');p.write_text(text,encoding='utf-8',newline='\n')
manifest=[]
for p in sorted(T.rglob('*')):
 if p.is_file() and p.name!='manifest.sha256.json':manifest.append({'path':p.relative_to(T).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(T/'manifest.sha256.json').write_text(json.dumps({'phase1_gate':'FAIL_STOP_BEFORE_RIG','files':manifest},indent=2),encoding='utf-8',newline='\n')
# Every relative Markdown file link must resolve before committing.
bad=[]
for f in [R/'report.md',T/'report.md']:
 for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
  if not link.startswith(('http','#')) and not (f.parent/link.split('#')[0]).exists():bad.append([str(f),link])
assert not bad,bad
assert max(x['bytes'] for x in manifest)<50_000_000
print(json.dumps({'files':len(manifest),'total_bytes':sum(x['bytes'] for x in manifest),'largest_bytes':max(x['bytes'] for x in manifest),'markdown_links':'PASS','destination':str(T)},ensure_ascii=True))
