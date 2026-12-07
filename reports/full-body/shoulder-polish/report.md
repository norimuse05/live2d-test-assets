# 肩まわりの仕上げ報告

最終EP01モデルで、指定の肩仕上げ3点と左袖復帰を統合して検証した。[10秒の回帰動画](evidence/secchan_shoulder_polish_10sec.mp4)／[EP01全体報告](../../ep01-motions/report.md)。

1. 脇の広い濃緑の三角を、肩・袖頭・脇に限定したext側の清書と重なり調整で軽くした。原画baseは保護し、指定の若草色・影色を基準にした。
2. 左前立ての紐状部分は原画の内袖1,300画素が胴体に所属していたため、RGBを変えず腕へ移した。高角度で残った細い端も腕の内側へ収めた。
3. 高角度の肩頭と袖の外周を整形し、前方挙上にも回帰した。元の左袖を使用し、右袖の鏡像に差し戻していない。

採用済み基準と同じ301サンプル・同じ時刻で再レンダリング。反転 0、縮退 0。[監査JSON](audit/shoulder-final-geometry.json)。椅子脚は最終EP01用の静的な開いた脚形状で、肩の同一クロップ比較には入らない。比較には追補の左袖復帰も含む。

[frame 0](evidence/comparison-frame-000.png) ／ [90](evidence/comparison-frame-090.png) ／ [177](evidence/comparison-frame-177.png) ／ [252](evidence/comparison-frame-252.png) ／ [261](evidence/comparison-frame-261.png) ／ [300](evidence/comparison-frame-300.png)

中立・顔向き・目・口・呼吸・肘の回帰を最終モデルで確認。保存再読込は19ポーズ中17ポーズがRGBA完全一致、残りの微差も記録。[差分](audit/reopen-pixel-proof-r6.json)。制作側自己評価は指定映像について95点。最終採用判定はノリによる。
