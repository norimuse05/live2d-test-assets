extends Node2D
# セッちゃん 腕を横から上げる（6秒1周期）Godot Skeleton2D 試作
# PSD: reports/full-body/phase1/r2/materials/secchan_fullbody_final_cubism.psd（45パーツ、無改変）

const FPS := 30.0
const CYCLE := 6.0
const PEAK_DEG := 76.0
const UP_LAP := 8.0
const FORE_LAP := -40.0
const HAND_LAP := -15.0
var single_frame := -1

var skel: Skeleton2D
var bones := {}
var nodes := {}
var head: Node2D
var eye_open := []
var eye_closed := []
var frame := 0

const S := {"r": Vector2(735, 565), "l": Vector2(1055, 565)}
const E := {"r": Vector2(663, 758), "l": Vector2(1119, 759)}
const W := {"r": Vector2(587, 1000), "l": Vector2(1195, 998)}
const TORSO := Vector2(895, 620)
const HEAD_PARTS := ["hair_back", "ear_r", "ear_l", "face", "eye_white_r", "eye_white_l", "iris_r", "iris_l", "nose", "mouth_upper", "mouth_lower", "mouth_inside", "eyelid_upper_r", "eyelid_upper_l", "eyelid_lower_r", "eyelid_lower_l", "eyelid_closed_r", "eyelid_closed_l", "brow_r", "brow_l", "glasses", "hair_front"]

func mkbone(parent: Node, name: String, pos_global: Vector2, parent_global: Vector2, length: float) -> Bone2D:
	var b := Bone2D.new()
	b.name = name
	b.position = pos_global - parent_global
	b.set_autocalculate_length_and_angle(false)
	b.set_length(length)
	parent.add_child(b)
	b.rest = b.transform
	bones[name] = b
	return b

func smooth(e0: float, e1: float, x: float) -> float:
	var t: float = clamp((x - e0) / (e1 - e0), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)

func grid_polygon(p: Dictionary, nx: int, ny: int) -> Polygon2D:
	var poly := Polygon2D.new()
	poly.name = p.name
	poly.texture = load("res://parts/%s.png" % p.name)
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for j in range(ny + 1):
		for i in range(nx + 1):
			var uv := Vector2(p.w * i / float(nx), p.h * j / float(ny))
			uvs.append(uv)
			verts.append(Vector2(p.x, p.y) + uv)
	var polys := []
	for j in range(ny):
		for i in range(nx):
			var a := j * (nx + 1) + i
			polys.append(PackedInt32Array([a, a + 1, a + nx + 2, a + nx + 1]))
	poly.polygon = verts
	poly.uv = uvs
	poly.polygons = polys
	return poly

func add_weights(poly: Polygon2D, weights: Dictionary) -> void:
	poly.skeleton = poly.get_path_to(skel)
	for bn in weights:
		poly.add_bone(skel.get_path_to(bones[bn]), weights[bn])

