## Turns data/map.png (mapimage.py) into city/map.res, ready for the graphics chip, so that the viewer can load it while running:
##   godot --headless --path . -s scripts/budapest/make_map.gd
extends SceneTree
func _init() -> void:
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://data/map.png")); im.convert(Image.FORMAT_RGB8); im.generate_mipmaps()
	var bad := im.compress(Image.COMPRESS_S3TC); var t := ImageTexture.create_from_image(im); bad = bad if bad else ResourceSaver.save(t, "res://city/map.res", ResourceSaver.FLAG_COMPRESS)
	print("map ok" if bad == OK else "map failed: %d" % bad, " ", im.get_size()); quit()
