extends SceneTree
## Renders a JSON list of SVG frame jobs into horizontal-strip RGBA8 PNG sprite sheets
## using Godot 4.7.2's built-in ThorVG SVG rasterizer.
## Usage:
##   Godot --headless --script art/hd2d/render_sheets.gd -- art/hd2d/jobs.json

func _init() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty():
		printerr("Usage: render_sheets.gd -- <jobs.json>")
		quit(1)
		return
	var json_path: String = args[0]
	var txt := FileAccess.get_file_as_string(json_path)
	if txt.is_empty():
		printerr("Failed to read jobs json: ", json_path)
		quit(1)
		return
	var parsed = JSON.parse_string(txt)
	if typeof(parsed) != TYPE_ARRAY:
		printerr("Invalid jobs json format")
		quit(1)
		return

	var ok_count := 0
	for job in parsed:
		var out_path: String = job["out"]
		var fw: int = int(job["frame_w"])
		var fh: int = int(job["frame_h"])
		var svgs: Array = job["svgs"]
		var n: int = svgs.size()
		var sheet := Image.create(fw * n, fh, false, Image.FORMAT_RGBA8)
		sheet.fill(Color(0, 0, 0, 0))
		for i in n:
			var frame_img := Image.new()
			var err := frame_img.load_svg_from_string(str(svgs[i]), 1.0)
			if err != OK:
				printerr("SVG error ", err, " on ", out_path, " frame ", i)
				quit(1)
				return
			if frame_img.get_width() != fw or frame_img.get_height() != fh:
				frame_img.resize(fw, fh, Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(frame_img, Rect2i(0, 0, fw, fh), Vector2i(i * fw, 0))
		var dir_path := out_path.get_base_dir()
		DirAccess.make_dir_recursive_absolute(dir_path)
		var serr := sheet.save_png(out_path)
		if serr != OK:
			printerr("Failed to save PNG: ", out_path, " err=", serr)
			quit(1)
			return
		ok_count += 1
		print("rendered ", out_path, " ", sheet.get_width(), "x", sheet.get_height(), " (", n, "x ", fw, "x", fh, ")")
	print("DONE rendered=", ok_count)
	quit(0)