func _ready() -> void:
	var f := FileAccess.open("res://parts.json", FileAccess.READ)
	var parts: Array = JSON.parse_string(f.get_as_text())
	skel = Skeleton2D.new()
	add_child(skel)
	var torso := mkbone(skel, "torso", TORSO, Vector2.ZERO, 50)
	for s in ["r", "l"]:
		var up := mkbone(torso, "up_" + s, S[s], TORSO, S[s].distance_to(E[s]))
		var fo := mkbone(up, "fore_" + s, E[s], S[s], E[s].distance_to(W[s]))
		mkbone(fo, "hand_" + s, W[s], E[s], 120)
	head = Node2D.new()
	var layer := 0
	var head_added := false
	for p in parts:
		var nm: String = p.name
		var node: Node2D
		var s := nm.substr(nm.length() - 1)
		if nm.begins_with("upperarm_") or nm.begins_with("forearm_") or nm.begins_with("hand_") or nm.begins_with("axilla_wedge_") or nm.begins_with("cardigan_front_"):
			var poly := grid_polygon(p, 16, 24)
			if nm.begins_with("forearm_") or nm.begins_with("hand_"):
				poly.z_index = 1
			add_child(poly)
			var n := poly.polygon.size()
			var wt := {}
			for k in ["torso", "up_" + s, "fore_" + s, "hand_" + s]:
				var arr := PackedFloat32Array(); arr.resize(n); arr.fill(0.0); wt[k] = arr
			for vi in range(n):
				var v: Vector2 = poly.polygon[vi]
				if nm.begins_with("upperarm_"):
					var d: Vector2 = (E[s] - S[s]).normalized()
					var t: float = (v - S[s]).dot(d) / S[s].distance_to(E[s])
					var wu := smooth(-0.05, 0.35, t)
					wt["up_" + s][vi] = wu; wt["torso"][vi] = 1.0 - wu
				elif nm.begins_with("forearm_"):
					var d2: Vector2 = (W[s] - E[s]).normalized()
					var t2: float = (v - E[s]).dot(d2) / E[s].distance_to(W[s])
					var wf := smooth(-0.15, 0.15, t2)
					wt["fore_" + s][vi] = wf; wt["up_" + s][vi] = 1.0 - wf
				elif nm.begins_with("hand_"):
					wt["hand_" + s][vi] = 1.0
				elif nm.begins_with("cardigan_front_"):
					var dc: Vector2 = (E[s] - S[s]).normalized()
					var tc: float = (v - S[s]).dot(dc) / S[s].distance_to(E[s])
					var outw: float = (S[s].x - v.x) if s == "r" else (v.x - S[s].x)
					var wc := 0.85 * smooth(-0.05, 0.3, tc) * smooth(0.0, 35.0, outw) * (1.0 - smooth(S[s].y + 40.0, S[s].y + 110.0, v.y))
					wt["up_" + s][vi] = wc; wt["torso"][vi] = 1.0 - wc
				else:
					var inner: float = 878.0 if s == "r" else 914.0
					var outer: float = 674.0 if s == "r" else 1110.0
					var wa := smooth(0.0, 1.0, (v.x - inner) / (outer - inner))
					wt["up_" + s][vi] = wa; wt["torso"][vi] = 1.0 - wa
			add_weights(poly, wt)
			node = poly
		else:
			var sp := Sprite2D.new()
			sp.name = nm
			sp.texture = load("res://parts/%s.png" % nm)
			sp.centered = false
			if nm.begins_with("chair_"):
				sp.scale = Vector2(1.38, 1.0)
				p = p.duplicate(); p.x = 895.0 + (p.x - 895.0) * 1.38
			if nm in HEAD_PARTS:
				if not head_added:
					add_child(head); head_added = true
				head.add_child(sp)
				sp.position = Vector2(p.x, p.y)
			else:
				add_child(sp)
				sp.position = Vector2(p.x, p.y)
			node = sp
		nodes[nm] = node
	for s in ["r", "l"]:
		eye_open += [nodes["eye_white_" + s], nodes["iris_" + s], nodes["eyelid_upper_" + s], nodes["eyelid_lower_" + s]]
		eye_closed += [nodes["eyelid_closed_" + s]]
	set_blink(false)

func set_blink(closed: bool) -> void:
	for n in eye_open: n.visible = not closed
	for n in eye_closed: n.visible = closed

func ease_io(x: float) -> float:
	x = clamp(x, 0.0, 1.0)
	return 0.5 - 0.5 * cos(PI * x)

func lap_amount(t: float) -> float:
	# 1 = 手が太ももの上、0 = 体の横
	if t < 0.3: return 1.0
	if t < 1.0: return 1.0 - ease_io((t - 0.3) / 0.7)
	if t < 5.0: return 0.0
	if t < 5.7: return ease_io((t - 5.0) / 0.7)
	return 1.0

func raise_amount(t: float) -> float:
	# 0〜0.4 静止、0.4〜2.6 上げ、2.6〜3.4 止め、3.4〜5.6 下ろし、5.6〜6.0 静止
	if t < 1.0: return 0.0
	if t < 2.3: return ease_io((t - 1.0) / 1.3)
	if t < 3.7: return 1.0
	if t < 5.0: return 1.0 - ease_io((t - 3.7) / 1.3)
	return 0.0

func _process(_delta: float) -> void:
	var t := fmod(frame / FPS, CYCLE)
	var env_t := OS.get_environment("POSE_T")
	if env_t != "": t = float(env_t)
	var a := raise_amount(t)
	var ang := deg_to_rad(PEAK_DEG) * a
	var lp := lap_amount(t)
	bones["up_r"].rotation = ang + deg_to_rad(UP_LAP) * lp
	bones["up_l"].rotation = -ang - deg_to_rad(UP_LAP) * lp
	bones["fore_r"].rotation = deg_to_rad(-6.0) * a + deg_to_rad(FORE_LAP) * lp
	bones["fore_l"].rotation = deg_to_rad(6.0) * a - deg_to_rad(FORE_LAP) * lp
	bones["hand_r"].rotation = deg_to_rad(10.0) * a + deg_to_rad(HAND_LAP) * lp
	bones["hand_l"].rotation = -deg_to_rad(10.0) * a - deg_to_rad(HAND_LAP) * lp
	# 呼吸: 上げで吸う（頭が 3px 上がる）
	head.position.y = -3.0 * a
	set_blink(t >= 4.6 and t < 4.75)
	frame += 1
