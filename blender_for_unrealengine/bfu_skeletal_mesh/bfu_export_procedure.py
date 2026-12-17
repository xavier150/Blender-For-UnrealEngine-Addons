# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from enum import Enum
from typing import List, Tuple, Dict, Union

import bpy

from ..bfu_simple_file_type_enum import BFU_FileTypeEnum

class BFU_SkeletonExportProcedure(str, Enum):
    AUTO = "auto"
    STANDARD_FBX = "standard_fbx"
    STANDARD_GLTF = "standard_gltf"

    @staticmethod
    def default() -> "BFU_SkeletonExportProcedure":
        return BFU_SkeletonExportProcedure.AUTO

    @classmethod
    def _missing_(cls, value: object) -> "BFU_SkeletonExportProcedure":
        # Fallback for old scenes/transient states with empty or invalid value.
        return cls.default()
    
    def is_fbx(self) -> bool:
        return self.value == BFU_SkeletonExportProcedure.STANDARD_FBX.value
    
    def is_gltf(self) -> bool:
        return self.value == BFU_SkeletonExportProcedure.STANDARD_GLTF.value

def get_skeleton_export_procedure_enum_property_list() -> List[Tuple[str, str, str, str, int]]:
    return [
        # Index 1 is reserved for the deprecated custom_fbx_export.
        (BFU_SkeletonExportProcedure.AUTO.value,
            "Auto", "Use the preferred export procedure from the add-on preferences.",
            "PREFERENCES", 4),
        (BFU_SkeletonExportProcedure.STANDARD_GLTF.value,
            "Blender Standard (glTF 2.0)",
            "Standard glTF 2.0.",
            "OUTLINER_OB_GROUP_INSTANCE",
            3),
        (BFU_SkeletonExportProcedure.STANDARD_FBX.value,
            "Blender Standard (FBX)",
            "Standard fbx I/O.",
            "OUTLINER_OB_GROUP_INSTANCE",
            2),
    ]

def get_default_skeleton_export_procedure() -> str:
    return BFU_SkeletonExportProcedure.default().value

def get_object_export_procedure(obj: bpy.types.Object) -> BFU_SkeletonExportProcedure:
    value = obj.bfu_skeleton_export_procedure  # type: ignore
    if value == BFU_SkeletonExportProcedure.AUTO.value:
        from .. import bfu_addon_prefs
        value = bfu_addon_prefs.get_addon_preferences().preferred_skeleton_export_procedure
    for procedure in BFU_SkeletonExportProcedure:
        if value == procedure.value and procedure != BFU_SkeletonExportProcedure.AUTO:
            return procedure

    raise ValueError(f"Object {obj.name} has unknown skeleton export procedure {value!r}")

def get_resolved_skeleton_export_procedure(obj: bpy.types.Object) -> str:
    return get_object_export_procedure(obj).value

def get_obj_export_file_type(obj: bpy.types.Object) -> BFU_FileTypeEnum:
    return get_export_file_type(get_object_export_procedure(obj))

def get_export_file_type(procedure: BFU_SkeletonExportProcedure) -> BFU_FileTypeEnum:
    if procedure.value == BFU_SkeletonExportProcedure.STANDARD_FBX.value:
        return BFU_FileTypeEnum.FBX
    elif procedure.value == BFU_SkeletonExportProcedure.STANDARD_GLTF.value:
        return BFU_FileTypeEnum.GLTF
    return BFU_FileTypeEnum.UNKNOWN

def is_fbx_file_export(obj: bpy.types.Object) -> bool:
    return get_obj_export_file_type(obj).value == BFU_FileTypeEnum.FBX.value

def get_obj_skeleton_fbx_procedure_preset(obj: bpy.types.Object) -> Dict[str, Union[str, bool]]:
    return get_skeleton_procedure_preset(get_object_export_procedure(obj))

def get_skeleton_procedure_preset(procedure: BFU_SkeletonExportProcedure) -> Dict[str, Union[str, bool]]:
    preset: Dict[str, Union[str, bool]] = {}
    if procedure == BFU_SkeletonExportProcedure.STANDARD_FBX:
        preset["use_space_transform"] = True
        preset["axis_forward"] = '-Z'
        preset["axis_up"] = 'Y'
        preset["primary_bone_axis"] = 'Y'
        preset["secondary_bone_axis"] = 'X'
    return preset

def draw_object_export_procedure(layout: bpy.types.UILayout, obj: bpy.types.Object) -> bpy.types.UILayout:
    from ..bfu_ui.bfu_ui_utils import draw_export_procedure
    return draw_export_procedure(layout, obj, "bfu_skeleton_export_procedure", lambda: get_object_export_procedure(obj).value)

def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_skeleton_export_procedure',
        ]
    return preset_values

classes = (
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore

    bpy.types.Object.bfu_skeleton_export_procedure = bpy.props.EnumProperty(  # type: ignore
        name="Export Procedure",
        description=(
            "This will define how a skeleton should be exported."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        items=get_skeleton_export_procedure_enum_property_list(),
        default=get_default_skeleton_export_procedure(),
        )
    bpy.types.Object.bfu_resolved_skeleton_export_procedure = bpy.props.StringProperty(  # type: ignore
        name="Resolved Skeleton Export Procedure",
        description="Read-only export procedure after applying the Auto preference",
        get=get_resolved_skeleton_export_procedure,
        options={'SKIP_SAVE'},
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore

    del bpy.types.Object.bfu_resolved_skeleton_export_procedure  # type: ignore
    del bpy.types.Object.bfu_skeleton_export_procedure  # type: ignore