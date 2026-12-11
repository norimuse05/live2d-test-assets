# 08 首・肩すくめ：まばたき・呼吸のアイドル入り（工程4）

Codexの01〜04のクリップでは、まばたき（ParamEyeL/ROpen）が1、呼吸（ParamBreath）が0で固定されていて、首の「止める4秒」は顔が完全に止まっていた。そこにアイドル層だけを足して、レンダし直した。セルフチェック済み。合格の断定はしない。最終判定はユーザーの目で。

## 変えたもの・変えていないもの

- 変えたもの：ParamBreath と ParamEyeLOpen／ROpen の3本だけ。首の向き・傾き、肩すくめのカーブ、メッシュ、キー形状は元のまま。
- 首を向ける・肩すくめ：R7の別名コピーで描画（原本は保存していない）。
- 首を倒す：Codexの `02-neck-tilt/secchan_ep02_step02_neck_tilt.cmo3` の別名コピーで描画（頭部ワープにZキーが入ったもの。元ファイルは編集していない）。
- 呼吸：0〜1の余弦波。首は4秒周期、肩すくめは6秒周期（1回分と一致）。
- まばたき：閉じ0.08秒、閉じたまま0.04秒、開き0.15秒。首は8秒ごとに2回（約4秒おき）、肩すくめは6秒ごとに2回。
- 首の40秒、肩すくめの6秒は、どちらも頭と終わりで位相が一致する。ループ・反復で使っても切れ目は出ない。

## クリップ（尺・鏡映し・背景・配置は旧と同じ）

| 新 | 秒 | 置き換える旧 |
|---|---|---|
| neck-turn-40s-1080p.mp4 | 40 | 01-neck-turn/neck-turn-40s-1080p.mp4 |
| neck-tilt-40s-1080p.mp4 | 40 | 02-neck-tilt/neck-tilt-40s-1080p.mp4 |
| shrug-normal-6s-1080p.mp4 | 6 | 04-shrug/normal-6s-1080p.mp4 |
| shrug-hold-6s-1080p.mp4 | 6 | 04-shrug/hold-6s-1080p.mp4 |

motion3（全尺、アイドル入り）：
- `neck-turn-40s-idle`
- `neck-tilt-40s-idle`
- `shrug-normal-48s-idle`
- `shrug-hold-36s-idle`

## セルフチェック

- 符号反転：全フレーム2760姿勢 × 可視メッシュ95枚で、反転0・縮退0。最小面積比は、R7コピー側0.068、首を倒すモデル側0.119。基準は06・07と同じ（`check/geometry-summary.json`）。
- 動きが旧と同じか：`check/cmp-old-new-all.png`（左が旧、右が今回。同じフレーム）と `check/heads-old-new.png`（止める区間の頭。上が旧、下が今回）。首の向き・傾き、肩の高さ、配置が一致している。
- まばたき：`check/check-mf.png` の下段で、首を止めている間に閉眼を確認。
- 描画したPNGに浮いた画素は無い。libopenh264 で書き出すと背景に薄い粒が出たので、h264_mf の CBR 8M で書き出した。

## 再現

- `scripts/idle_lib.py`：旧motion3にアイドル層を足す
- `scripts/audit_idle.py`：符号反転チェック
- `scripts/render_idle.py`：フレームのレンダ
- 合成は07と同じ（hflip、overlay=454:36）
