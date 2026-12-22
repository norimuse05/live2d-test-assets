# ep07 clips: ball in/out (native ExHandsLap opens the hands) and elbow (ep01 06_elbows, one 6 s cycle)
import sys, math
sys.path.insert(0, "C:/live2d-test/claude-work/ep07pc/scripts")
import ep34_lib as L, ep01_lib as E
SRC = E.load(L.M + "06_elbows.motion3.json")[1]
BASE = L.params("idle-loop-8s", 0)
CLIPS = {"ball-in-3s":(3,1.0,(0.9,)), "ball-out-3s":(3,1.0,(2.2,)), "elbow-6s":(6,1.0,(2.6,)), "elbow-in-2s":(2,0.4,()), "elbow-out-2s":(2,0.4,(1.2,))}  # seconds, breath depth, blinks
OPEN = 0.62
def ease(x): x = min(max(x,0),1); return 0.5-0.5*math.cos(math.pi*x)
def lap(name, t):
    a,b,c,d = (0.4,1.3,1.5,2.7) if "in" in name else (0.3,1.4,1.6,2.7)
    k = ease((t-a)/(b-a)) - ease((t-c)/(d-c))
    return round(1-(1-OPEN)*k, 4)
def src_time(u):       # 0..2 s: lap -> arms forward, taking out the ep01 pause (2.27-3.0 s)
    if u < 0.1: return 1.5
    if u < 0.95: return 1.5 + 0.77*(u-0.1)/0.85
    return min(3.0 + 0.77*(u-0.95)/0.9, 3.8)
def params(name, t):
    D, br, bl = CLIPS[name]
    if name.startswith("ball"):
        p = dict(BASE); p["ExPelvicTilt"] = 0; p["ExHandsLap"] = lap(name, t)
    else:
        ts = 6.0+t if name == "elbow-6s" else src_time(t if "-in-" in name else D-t)
        p = {k: E.val(v, ts) for k, v in SRC.items()}
    p["ParamBreath"] = br*(0.5-0.5*math.cos(2*math.pi*t/D))
    p["ParamEyeLOpen"] = p["ParamEyeROpen"] = L.blink_at(t, bl)
    return {k: round(v,4) for k,v in p.items()}
