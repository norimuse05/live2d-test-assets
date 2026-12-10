# The same existing preview renderer, with the completed lateral-tilt inputs.
from pathlib import Path
source=Path('tmp/ep02-neck-turn-video.py').read_text(encoding='utf-8')
source=source.replace('neck-turn','neck-tilt').replace('01-neck-tilt','02-neck-tilt').replace('NECK TURN','NECK TILT').replace('横に向ける','横に倒す').replace('向き始め','倒し始め').replace('首向け','首側屈').replace('別名コピーの既存リグのみで実装','別名コピーの既存頭部ワープに側屈キーを追加して実装')
exec(compile(source,'ep02-neck-tilt-video-reused','exec'))
