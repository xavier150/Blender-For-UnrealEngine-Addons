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

class BFU_CameraExportProcedure(str, Enum):
    AUTO = "auto"
    ADITIONAL_DATA_ONLY = "additional_data_only"
    STANDARD_FBX = "standard_fbx"
    STANDARD_GLTF = "standard_gltf"

    @staticmethod
    def default() -> "BFU_CameraExportProcedure":
        return BFU_CameraExportProcedure.AUTO

    @classmethod
    def _missing_(cls, value: object) -> "BFU_CameraExportProcedure":
        # Fallback for old scenes/transient states with empty or invalid value.
        return cls.default()

def get_camera_export_procedure_enum_property_list() -> List[Tuple[str, str, str, str, int]]:
    return [
        (BFU_CameraExportProcedure.AUTO.value,
            "Auto", "Use the preferred export procedure from the add-on preferences.",
            "PREFERENCES", 3),
        (BFU_CameraExportProcedure.ADITIONAL_DATA_ONLY.value,
            "Additional Data Only",
            "Export only additional data for camera.",
            "OUTLINER_OB_GROUP_INSTANCE",
            0),
        (BFU_CameraExportProcedure.STANDARD_GLTF.value,
            "Blender Standard (glTF 2.0)",
            "Standard glTF 2.0.",
            "OUTLINER_OB_GROUP_INSTANCE",
            2),
        (BFU_CameraExportProcedure.STANDARD_FBX.value,
            "Blender Standard (FBX)",
            "Standard fbx I/O.",
            "OUTLINER_OB_GROUP_INSTANCE",
            1),
        ]

def get_default_camera_export_procedure() -> str:
    return BFU_CameraExportProcedure.default().value

def get_obj_export_file_type(obj: bpy.types.Object) -> BFU_FileTypeEnum:
    return get_export_file_type(get_object_export_procedure(obj))

def get_export_file_type(procedure: BFU_CameraExportProcedure) -> BFU_FileTypeEnum:
    if procedure == BFU_CameraExportProcedure.STANDARD_FBX:
        return BFU_FileTypeEnum.FBX
    elif procedure == BFU_CameraExportProcedure.STANDARD_GLTF:
        return BFU_FileTypeEnum.GLTF
    else:
        return BFU_FileTypeEnum.UNKNOWN

def get_object_export_additional_data_only(obj: bpy.types.Object) -> bool:
    return get_object_export_procedure(obj).value == BFU_CameraExportProcedure.ADITIONAL_DATA_ONLY.value


def get_object_export_procedure(obj: bpy.types.Object) -> BFU_CameraExportProcedure:
    value = getattr(obj, "bfu_camera_export_procedure", None)
    if value == BFU_CameraExportProcedure.AUTO.value:
        from .. import bfu_addon_prefs
        value = bfu_addon_prefs.get_addon_preferences().preferred_camera_export_procedure
    for procedure in BFU_CameraExportProcedure:
        if value == procedure.value and procedure != BFU_CameraExportProcedure.AUTO:
            return procedure

    raise ValueError(f"Object {obj.name} has unknown camera export procedure {value!r}")

def get_resolved_camera_export_procedure(obj: bpy.types.Object) -> str:
    return get_object_export_procedure(obj).value

def get_camera_procedure_preset(procedure: BFU_CameraExportProcedure) -> Dict[str, Union[str, bool]]:
    preset: Dict[str, Union[str, bool]] = {}
    return preset

def draw_object_export_procedure(layout: bpy.types.UILayout, obj: bpy.types.Object) -> bpy.types.UILayout:
    from ..bfu_ui.bfu_ui_utils import draw_export_procedure
    return draw_export_procedure(layout, obj, "bfu_camera_export_procedure", lambda: get_object_export_procedure(obj).value)

def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_camera_export_procedure',
        ]
    return preset_values

classes = (
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore

    bpy.types.Object.bfu_camera_export_procedure = bpy.props.EnumProperty(  # type: ignore
        name="Export Procedure",
        description=(
            "This will define how a camera should be exported."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        items=get_camera_export_procedure_enum_property_list(),
        default=get_default_camera_export_procedure()
        )
    bpy.types.Object.bfu_resolved_camera_export_procedure = bpy.props.StringProperty(  # type: ignore
        name="Resolved Camera Export Procedure",
        description="Read-only export procedure after applying the Auto preference",
        get=get_resolved_camera_export_procedure,
        options={'SKIP_SAVE'},
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore

    del bpy.types.Object.bfu_resolved_camera_export_procedure  # type: ignore
    del bpy.types.Object.bfu_camera_export_procedure  # type: ignore