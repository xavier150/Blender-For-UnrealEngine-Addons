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

class BFU_StaticExportProcedure(Enum):
    AUTO = "auto"
    STANDARD_FBX = "standard_fbx"
    STANDARD_GLTF = "standard_gltf"

    @staticmethod
    def default() -> "BFU_StaticExportProcedure":
        return BFU_StaticExportProcedure.AUTO
    
    def is_fbx(self) -> bool:
        return self.value == BFU_StaticExportProcedure.STANDARD_FBX.value
    
    def is_gltf(self) -> bool:
        return self.value == BFU_StaticExportProcedure.STANDARD_GLTF.value

def get_blender_default() -> str:
    return BFU_StaticExportProcedure.default().value

def get_blender_enum_property_list() -> List[Tuple[str, str, str, str, int]]:
    return [
        # Index 1 is reserved for the deprecated custom_fbx_export.
        (BFU_StaticExportProcedure.AUTO.value,
            "Auto", "Use the preferred export procedure from the add-on preferences.",
            "PREFERENCES", 4),
        (BFU_StaticExportProcedure.STANDARD_GLTF.value,
            "Blender Standard (glTF 2.0)",
            "Standard glTF 2.0.",
            "OUTLINER_OB_GROUP_INSTANCE",
            3),
        (BFU_StaticExportProcedure.STANDARD_FBX.value,
            "Blender Standard (FBX)",
            "Standard fbx I/O.",
            "OUTLINER_OB_GROUP_INSTANCE",
            2),
        ]

def get_object_export_procedure(obj: bpy.types.Object) -> BFU_StaticExportProcedure:
    value = obj.bfu_static_export_procedure  # type: ignore
    if value == BFU_StaticExportProcedure.AUTO.value:
        from .. import bfu_addon_prefs
        value = bfu_addon_prefs.get_addon_preferences().preferred_static_export_procedure
    for procedure in BFU_StaticExportProcedure:
        if value == procedure.value and procedure != BFU_StaticExportProcedure.AUTO:
            return procedure

    raise ValueError(f"Object {obj.name} has unknown static export procedure {value!r}")

def get_resolved_static_export_procedure(obj: bpy.types.Object) -> str:
    return get_object_export_procedure(obj).value

def get_obj_export_file_type(obj: bpy.types.Object) -> BFU_FileTypeEnum:
    return get_export_file_type(get_object_export_procedure(obj))

def get_export_file_type(procedure: BFU_StaticExportProcedure) -> BFU_FileTypeEnum: # Object.bfu_static_export_procedure
    if procedure == BFU_StaticExportProcedure.STANDARD_FBX:
        return BFU_FileTypeEnum.FBX
    elif procedure == BFU_StaticExportProcedure.STANDARD_GLTF:
        return BFU_FileTypeEnum.GLTF
    raise ValueError(f"Static export procedure {procedure.value!r} must be resolved before use")

def get_obj_static_fbx_procedure_preset(obj: bpy.types.Object) -> Dict[str, Union[bool, str]]:
    return get_static_fbx_procedure_preset(get_object_export_procedure(obj))

def get_static_fbx_procedure_preset(procedure: BFU_StaticExportProcedure) -> Dict[str, Union[bool, str]]: # Object.bfu_static_export_procedure
    preset: Dict[str, Union[bool, str]] = {}
    preset["use_space_transform"]=True
    preset["axis_forward"]='-Z'
    preset["axis_up"]='Y'

    return preset

def get_obj_can_edit_scale(obj: bpy.types.Object)-> bool:
    return get_can_edit_scale(get_object_export_procedure(obj))

def get_can_edit_scale(procedure: BFU_StaticExportProcedure)-> bool: # Object.bfu_static_export_procedure
    if procedure == BFU_StaticExportProcedure.STANDARD_GLTF:
        # bpy.ops.export_scene.gltf() don't have global_scale
        return False

    return True

def draw_object_export_procedure(layout: bpy.types.UILayout, obj: bpy.types.Object) -> bpy.types.UILayout:
    from ..bfu_ui.bfu_ui_utils import draw_export_procedure
    return draw_export_procedure(layout, obj, "bfu_static_export_procedure", lambda: get_object_export_procedure(obj).value)

def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_static_export_procedure',
        ]
    return preset_values

classes = (
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore

    bpy.types.Object.bfu_static_export_procedure = bpy.props.EnumProperty( # type: ignore
        name="Export Procedure",
        description=(
            "This will define how a static mesh should be exported."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        items=get_blender_enum_property_list(),
        default=get_blender_default(),
        )
    bpy.types.Object.bfu_resolved_static_export_procedure = bpy.props.StringProperty(  # type: ignore
        name="Resolved Static Export Procedure",
        description="Read-only export procedure after applying the Auto preference",
        get=get_resolved_static_export_procedure,
        options={'SKIP_SAVE'},
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore

    del bpy.types.Object.bfu_resolved_static_export_procedure  # type: ignore
    del bpy.types.Object.bfu_static_export_procedure # type: ignore