# P1 stockpile clips: one existing motion3 cycle, time unchanged (same method as ep03 ep34_lib)
import sys
sys.path.insert(0, "C:/live2d-test/claude-work/stockpile/scripts")
import ep34_lib as L
FR = L.M + "05_forward_raise.motion3.json"
L.CLIPS.update({
 "forward-raise-6s":     (FR, 8.0, 14.0, 6.0, "front", 1, (2.6,)),   # up 2 / hold 1 / down 3
 "forward-raise-in-3s":  (FR, 4.0, 7.0, 3.0, "front", 1, (0.5,)),    # lap -> arms forward at 5-6 s
})
# out = the motion's own arms-forward -> lap (native ep01 05_forward_raise, 23-24 s), time unchanged
L.CLIPS["forward-raise-out-3s"] = ("C:/live2d-test/assets/reports/ep01-motions/motions/native/05_forward_raise.motion3.json", 22.0, 25.0, 3.0, "front", 1, (2.3,))
# 1080p placement of the figure (render size, overlay x, y), and close-up window (x, y, side) in 1080p pixels
PLACE = {"front": (1012, 454, 36), "right": (882, 532, 104), "left": (882, 229, 104)}
WIN = {"front": (760, 630, 400), "right": (870, 510, 500), "left": (270, 510, 500)}
P1 = {"heel-raise-6s-feet-2048": "heel-raise-6s", "ankle-toe-5s-feet-2048": "ankle-toe-5s", "march-4s-feet-2048": "march-4s",
      "knee-right-6s-feet-2048": "knee-right-6s", "knee-left-6s-feet-2048": "knee-left-6s",
      "forward-raise-6s-1080p": "forward-raise-6s", "forward-raise-in-3s-1080p": "forward-raise-in-3s", "forward-raise-out-3s-1080p": "forward-raise-out-3s"}
params = L.params
