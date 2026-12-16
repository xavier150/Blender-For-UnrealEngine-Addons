# Unreal Engine Assets Exporter - Release Log
Release Logs: https://github.com/xavier150/Blender-For-UnrealEngine-Addons/wiki/Release-Logs

### Update Notes
This is the last version to support the custom FBX format for exporting Unreal Engine assets.
The next version will support the standard FBX and glTF formats.
FBX is currently the default export format. In future versions, glTF will be the default wherever it is available.
Version 4.4.9 supports Unreal Engine 4.26 through 5.9. The next version will support Unreal Engine 5.0 through 5.9 and will no longer support Unreal Engine 4.

### Version 4.4.9
- New: Better feedback when no properties are displayed in the UI panel.
    (For example, when the object is not set as exportable or is a linked object.)
- New: You can now add categories for modular skeletal mesh items in the Blender UI using the new "Category" property.
- New: Added a per-object NLA export prefix and a choice for custom naming.
    (Custom, File Name, Scene Name)
- New: Added an option to export NLA glTF object transforms, disabled by default.
- New: Added API commands for external calls.
    - `bpy.ops.object.checkpotentialissues(show_popup=False)` to check for issues without opening the popup.
    - `bpy.ops.object.print_import_asset_data_path()` to print the absolute asset import data path.
    - `bpy.ops.object.print_import_asset_script_path()` to print the absolute asset import script path.
    - `bpy.ops.object.get_export_paths()` to print both import file paths as JSON.
    - `bpy.ops.object.preview_export_paths()` to print the planned asset export and Unreal import paths as JSON.
- Changed: Check Potential Issues now prints full warnings and errors in the console.
- Changed: Better UI optimization and template lists.
- Fixed: Import fails in Unreal Engine 4.27.
    (Older Python versions require typing.List[] instead of list[].)
- Fixed: Vertex colors are not exported with the Active Render option when the active render uses index 0.
    (Replaced "if target_index:" with "if target_index is not None:".)
- Fixed: Collection Static Meshes are not imported correctly in Unreal Engine.
    (Incorrect asset type checking in the import script.)
- Fixed: Linked objects from the same scene may not be exported.
    (Make Instances Real does not work if the source object is not visible in the viewport.)
- Fixed: Linked objects from the same scene may not be moved with their parent objects to the center of the scene.
    (Make Instances Real does not apply the parent when several objects are created.)
- Fixed: Extreme UV correction causes the script to fail.
    (Added quotes to the BMLayerItem[Any] type hint to make it a forward reference.)
- Fixed: glTF animation import fails in Unreal Engine 5.8 when setting frame alignment.
    (Use frame_alignment with InterchangeFrameAlignment.SNAP_TO_CLOSEST in UE 5.8 and newer, and snap_to_closest_frame_boundary in older versions.)
- Fixed: Some old properties are not correctly migrated.
- Fixed: With glTF exports, the animation mode is now correctly set to 'SCENE' instead of 'ACTIVE_ACTIONS'.
- Fixed: glTF exports now include only the active scene, even when linked scenes share its name.
- Fixed: NLA glTF exports exclude armature object animation by default.
- Fixed: NLA glTF exports preserve the prepared armature placement.
- Fixed: Skeletal mesh, Action and NLA exports restore the transform of armatures using linked data.