"""Shortsの最後の導線（2026-12-12 せい決定「文字と声でいわせる」）を各生成スクリプトに足す共通部品。
環境変数 ENDCARD=<足す秒>（例 3.5）を付けて各 make-shorts-*.py を走らせると、出力名に -v3 が付き:
- 主役の映像は、最後の ENDCARD 秒を逆再生でつないで延ばす（字幕・カウントは焼き込む前なので戻らない）
- タイトル・フッター等の常時表示は延長分まで出し、延長の0.3秒前から「続きは10分の本編で／▼ 画面の下の文字を押してね」
- 声 production/shorts/voice-endcard/endcard-01.wav を元の終わり+0.1秒に置き、全体を loudnorm I=-16 TP=-1.5"""
import os, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = float(os.environ.get("ENDCARD", "0") or 0)
VOICE = os.path.join(HERE, "voice-endcard", "endcard-01.wav")
STYLES = ("Style: End1,Noto Sans CJK JP,84,&H00FFFFFF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,18,0,8,40,40,1236,1\n"
          "Style: End2,Noto Sans CJK JP,52,&H0000E6FF,&H000000FF,&H0030422F,&H0030422F,-1,0,0,0,100,100,0,0,3,14,0,8,40,40,1352,1\n")

def out_name(path):
    return path[:-4] + "-v3.mp4" if EXT else path

def styles(hdr):
    return hdr.replace("\n[Events]", "\n" + STYLES + "\n[Events]", 1) if EXT else hdr

def events(ev, dur):
    if not EXT: return ev
    T = dur + EXT
    static = ("Title", "Title2", "Foot", "Foot2")
    # 常時表示は延長の終わりまで。字幕・カウント等は元の終わりで切り、終わり間際に始まる次の行は出さない
    ev = [(a, T if (a == 0 and abs(b - dur) < 1e-6 and st in static) else min(b, dur), st, tx)
          for a, b, st, tx in ev if st in static or a < dur - 0.15]
    return ev + [(dur - 0.3, T + 0.1, "End1", "{\\fad(250,0)}続きは10分の本編で"), (dur - 0.3, T + 0.1, "End2", "{\\fad(250,0)}▼ 画面の下の文字を押してね")]

def hero(label_in, label_out, dur):
    """'[hero0]' を受けて延長した '[hero]' を返すフィルタ片"""
    if not EXT: return f"{label_in}null{label_out}"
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
