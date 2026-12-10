exec(open('tmp/ep04-s3-common.py',encoding='utf-8').read())
import shutil
pres=read(B/'preservation.json');assert pres['R7_unchanged'];assert pres['new_material_flip_candidates']==0;assert pres['max_cap_to_original_error_1080p']==0
for d in ['video','evidence','audit','models','scripts']:(OUT/d).mkdir(exist_ok=True,parents=True)
for d in ['video','evidence']:
 for p in (B/d).iterdir():shutil.copy2(p,OUT/d/p.name)
for n in ['preservation.json','poses.json','shape-audit.json','cap-preservation.json','cap-rig.json','material-audit.json','media-verification.json','pixel-audit.json','sampling.json','frame-map.json','candidate-A-order.json','editor.json','cap-r-preflight.json','cap-l-preflight.json']:shutil.copy2(B/n,OUT/'audit'/n)
shutil.copy2(B/'cap-rig-wide.json',OUT/'audit/cap-rig.json')
shutil.copy2(B/'selected-document.json',OUT/'audit/selected-document.json')
shutil.copy2(B/'candidate-C-contact.png',OUT/'evidence/rejected-tighter-cap-contact.png')
shutil.copy2(B/'secchan_step03_split_cap_candidate.cmo3',OUT/'models/secchan_ep04_step3_trial_only.cmo3')
for n in ['ep04-s3-common.py','ep04-s3-start.py','ep04-s3-hit.py','ep04-s3-order.py','ep04-s3-cap.py','ep04-s3-cycle.py','ep04-s3-materials.py','ep04-s3-media.py','ep04-s3-refine-cap.py','ep04-s3-select.py','ep04-s3-publish.py','ep04-s2-common.py','ep04-s2-media.py','ep04-common.py','ep01-breath-common.py','mr2-common.py']:shutil.copy2(Path('tmp')/n,OUT/'scripts'/n)
report=Path('tmp/ep04-s3-report.md').read_text(encoding='utf-8');pixel=read(B/'pixel-audit.json');report+='\n全271姿勢の画素照合では、顔・メガネを含む原画ROI（1024画像のx430〜590/y110〜260）の変化は閾値2超で最大'+str(max(r['face_glasses_roi_changed_pixels'] for r in pixel))+'画素、f0の全画面変化は'+str(pixel[0]['changed_pixels_over2'])+'画素。[画素監査](audit/pixel-audit.json)。このROI検査は全身の自動合格判定ではない。\n';(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
put(OUT/'audit/delivery-hashes.json',[dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=sha(p)) for p in OUT.rglob('*') if p.is_file() and p.name!='delivery-hashes.json'])
print('PUBLISHED',len(list(OUT.rglob('*'))),'f0delta',pixel[0]['changed_pixels_over2'],'face_max',max(r['face_glasses_roi_changed_pixels'] for r in pixel),flush=True)
