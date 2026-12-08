# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------


from typing import List

import bpy

from .. import bbpl


def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_move_nla_to_center_for_export',
        'obj.bfu_rotate_nla_to_zero_for_export',
        'obj.bfu_export_nla_object_transforms',
    ]
    return preset_values

def get_object_move_nla_to_center_for_export(obj: bpy.types.Object) -> bool:
    return obj.bfu_move_nla_to_center_for_export # type: ignore

def get_object_rotate_nla_to_zero_for_export(obj: bpy.types.Object) -> bool:
    return obj.bfu_rotate_nla_to_zero_for_export # type: ignore

def get_object_export_nla_object_transforms(obj: bpy.types.Object) -> bool:
    return obj.bfu_export_nla_object_transforms # type: ignore

# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.bfu_animation_nla_advanced_properties_expanded = bbpl.blender_layout.layout_accordion.add_ui_accordion(name="NLA Advanced Properties")  # type: ignore

    bpy.types.Object.bfu_move_nla_to_center_for_export = bpy.props.BoolProperty(  # type: ignore
        name="Move NLA to center",
        description=(
            "Move the armature to the scene origin for NLA exports. "
            "Additional export offsets still apply"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        default=True
        )

    bpy.types.Object.bfu_rotate_nla_to_zero_for_export = bpy.props.BoolProperty(  # type: ignore
        name="Rotate NLA to zero",
        description=(
            "Reset the armature rotation for NLA exports. "
            "Additional export rotation still applies"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        default=False
        )

    bpy.types.Object.bfu_export_nla_object_transforms = bpy.props.BoolProperty(  # type: ignore
        name="Export object transforms (glTF)",
        description=(
            "Export the armature object's animated location, rotation and scale for NLA glTF exports. "
            "Bone animation is always exported. "
            "Animated object transforms override the static placement during playback"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        default=False
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Object.bfu_export_nla_object_transforms  # type: ignore
    del bpy.types.Object.bfu_rotate_nla_to_zero_for_export  # type: ignore
    del bpy.types.Object.bfu_move_nla_to_center_for_export  # type: ignore

    del bpy.types.Scene.bfu_animation_nla_advanced_properties_expanded  # type: ignore