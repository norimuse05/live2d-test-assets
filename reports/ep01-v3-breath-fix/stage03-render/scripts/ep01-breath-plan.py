exec(open('tmp/ep01-breath-common.py',encoding='utf-8').read())
import math,shutil
def ease(x):x=max(0,min(1,float(x)));return x*x*(3-2*x)
index=read(T/'motions/index.json');plans=[]
for scene,start,duration in [('01_breath',20.7,51),('10_cooldown',6,37)]:
 old=read(T/'motions'/(scene+'-poses.json'));canonical=json.loads(gzip.decompress((REPO/'reports/ep01-v3-retiming/stage03-render/motions'/(scene+'-native-poses.json.gz')).read_bytes()));assert old==canonical
 rows=[]
 for f,row in enumerate(old):
  t=f/30;p=row['parameters'].copy();q=(1-math.cos(2*math.pi*(t-start)/8))/2 if start<=t<=start+24 else 0
  # First leave the lap using the existing shared rig, then activate the certified lateral rig
  # at its matching neutral pose. A binary switch avoids translucent double arms.
  raise_weight=ease((q-.25)/.75);lap=1-ease(q/.22);active=1 if q<.25 else 0
  p.update(ExExerciseActive=active,ExHandsLap=round(lap,3),ExArmArtR=4,ExArmArtL=4,ExArmFrontR=0,ExArmFrontL=0,ExShoulderPose=0,ExArmRaiseR=round(18*raise_weight,3),ExArmRaiseL=round(18*raise_weight,3),ExElbowR=round(3*raise_weight,3),ExElbowL=round(3*raise_weight,3),ExHandCloseR=0,ExHandCloseL=0)
  rows.append(dict(name=f'frame_{f:05d}',parameters=p))
 put(B/'planned-poses'/(scene+'.json'),rows);base=next(s for s in index if s['name']==scene);events=[dict(repetition=i+1,inhale_local=start+8*i,exhale_local=start+8*i+4,end_local=start+8*i+8,inhale_global=base['global_start']+start+8*i,exhale_global=base['global_start']+start+8*i+4) for i in range(3)]
 plans.append(dict(scene=scene,start_seconds=base['global_start'],duration_seconds=duration,preview_frames=duration*30,events=events,poses=str(B/'planned-poses'/(scene+'.json'))))
originals={s['name']:dict(segment_sha256=sha(REPO/'reports/ep01-v3-retiming/stage03-render/segments'/(s['name']+'.mp4')),frames=s['preview_frames'],start_seconds=s['global_start']) for s in index if s['name'] not in ['01_breath','10_cooldown']};put(B/'plan.json',dict(fps=30,seconds=604,frames=18120,segments=plans,peak_lateral_parameter=18,peak_elbow_parameter=3,other_segments=originals,main_sha256=sha(REPO/'reports/ep01-v3-retiming/ep01-v3-retimed-1080p-bg-v2.1-b.mp4'),background_sha256=sha(REPO/'refs/background/bg-livingroom-v2.1-b.png')))
D=OUT/'stage01-plan';D.mkdir(parents=True,exist_ok=True);shutil.copy2(B/'plan.json',D/'plan.json');shutil.copy2(B/'model-probe-contact.png',D/'model-probe-contact.png')
(D/'report.md').write_text('''# 工程1：深呼吸2区間の腕の振付計画

せいたろうの送付済みA案を実行。対象は01_breath（85〜136秒）と10_cooldown（539〜576秒）だけ。総尺604秒・18,120フレーム、背景v2.1-b・1920×1080・30fps・無音・ラベルなしを維持する。

01_breathの吸い始め105.7／113.7／121.7秒、吐き始め109.7／117.7／125.7秒を固定。cooldownは既存assembly-cuesに従い吸い始め545／553／561秒、吐き始め549／557／565秒。各4秒吸気＋4秒呼気を3回。

R7を別名コピーで開き、既存の側方挙上を試験レンダーした。ピークExArmRaiseR/L=18で両腕が肩の高さあたりに開く。肘はExElbowR/L=3で軽く曲げる。胸の微動・まばたき・頭の制御は入力どおり。モデルの素材・メッシュ・キー形状は編集しない。

膝上から腕を下ろす区間は既存のExHandsLapの形状を使い、中立位置で既存の側方リグへ切り替える。ExExerciseActiveの中間不透明度で二重に薄くなる腕を作らず、整列した位置で切り替える案。つなぎの見た目と手の移動量は工程2で実測し、実表示で検品する。現時点で150px達成や視聴合格は断言しない。

他11区間は元の完成セグメント動画をそのまま使い、2区間だけの新レンダーとストリームコピーで連結する。全体出力をデコードし、変更対象外の各フレームの画素ハッシュを旧通しレンダーと照合する計画。単に入力ファイルのハッシュが同じことと、完成全体の各フレームが同じことを区別して報告する。

Native接続は再起動後のCubism5.3.04 PID21832を選択。最初のopenがタイムアウトしたが、状態照会で読み込み済みを確認し重複起動は避けた。試験ポーズ名に小数点を使ってNative側に拒否されたため、可搬なファイル名へ直して再実行した。いずれも未完成を完了とは報告していない。
''',encoding='utf-8',newline='\n')
print('BREATH PLAN READY',[(p['scene'],p['events']) for p in plans],flush=True)
