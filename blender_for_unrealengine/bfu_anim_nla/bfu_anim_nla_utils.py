# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from pathlib import Path

import bpy

from . import bfu_anim_nla_props

def get_nla_export_name(obj: bpy.types.Object) -> str:
    export_type = bfu_anim_nla_props.get_object_anim_nla_export_type(obj)
    if export_type == bfu_anim_nla_props.BFU_AnimNLAExportTypeEnum.PREFIX_FILE_NAME:
        return Path(bpy.data.filepath).stem if bpy.data.filepath else "Untitled"
    if export_type == bfu_anim_nla_props.BFU_AnimNLAExportTypeEnum.PREFIX_SCENE_NAME:
        scene = bpy.context.scene
        if scene is None:
            raise ValueError("No active scene found for NLA export")
        return scene.name
    return bfu_anim_nla_props.get_object_anim_nla_export_name(obj)
