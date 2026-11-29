# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from pathlib import Path

import bpy

from .. import bfu_basics
from .. import bfu_export_nomenclature


def get_export_other_dirpath(scene: bpy.types.Scene) -> Path:
    path = bfu_export_nomenclature.bfu_export_nomenclature_props.get_export_other_file_path(scene)
    return Path(bpy.path.abspath(path)).resolve()


def get_import_asset_data_path(scene: bpy.types.Scene) -> Path:
    return get_export_other_dirpath(scene) / "ImportAssetData.json"


def get_import_asset_script_path(scene: bpy.types.Scene) -> Path:
    filename = bfu_export_nomenclature.bfu_export_nomenclature_props.get_file_import_asset_script_name(scene)
    filename = bfu_basics.valid_file_name(filename)
    return get_export_other_dirpath(scene) / filename


def get_import_location()-> Path:
    """Get the path to import assets into Unreal Engine."""
    
    scene = bpy.context.scene
    if scene is None:
        raise ValueError("No active scene found.")

    unreal_import_module = bfu_export_nomenclature.bfu_export_nomenclature_props.get_unreal_import_module(scene)
    unreal_import_location = bfu_export_nomenclature.bfu_export_nomenclature_props.get_unreal_import_location(scene)
#

    unreal_import_module = bfu_basics.valid_folder_name(unreal_import_module)
    unreal_import_location = bfu_basics.valid_folder_name(unreal_import_location)
    return Path(unreal_import_module) / unreal_import_location



