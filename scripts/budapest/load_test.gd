## Starts the game and checks that every shared picture and every loaded model is really there. Needs a window, takes 5 s:
##   godot --path . -s scripts/budapest/load_test.gd
extends SceneTree
func _init() -> void: _go.call_deferred()
func _go() -> void:
	await process_frame; var m: Node3D = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(m); await process_frame; m.cam.position = Vector3(-3200, 160, -300); m.city.update(m.cam.position, true); var bad := []; var n := 0; var seen := {}
	for g in m.city.find_children("*", "GeometryInstance3D", true, false):
		if g.material_override: seen[g.material_override] = true
		var me: Mesh = g.multimesh.mesh if g is MultiMeshInstance3D else g.mesh
		if me == null or me.get_surface_count() == 0: bad.push_back("no mesh " + g.name)
	for f in DirAccess.get_files_at("res://assets/budapest"): if f.ends_with(".tres"): seen[load("res://assets/budapest/" + f)] = true
	for x in seen:
		if not x is ShaderMaterial: continue
		for u in x.shader.get_shader_uniform_list(): var t = x.get_shader_parameter(u.name); if t is ImageTexture: n += 1; var im: Image = t.get_image(); if im == null or im.is_empty(): bad.push_back(x.resource_path + ":" + u.name)
	print("pictures ", n, ", broken: ", bad); quit(bad.size())
