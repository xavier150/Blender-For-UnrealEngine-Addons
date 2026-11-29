# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import json
from typing import Any, Set

import bpy

from . import bfu_export_nomenclature_utils


class BFU_OT_PrintImportAssetDataPath(bpy.types.Operator):
    bl_label = "Print Import Asset Data Path"
    bl_idname = "object.print_import_asset_data_path"
    bl_description = "Print the absolute path of the asset import data"

    def execute(self, context: bpy.types.Context) -> Set[Any]:
        scene = context.scene
        if scene is None:
            self.report({'WARNING'}, "No active scene found.")
            return {'CANCELLED'}

        path = bfu_export_nomenclature_utils.get_import_asset_data_path(scene)
        print(f"IMPORT_ASSET_DATA_PATH={path}", flush=True)
        return {'FINISHED'}


class BFU_OT_PrintImportAssetScriptPath(bpy.types.Operator):
    bl_label = "Print Import Asset Script Path"
    bl_idname = "object.print_import_asset_script_path"
    bl_description = "Print the absolute path of the asset import script"

    def execute(self, context: bpy.types.Context) -> Set[Any]:
        scene = context.scene
        if scene is None:
            self.report({'WARNING'}, "No active scene found.")
            return {'CANCELLED'}

        path = bfu_export_nomenclature_utils.get_import_asset_script_path(scene)
        print(f"IMPORT_ASSET_SCRIPT_PATH={path}", flush=True)
        return {'FINISHED'}


class BFU_OT_GetExportPaths(bpy.types.Operator):
    bl_label = "Get Export Paths"
    bl_idname = "object.get_export_paths"
    bl_description = "Print the asset import paths as JSON"

    def execute(self, context: bpy.types.Context) -> Set[Any]:
        scene = context.scene
        if scene is None:
            self.report({'WARNING'}, "No active scene found.")
            return {'CANCELLED'}

        paths = {
            "import_asset_data_path": str(bfu_export_nomenclature_utils.get_import_asset_data_path(scene)),
            "import_asset_script_path": str(bfu_export_nomenclature_utils.get_import_asset_script_path(scene)),
        }
        print(json.dumps(paths), flush=True)
        return {'FINISHED'}


# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
    BFU_OT_PrintImportAssetDataPath,
    BFU_OT_PrintImportAssetScriptPath,
    BFU_OT_GetExportPaths,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
