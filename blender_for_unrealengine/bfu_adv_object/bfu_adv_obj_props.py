# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from enum import Enum
from typing import List, Tuple

import bpy
import mathutils

from .. import bbpl

if hasattr(__builtins__, 'Literal'):
    from typing import Literal


class BFU_FBXAxisEnum(str, Enum):
    X = "X"
    Y = "Y"
    Z = "Z"
    NEGATIVE_X = "-X"
    NEGATIVE_Y = "-Y"
    NEGATIVE_Z = "-Z"


def get_fbx_axis_enum_property_list(label_suffix: str = "") -> List[Tuple[str, str, str, int]]:
    return [
        (BFU_FBXAxisEnum.X.value, "X" + label_suffix, "", 0),
        (BFU_FBXAxisEnum.Y.value, "Y" + label_suffix, "", 1),
        (BFU_FBXAxisEnum.Z.value, "Z" + label_suffix, "", 2),
        (BFU_FBXAxisEnum.NEGATIVE_X.value, "-X" + label_suffix, "", 3),
        (BFU_FBXAxisEnum.NEGATIVE_Y.value, "-Y" + label_suffix, "", 4),
        (BFU_FBXAxisEnum.NEGATIVE_Z.value, "-Z" + label_suffix, "", 5),
    ]


def get_fbx_axis_enum_property_default(axis: BFU_FBXAxisEnum) -> str:
    return axis.value


def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_move_to_center_for_export',
        'obj.bfu_rotate_to_zero_for_export',
        'obj.bfu_additional_location_for_export',
        'obj.bfu_additional_rotation_for_export',
        'obj.bfu_export_global_scale',
        'obj.bfu_override_procedure_preset',
        'obj.bfu_fbx_export_use_space_transform',
        'obj.bfu_fbx_export_axis_forward',
        'obj.bfu_fbx_export_axis_up',
        'obj.bfu_fbx_export_primary_bone_axis',
        'obj.bfu_fbx_export_secondary_bone_axis',
        'obj.bfu_export_with_meta_data',
    ]
    return preset_values

def get_scene_object_advanced_properties_expanded(scene: bpy.types.Scene) -> bool:
    return scene.bfu_object_advanced_properties_expanded.is_expanded()  # type: ignore

def get_object_move_to_center_for_export(obj: bpy.types.Object) -> bool:
    return obj.bfu_move_to_center_for_export  # type: ignore

def get_object_rotate_to_zero_for_export(obj: bpy.types.Object) -> bool:
    return obj.bfu_rotate_to_zero_for_export  # type: ignore

def get_object_additional_location_for_export(obj: bpy.types.Object) -> mathutils.Vector:
    return obj.bfu_additional_location_for_export  # type: ignore

def get_object_additional_rotation_for_export(obj: bpy.types.Object) -> mathutils.Euler:
    return obj.bfu_additional_rotation_for_export  # type: ignore

def get_object_export_global_scale(obj: bpy.types.Object) -> float:
    return obj.bfu_export_global_scale  # type: ignore

def get_object_override_procedure_preset(obj: bpy.types.Object) -> bool:
    return obj.bfu_override_procedure_preset  # type: ignore

def get_object_fbx_export_use_space_transform(obj: bpy.types.Object) -> bool:
    return obj.bfu_fbx_export_use_space_transform  # type: ignore

def get_object_fbx_export_axis_forward(obj: bpy.types.Object) -> 'Literal["X", "Y", "Z", "-X", "-Y", "-Z"]':
    return obj.bfu_fbx_export_axis_forward  # type: ignore

def get_object_fbx_export_axis_up(obj: bpy.types.Object) -> 'Literal["X", "Y", "Z", "-X", "-Y", "-Z"]':
    return obj.bfu_fbx_export_axis_up  # type: ignore

def get_object_fbx_export_primary_bone_axis(obj: bpy.types.Object) -> 'Literal["X", "Y", "Z", "-X", "-Y", "-Z"]':
    return obj.bfu_fbx_export_primary_bone_axis  # type: ignore

def get_object_fbx_export_secondary_bone_axis(obj: bpy.types.Object) -> 'Literal["X", "Y", "Z", "-X", "-Y", "-Z"]':
    return obj.bfu_fbx_export_secondary_bone_axis  # type: ignore

def get_object_export_with_meta_data(obj: bpy.types.Object) -> bool:
    return obj.bfu_export_with_meta_data  # type: ignore

# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.bfu_object_advanced_properties_expanded = bbpl.blender_layout.layout_accordion.add_ui_accordion(name="Object Advanced Properties")  # type: ignore[attr-defined]

    bpy.types.Object.bfu_move_to_center_for_export = bpy.props.BoolProperty(  # type: ignore[attr-defined]
        name="Move to center",
        description=(
            "If true use object origin else use scene origin." +
            " | If true the mesh will be moved to the center" +
            " of the scene for export." +
            " (This is used so that the origin of the fbx file" +
            " is the same as the mesh in blender)"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        default=True
        )

    bpy.types.Object.bfu_rotate_to_zero_for_export = bpy.props.BoolProperty(  # type: ignore[attr-defined]
        name="Rotate to zero",
        description=(
            "If true use object rotation else use scene rotation." +
            " | If true the mesh will use zero rotation for export."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        default=False
        )

    bpy.types.Object.bfu_additional_location_for_export = bpy.props.FloatVectorProperty(  # type: ignore[attr-defined]
        name="Additional location",
        description=(
            "This will add a additional absolute location to the mesh"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        subtype="TRANSLATION",
        default=(0, 0, 0)
        )

    bpy.types.Object.bfu_additional_rotation_for_export = bpy.props.FloatVectorProperty(  # type: ignore[attr-defined]
        name="Additional rotation",
        description=(
            "This will add a additional absolute rotation to the mesh"
            ),
        override={'LIBRARY_OVERRIDABLE'},
        subtype="EULER",
        default=(0, 0, 0)
        )

    bpy.types.Object.bfu_export_global_scale = bpy.props.FloatProperty(  # type: ignore[attr-defined]
        name="Global scale",
        description="Scale, change is not recommended with SkeletalMesh.",
        override={'LIBRARY_OVERRIDABLE'},
        default=1.0
        )
    
    bpy.types.Object.bfu_override_procedure_preset = bpy.props.BoolProperty(  # type: ignore[attr-defined]
        name="Override Export Preset",
        description="If true override the export precedure preset.",
        override={'LIBRARY_OVERRIDABLE'},
        default=False,
        )

    bpy.types.Object.bfu_fbx_export_use_space_transform = bpy.props.BoolProperty(  # type: ignore[attr-defined]
        name="Use Space Transform",
        default=True,
        )

    bpy.types.Object.bfu_fbx_export_axis_forward = bpy.props.EnumProperty(  # type: ignore[attr-defined]
        name="Axis Forward",
        override={'LIBRARY_OVERRIDABLE'},
        items=get_fbx_axis_enum_property_list(" Forward"),
        default=get_fbx_axis_enum_property_default(BFU_FBXAxisEnum.NEGATIVE_Z),
        )

    bpy.types.Object.bfu_fbx_export_axis_up = bpy.props.EnumProperty(  # type: ignore[attr-defined]
        name="Axis Up",
        override={'LIBRARY_OVERRIDABLE'},
        items=get_fbx_axis_enum_property_list(" Up"),
        default=get_fbx_axis_enum_property_default(BFU_FBXAxisEnum.Y),
        )

    bpy.types.Object.bfu_fbx_export_primary_bone_axis = bpy.props.EnumProperty(  # type: ignore[attr-defined]
        name="Primary Axis Bone",
        override={'LIBRARY_OVERRIDABLE'},
        items=get_fbx_axis_enum_property_list(),
        default=get_fbx_axis_enum_property_default(BFU_FBXAxisEnum.Y),
        )

    bpy.types.Object.bfu_fbx_export_secondary_bone_axis = bpy.props.EnumProperty(  # type: ignore[attr-defined]
        name="Secondary Axis Bone",
        override={'LIBRARY_OVERRIDABLE'},
        items=get_fbx_axis_enum_property_list(),
        default=get_fbx_axis_enum_property_default(BFU_FBXAxisEnum.X),
        )

    bpy.types.Object.bfu_export_with_meta_data = bpy.props.BoolProperty(  # type: ignore[attr-defined]
        name=bpy.app.translations.pgettext("Export meta data", "interface.export_with_meta_data_name"),
        description=bpy.app.translations.pgettext("Process export with meta data.", "tooltips.export_with_meta_data_desc"),
        override={'LIBRARY_OVERRIDABLE'},
        default=False,
        )
    





def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Object.bfu_export_with_meta_data  # type: ignore[attr-defined]

    del bpy.types.Object.bfu_fbx_export_secondary_bone_axis  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_fbx_export_primary_bone_axis  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_fbx_export_axis_up  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_fbx_export_axis_forward  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_fbx_export_use_space_transform  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_override_procedure_preset  # type: ignore[attr-defined]

    del bpy.types.Object.bfu_export_global_scale  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_additional_rotation_for_export  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_additional_location_for_export  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_rotate_to_zero_for_export  # type: ignore[attr-defined]
    del bpy.types.Object.bfu_move_to_center_for_export  # type: ignore[attr-defined]

    del bpy.types.Scene.bfu_object_advanced_properties_expanded  # type: ignore[attr-defined]