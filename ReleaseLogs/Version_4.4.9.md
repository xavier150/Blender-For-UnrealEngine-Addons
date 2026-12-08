# Unreal Engine Assets Exporter - Release Log
Release Logs: https://github.com/xavier150/Blender-For-UnrealEngine-Addons/wiki/Release-Logs

### Version 4.4.9
- New: Better feedback when no properties are displayed in the UI panel.
    (For example when the object is not set as exportable or for linked objects)
- New: You can now add categories for modular skeletal mesh items in the Blender UI using the new "Category" property.
- New: Added a per-object NLA export prefix and a choice for custom naming.
    (Custom, File Name, Scene Name)
- New: Added an option to export NLA glTF object transforms, disabled by default.
- New: Add API commands for external calls.
    - `bpy.ops.object.checkpotentialissues(show_popup=False)` to check issues without opening the popup.
    - `bpy.ops.object.print_import_asset_data_path()` to print the absolute asset import data path.
    - `bpy.ops.object.print_import_asset_script_path()` to print the absolute asset import script path.
    - `bpy.ops.object.get_export_paths()` to print both import file paths as JSON.
    - `bpy.ops.object.preview_export_paths()` to print the planned asset export and Unreal import paths as JSON.
- Changed: Check Potential Issues now prints full warnings and errors in the console.
- Changed: Better UI optimization and template lists.
- Fixed: Import fail in Unreal Engine 4.27
    (Typing: old Python versions require typing.List[] instead of list[])
- Fixed: Vertex Color is not exported with the option Active Render when the active render use index 0.
    (Used "if target_index:" replaced by "if target_index is not None:")
- Fixed: Collection Static Meshes are not imported correctly in Unreal Engine.
    (Wrong asset type checking in the import script)
- Fixed: Linked objects from a same scene may not be exported.
    (Make Instances Real don't work if the source object is not visible in the viewport.)
- Fixed: Linked objects from a same scene may not moved with parent objects at the center of the scene.
    (Make Instances Real don't apply parent when several objects are created.)
- Fixed: Extreme UV correction do script fail.
    (Wrong typing stubs BMLayerItem[Any], Added quotes to make it a forward reference)
- Fixed: GLTF animation import fails in Unreal Engine 5.8 when setting frame alignment.
    (Use frame_alignment with InterchangeFrameAlignment.SNAP_TO_CLOSEST in UE 5.8 and newer, and snap_to_closest_frame_boundary in older versions.)
- Fixed: Some old properties are not correctly migrated.
- Fixed: With glTF exports, the animation mode is now correctly set to 'SCENE' instead of 'ACTIVE_ACTIONS'.
- Fixed: With glTF exports, it now includes only the active scene, even when linked scenes share its name.
- Fixed: NLA glTF exports exclude armature object animation by default.
- Fixed: NLA glTF exports preserve the prepared armature placement.
- Fixed: Skeletal mesh, Action and NLA exports restore the transform of armatures using linked data.