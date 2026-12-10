exec(open('tmp/ep04-s2-common.py',encoding='utf-8').read())
STEP2=B;B=Path(r'C:\live2d-test\ep04-trial-step3');OUT=REPO/'reports/ep04-trial/step3'
if (B/'selected-document.json').exists():U=read(B/'selected-document.json')['document_uid']
