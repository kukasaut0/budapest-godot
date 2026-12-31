## data/sky/high.png -> assets/budapest/sky_high.res: two channels, 4 MB in the video memory. godot --headless --path . -s tools/budapest/skyphoto.gd
extends SceneTree
func _init() -> void:
	var i := Image.load_from_file(ProjectSettings.globalize_path("res://data/sky/high.png")); i.convert(Image.FORMAT_RG8); var e := i.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC); print("format ", i.get_format(), " error ", e)
	print(ResourceSaver.save(ImageTexture.create_from_image(i), "res://assets/budapest/sky_high.res", ResourceSaver.FLAG_COMPRESS)); quit()
