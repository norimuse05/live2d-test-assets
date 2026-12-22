"""Shortsの最後の導線（2026-12-12 せい決定「文字と声でいわせる」）を各生成スクリプトに足す共通部品。
環境変数 ENDCARD=<足す秒>（例 3.5）を付けて各 make-shorts-*.py を走らせると、出力名に -v3 が付き:
- 主役の映像は、最後の ENDCARD 秒を逆再生でつないで延ばす（字幕・カウントは焼き込む前なので戻らない）
- タイトル・フッター等の常時表示は延長分まで出し、延長の0.3秒前から「続きは10分の本編で／▼ 画面の下の文字を押してね」
- 声 production/shorts/voice-endcard/endcard-01.wav を元の終わり+0.1秒に置き、全体を loudnorm I=-16 TP=-1.5
2026-12-15 v4型（work-orders/shorts-closing-fix-20261215、dot深掘り）: ENDCARD_STYLE=v4 で
- 締めの文字を大きく・上へ（スマホの下のタイトル欄・右のボタンに重ならない y≈700〜1010）、3段: 「続きは10分の本編で」／続きの中身1行／操作
- 続きの中身は events(..., promise="本編では 首と肩も一緒に") で種目ごとに渡す
- 締めの間も止めない: hero(..., loop_from=<秒>) で、反復1回分（主役の映像の loop_from 秒から ENDCARD 秒）を0.3秒のクロスフェードでつなぐ
  （loop_from を渡さないときは従来どおり最後の ENDCARD 秒の逆再生）
ENDCARD_STYLE を付けなければ従来（v3型）のまま。出力名は v4 型なら -v4.mp4。"""
import os, subprocess
STYLE = os.environ.get("ENDCARD_STYLE", "v3")
# 2026-12-16 dot検品（shorts-next-batch-20261228/fix-order.md、せい「顔に文字がかかるところは文字の位置をずらしてよい」）:
# ENDCARD_POS=low で v4 の3段を主役の映像の下側（ひざ〜座面のあたり、y≈1100〜1420）へ。通常・寄りとも同じ位置で鼻・口にかからない
POS = os.environ.get("ENDCARD_POS", "high")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = float(os.environ.get("ENDCARD", "0") or 0)
VOICE = os.path.join(HERE, "voice-endcard", "endcard-01.wav")
STYLES_V4 = ("Style: End1,Noto Sans CJK JP,100,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,22,0,8,60,60,700,1\n"
             "Style: End2,Noto Sans CJK JP,74,&H0000E6FF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,18,0,8,60,60,836,1\n"
             "Style: End3,Noto Sans CJK JP,62,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,16,0,8,60,60,944,1\n")
if POS == "low":
    STYLES_V4 = STYLES_V4.replace(",700,1\n", ",1100,1\n").replace(",836,1\n", ",1236,1\n").replace(",944,1\n", ",1336,1\n")
STYLES = ("Style: End1,Noto Sans CJK JP,84,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,18,0,8,40,40,1236,1\n"
          "Style: End2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,14,0,8,40,40,1352,1\n")

# 2026-12-22 Instagram（reviews/instagram-20261222/decision-final.md）: ENDCARD_IG=1 で操作の行を「プロフィールのリンクから」に替え、
# production/shorts/instagram/<name>-ig.mp4 に書く（Reelsには関連動画のリンクが無いため）。ほかはShortsの合格版と同じ
IG = os.environ.get("ENDCARD_IG") == "1"
OP = "▼ プロフィールのリンクから" if IG else "▼ 画面の下の文字を押してね"

def out_name(path):
    if not EXT: return path
    if IG:
        d = os.path.join(HERE, "instagram"); os.makedirs(d, exist_ok=True)
        return os.path.join(d, os.path.basename(path)[:-4] + "-ig.mp4")
    return path[:-4] + ("-v4.mp4" if STYLE == "v4" else "-v3.mp4")

def styles(hdr):
    return hdr.replace("\n[Events]", "\n" + (STYLES_V4 if STYLE == "v4" else STYLES) + "\n[Events]", 1) if EXT else hdr

def events(ev, dur, promise=None):
    if not EXT: return ev
    T = dur + EXT
    static = ("Title", "Title2", "Foot", "Foot2")
    # 常時表示は延長の終わりまで。字幕・カウント等は元の終わりで切り、終わり間際に始まる次の行は出さない
    ev = [(a, T if (a == 0 and abs(b - dur) < 1e-6 and st in static) else min(b, dur), st, tx)
          for a, b, st, tx in ev if st in static or a < dur - 0.15]
    if STYLE == "v4":
        # 締めの間は字幕・補足を消して3段だけにする（文字が重ならない）。続きの中身が無いときは2段
        ev = [(a, b if st in static else min(b, dur - 0.3), st, tx) for a, b, st, tx in ev if st in static or a < dur - 0.3]
        out = [(dur - 0.3, T + 0.1, "End1", "{\\fad(250,0)}続きは10分の本編で")]
        if promise: out.append((dur - 0.3, T + 0.1, "End2", "{\\fad(250,0)}" + promise))
        out.append((dur - 0.3, T + 0.1, "End3" if promise else "End2", "{\\fad(250,0)}" + OP))
        return ev + out
    return ev + [(dur - 0.3, T + 0.1, "End1", "{\\fad(250,0)}続きは10分の本編で"), (dur - 0.3, T + 0.1, "End2", "{\\fad(250,0)}" + OP)]

def hero(label_in, label_out, dur, loop_from=None):
    """'[hero0]' を受けて延長した '[hero]' を返すフィルタ片。loop_from を渡すと、その秒からの反復1回分を0.3秒で重ねてつなぐ（締めで止まらない）"""
    if not EXT: return f"{label_in}null{label_out}"
    if loop_from is not None:
        return (f"{label_in}split[eh1][eh2];[eh2]trim={loop_from:.3f}:{loop_from + EXT + 0.3:.3f},setpts=PTS-STARTPTS[eh3];"
                f"[eh1][eh3]xfade=transition=fade:duration=0.3:offset={dur - 0.3:.3f}{label_out}")
    return (f"{label_in}split[eh1][eh2];[eh2]trim={dur - EXT:.3f}:{dur:.3f},setpts=PTS-STARTPTS,reverse[eh3];"
            f"[eh1][eh3]concat=n=2:v=1:a=0{label_out}")

def total(dur):
    return round(dur + EXT, 3)

def finish(path, dur):
    if not EXT: return
    T = total(dur); assert T <= 60.0, T
    tmp = path[:-4] + "-tmp.mp4"; os.replace(path, tmp); ms = int(round((dur + 0.1) * 1000))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-i", VOICE, "-filter_complex",
                    f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a1];"
                    f"[a0][a1]amix=inputs=2:normalize=0:duration=first,atrim=0:{T},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,"
                    f"afade=t=out:st={T - 0.3:.3f}:d=0.3[a]", "-map", "0:v", "-map", "[a]", "-t", str(T), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", path], check=True)
    os.remove(tmp)
