extends Node2D
## Arena built in code from WorldLayout (GDD v0.6 §4):
## painted meadow floor (z -10), 4 cliff wall bands (StaticBody2D + collider, visual 72 px tall with a
## 24 px grass overhang), rune plaza decal + glow (z -5), flagstone/mushroom decals (z -6 / -4),
## 8 pillar obstacles and the y-sorted storybook props (pines, bushes, boulders, broken columns,
## braziers). All props are decorative: zero extra colliders.

const B := preload("res://scripts/balance.gd")
const L := preload("res://scripts/world_layout.gd")
const TILE_FLOOR := preload("res://assets/tiles/tile_floor.png")
const TILE_WALL := preload("res://assets/tiles/tile_wall.png")
const PLAZA_TEX := preload("res://assets/sprites/landmark_plaza.png")
const GLOW_CYAN := preload("res://assets/vfx/glow_cyan.png")
const GLOW_GOLD := preload("res://assets/vfx/glow_gold.png")
const TEX_FLAGSTONES := preload("res://assets/sprites/prop_flagstones.png")
const TEX_MUSHROOMS := preload("res://assets/sprites/prop_mushrooms.png")
const TEX_PINE := preload("res://assets/sprites/prop_pine_tree.png")
const TEX_BUSH := preload("res://assets/sprites/prop_bush.png")
const TEX_COLUMN := preload("res://assets/sprites/prop_broken_column.png")
const TEX_BOULDER := preload("res://assets/sprites/prop_boulder.png")
const TEX_BRAZIER := preload("res://assets/sprites/prop_brazier.png")
const PillarScene := preload("res://scenes/gameplay/pillar.tscn")

const TILE_SCALE := 0.5      # 2x retina tiles: 1024 floor -> 512 world px, 256x144 wall -> 128x72 world px
const WALL_TEX_H := 144.0    # tile_wall.png height in texture px -> 72 world px (48 px band + 24 px overhang)
const PINE_SCALE := 0.65
const FLAG_SCALE := 0.55
const MUSH_SCALE := 0.45
const PROP_SCALE := 0.5

var _ysort: Node2D
var _rng := RandomNumberGenerator.new()
var _glows: Array = []   # [Sprite2D, base_alpha, phase, speed]
var _t := 0.0


func _ready() -> void:
	_ysort = get_parent().get_node_or_null("YSortWorld")
	if _ysort == null:
		_ysort = self
	_rng.seed = B.PROP_SEED
	_build_floor()
	_build_walls()
	_build_plaza()
	_build_decals()
	_build_pillars()
	_build_props()


func _process(delta: float) -> void:
	_t += delta
	for g in _glows:
		var spr: Sprite2D = g[0]
		spr.modulate.a = float(g[1]) * (0.76 + 0.24 * sin(_t * float(g[3]) + float(g[2])))


func _add_mat() -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return m


func _add_glow(pos: Vector2, world_px: float, alpha: float, tex: Texture2D, z: int, parent: Node = null, speed: float = 2.2) -> Sprite2D:
	var spr := Sprite2D.new()
	spr.texture = tex
	spr.material = _add_mat()
	spr.position = pos
	spr.scale = Vector2(world_px / 256.0, world_px / 256.0)
	spr.modulate = Color(1.0, 1.0, 1.0, alpha)
	spr.z_index = z
	(parent if parent != null else self).add_child(spr)
	_glows.append([spr, alpha, _rng.randf_range(0.0, TAU), speed])
	return spr


func _build_floor() -> void:
	var spr := Sprite2D.new()
	spr.name = "Floor"
	spr.texture = TILE_FLOOR
	spr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	spr.region_enabled = true
	spr.region_rect = Rect2(0, 0, L.WORLD_SIZE / TILE_SCALE, L.WORLD_SIZE / TILE_SCALE)
	spr.scale = Vector2(TILE_SCALE, TILE_SCALE)
	spr.position = Vector2(L.WORLD_SIZE, L.WORLD_SIZE) * 0.5
	spr.z_index = -10
	add_child(spr)


