# 再利用しない声素材（2026-12-20、dot round4 の再発防止提案 reviews/work-orders/shorts-next-batch-20261228/round4-dot.md）

| 素材 | blob | 理由 | 代わり |
|---|---|---|---|
| production/ep02/voice/count-ichi.wav | b83291b1b5c051efc76eca4e545183d4f19cf56e | 「い」が「ち」より約12dB弱く、通常速で「ち」に聞こえる（語頭を持ち上げても直らない） | ep05/voice/s-talk2-05.wav の 0.27〜0.53秒（「一枚」の文頭の「いち」）。make-shorts-20261228-week.py の RECOUNT_SRC["talk-ichi"] |
| count-master-v1.wav から切った count-01（いち） | （ep0N/build/count-beats/count-01.wav、生成物） | 元が同じテイクで、同じく「い」が弱い（count-ichi とほぼ同じ波形） | 同上。数の声で「いち」を使う本編・Shortsは実聴してから採用 |

同名の別テイクが来たときは、実聴して「い」が聞こえることを確かめてから使う。過去動画・元WAVは変更しない。
