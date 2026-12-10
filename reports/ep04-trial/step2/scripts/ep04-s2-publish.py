exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
import shutil
ROOT=B;B=ROOT/'final'
for d in ['video','evidence','audit','models','scripts']:(OUT/d).mkdir(exist_ok=True,parents=True)
pres=read(B/'preservation.json');assert pres['source_unchanged'];assert pres['poses_identical_except_removed_unused_foot_parameter'];assert pres['new_material_flip_candidates']==0,pres
for folder in ['video','evidence']:
 for p in (B/folder).iterdir():shutil.copy2(p,OUT/folder/p.name)
for n in ['preservation.json','changes.json','poses.json','shape-audit.json','pixel-audit.json','sampling.json','media-verification.json','frame-map.json']:shutil.copy2(B/n,OUT/'audit'/n)
for n in ['candidate-A-order.json','candidate-B-shape.json','candidate-C-tuck.json','candidate-C4-safety.json','candidate-C5-world-safety.json','pixel-hit-extra-diagnosis.json']:shutil.copy2(ROOT/n,OUT/'audit'/n)
shutil.copy2(ROOT/'shape-audit.json',OUT/'audit/rejected-C3-shape-audit.json')
for n in ['candidate-A-contact.png','candidate-B-contact.png','candidate-C-contact.png','candidate-C2-contact.png','candidate-C3-contact.png','candidate-C5-contact.png']:shutil.copy2(ROOT/n,OUT/'evidence'/n)
for n in ['ep04-s2-common.py','ep04-s2-diagnose.py','ep04-s2-groups.py','ep04-s2-hit.py','ep04-s2-order.py','ep04-s2-shape.py','ep04-s2-tuck.py','ep04-s2-refine.py','ep04-s2-refine2.py','ep04-s2-limit.py','ep04-s2-world-limit.py','ep04-s2-cycle.py','ep04-s2-final-cycle.py','ep04-s2-media.py','ep04-s2-final-media.py','ep04-common.py','ep01-breath-common.py','mr2-common.py']:shutil.copy2(Path('tmp')/n,OUT/'scripts'/n)
shutil.copy2(ROOT/'secchan_step08_world_area_limited_trial.cmo3',OUT/'models/secchan_ep04_step2_trial_only.cmo3')
geom=B/'geometry.json.gz';put(OUT/'audit/full-geometry-local-manifest.json',dict(path=str(geom),sha256=sha(geom),bytes=geom.stat().st_size,note='Full positions stay local; all-frame numerical audit, poses, trial model, and scripts are in this report.'))
report=Path('tmp/ep04-s2-report-draft.md').read_text(encoding='utf-8')
changes=read(B/'changes.json');pixels=read(B/'pixel-audit.json');checks=sum(x['texture_rgba_unchanged'] is True for x in changes);unchecked=[x['name'] for x in changes if x['texture_rgba_unchanged'] is None]
report+='\n最終候補の再検証値: 旧姿勢の三角形面積が1080pで0.001px²を超えるものを対象とする新規符号反転候補は **0件**。この閾値以下や元からの極小三角形の符号差はshape-auditに別記しており、数値を丸めて隠していない。テクスチャRGBAの前後比較は'+str(checks)+'メッシュで一致。初期単独PNGのない'+', '.join(unchecked)+'は画素比較未実施で、素材座標・三角形インデックスの保持を確認した。\n'
report+='\n顔・メガネを含む原画ROIの全フレーム画素差（RGBA各成分差2超）は最大'+str(max(x['face_glasses_roi_changed_pixels'] for x in pixels))+'画素。f0の全画面差は'+str(pixels[0]['changed_pixels_over2'])+'画素。これは指定ROIと閾値の検査で、全身の見た目の合格保証ではない。\n'
report+='\n全位置評価の原データは約'+str(round(geom.stat().st_size/1e6,1))+'MBの圧縮JSONとしてローカルに保持し、パスとSHAをmanifestへ記録。再現スクリプトはこのPCのNative環境と既存補助モジュール、前回試用のローカル評価データを前提にする。\n'
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
put(OUT/'audit/delivery-hashes.json',[dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=sha(p)) for p in OUT.rglob('*') if p.is_file() and p.name!='delivery-hashes.json'])
print('PUBLISH',pres,'texture_checks',checks,'face_max',max(x['face_glasses_roi_changed_pixels'] for x in pixels),flush=True)