func _build_walls() -> void:
	# collider bands are 48 px thick; the cliff visual is 72 world px tall and anchored to the outer
	# edge (grass lip on the outside, 24 px overhang into the arena). Side bands are rotated +-90 deg
	# so the tile's horizontally-seamless axis runs along the wall.
	var t: float = L.WALL_THICK
	var w: float = L.WORLD_SIZE
	var bands := [
		{"rect": Rect2(0, 0, t, w), "vis": Vector2(36.0, w * 0.5), "rot": -PI * 0.5},
		{"rect": Rect2(w - t, 0, t, w), "vis": Vector2(w - 36.0, w * 0.5), "rot": PI * 0.5},
		{"rect": Rect2(0, 0, w, t), "vis": Vector2(w * 0.5, 36.0), "rot": 0.0},
		{"rect": Rect2(0, w - t, w, t), "vis": Vector2(w * 0.5, w - 36.0), "rot": PI},
	]
	for i in bands.size():
		var r: Rect2 = bands[i]["rect"]
		var body := StaticBody2D.new()
		body.name = "Wall%d" % i
		body.collision_layer = B.LAYER_SOLID
		body.collision_mask = 0
		body.position = r.get_center()
		body.add_to_group("solids")
		var shape := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = r.size
		shape.shape = rect
		body.add_child(shape)
		add_child(body)

		var spr := Sprite2D.new()
		spr.name = "WallVis%d" % i
		spr.texture = TILE_WALL
		spr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		spr.region_enabled = true
		spr.region_rect = Rect2(0, 0, w / TILE_SCALE, WALL_TEX_H)
		spr.scale = Vector2(TILE_SCALE, TILE_SCALE)
		spr.rotation = float(bands[i]["rot"])
		spr.position = bands[i]["vis"]
		spr.z_index = -8
		add_child(spr)


func _build_plaza() -> void:
	var spr := Sprite2D.new()
	spr.name = "Plaza"
	spr.texture = PLAZA_TEX
	spr.scale = Vector2(L.PLAZA_SCALE, L.PLAZA_SCALE)
	spr.position = L.PLAZA_POS
	spr.z_index = -5
	add_child(spr)
	_add_glow(L.PLAZA_POS, 340.0, 0.26, GLOW_CYAN, -4, null, 1.6)


func _add_decal(tex: Texture2D, pos: Vector2, sc: float, z: int, rot: float = 0.0) -> Sprite2D:
	var spr := Sprite2D.new()
	spr.texture = tex
	spr.scale = Vector2(sc, sc)
	spr.position = pos
	spr.rotation = rot
	spr.z_index = z
	add_child(spr)
	return spr


func _build_decals() -> void:
	# flagstones under every landmark + around the plaza rim
	for p in L.PILLARS:
		_add_decal(TEX_FLAGSTONES, p + Vector2(0.0, 12.0), FLAG_SCALE, -6, _rng.randf_range(-0.25, 0.25))
	_add_decal(TEX_FLAGSTONES, L.CHEST_POS + Vector2(0.0, 16.0), FLAG_SCALE * 1.1, -6, 0.1)
	_add_decal(TEX_FLAGSTONES, L.SHRINE_POS + Vector2(0.0, 16.0), FLAG_SCALE * 1.1, -6, -0.15)
	for off in [Vector2(-168.0, -96.0), Vector2(168.0, -96.0), Vector2(-168.0, 96.0), Vector2(168.0, 96.0)]:
		_add_decal(TEX_FLAGSTONES, L.PLAZA_POS + off, FLAG_SCALE, -6, _rng.randf_range(-0.4, 0.4))
	# meadow details: mushrooms (decals) scattered away from the spawn plaza
	var placed := 0
	var tries := 0
	while placed < 25 and tries < 600:
		tries += 1
		var pos := _scatter_pos(140.0)
		if pos == Vector2.INF:
			continue
		_add_decal(TEX_MUSHROOMS, pos, MUSH_SCALE, -4, _rng.randf_range(-0.3, 0.3))
		placed += 1


func _scatter_pos(margin: float) -> Vector2:
	var lo: float = L.WALL_THICK + margin
	var hi: float = L.WORLD_SIZE - L.WALL_THICK - margin
	var pos := Vector2(_rng.randf_range(lo, hi), _rng.randf_range(lo, hi))
	if pos.distance_to(L.PLAZA_POS) < 250.0:
		return Vector2.INF
	for p in L.PILLARS:
		if pos.distance_to(p) < 90.0:
			return Vector2.INF
	for lm in [L.CHEST_POS, L.SHRINE_POS]:
		if pos.distance_to(lm) < 150.0:
			return Vector2.INF
	return pos


func _build_pillars() -> void:
	for i in L.PILLARS.size():
		var p = PillarScene.instantiate()
		p.name = "Pillar%d" % i
		p.position = L.PILLARS[i]
		_ysort.add_child(p)
		# subtle cyan glow over the carved runes (child of the pillar so it sorts with it)
		var glow := Sprite2D.new()
		glow.texture = GLOW_CYAN
		glow.material = _add_mat()
		glow.position = Vector2(0.0, -78.0)
		glow.scale = Vector2(0.55, 0.55)
		glow.modulate = Color(1.0, 1.0, 1.0, 0.34)
		p.add_child(glow)
		_glows.append([glow, 0.34, _rng.randf_range(0.0, TAU), 1.5])


func _add_prop(tex: Texture2D, pos: Vector2, sc: float) -> Sprite2D:
	# offset puts the node origin at the sprite's feet so Y-sort keys off the ground contact
	var spr := Sprite2D.new()
	spr.texture = tex
	spr.scale = Vector2(sc, sc)
	spr.offset = Vector2(0.0, -float(tex.get_height()) * 0.5)
	spr.position = pos
	_ysort.add_child(spr)
	return spr


func _add_brazier(pos: Vector2) -> void:
	var b := _add_prop(TEX_BRAZIER, pos, PROP_SCALE)
	var glow := Sprite2D.new()
	glow.texture = GLOW_GOLD
	glow.material = _add_mat()
	glow.position = Vector2(0.0, -62.0)
	glow.scale = Vector2(0.95, 0.95)
	glow.modulate = Color(1.0, 1.0, 1.0, 0.5)
	b.add_child(glow)
	_glows.append([glow, 0.5, _rng.randf_range(0.0, TAU), 5.5])


func _build_props() -> void:
	var w: float = L.WORLD_SIZE
	# --- perimeter pine forest + bushes framing the 4 edges (slightly overlapping the wall band)
	for i in 30:
		var edge: int = i % 4
		var along: float = _rng.randf_range(90.0, w - 90.0)
		var depth: float = _rng.randf_range(56.0, 210.0)
		var pos := Vector2.ZERO
		match edge:
			0:
				pos = Vector2(along, depth)
			1:
				pos = Vector2(along, w - depth)
			2:
				pos = Vector2(depth, along)
			_:
				pos = Vector2(w - depth, along)
		if i % 3 == 0:
			_add_prop(TEX_BUSH, pos, PROP_SCALE)
		else:
			_add_prop(TEX_PINE, pos, PINE_SCALE * _rng.randf_range(0.88, 1.1))
	# --- braziers: 2 flanking the plaza north corners + 2 in the pillar ruins + 1 by the shrine
	_add_brazier(L.PLAZA_POS + Vector2(-176.0, -128.0))
	_add_brazier(L.PLAZA_POS + Vector2(176.0, -128.0))
	_add_brazier(Vector2(470.0, 930.0))
	_add_brazier(Vector2(940.0, 470.0))
	_add_brazier(L.SHRINE_POS + Vector2(-150.0, 70.0))
	# --- ruin dressing near the pillar ruins and the bridge posts
	for p in [Vector2(430.0, 700.0), Vector2(760.0, 500.0), Vector2(880.0, 860.0), Vector2(2020.0, 2180.0), Vector2(2380.0, 2300.0)]:
		_add_prop(TEX_COLUMN, p, PROP_SCALE)
	for p in [Vector2(600.0, 900.0), Vector2(960.0, 640.0), Vector2(2200.0, 1960.0), Vector2(2440.0, 2140.0)]:
		_add_prop(TEX_BOULDER, p, PROP_SCALE)
	# --- seeded meadow scatter: boulders + bushes away from the spawn plaza
	var placed := 0
	var tries := 0
	while placed < 12 and tries < 400:
		tries += 1
		var pos := _scatter_pos(150.0)
		if pos == Vector2.INF:
			continue
		_add_prop(TEX_BOULDER, pos, PROP_SCALE)
		placed += 1
	placed = 0
	tries = 0
	while placed < 14 and tries < 400:
		tries += 1
		var pos := _scatter_pos(150.0)
		if pos == Vector2.INF:
			continue
		_add_prop(TEX_BUSH, pos, PROP_SCALE)
		placed += 1
