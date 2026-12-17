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

class BFU_CollectionExportProcedure(str, Enum):
    AUTO = "auto"
    STANDARD_FBX = "standard_fbx"
    STANDARD_GLTF = "standard_gltf"

    @staticmethod
    def default() -> "BFU_CollectionExportProcedure":
        return BFU_CollectionExportProcedure.AUTO

    @classmethod
    def _missing_(cls, value: object) -> "BFU_CollectionExportProcedure":
        # Fallback for old scenes/transient states with empty or invalid value.
        return cls.default()

def get_collection_export_procedure_enum_property_list() -> List[Tuple[str, str, str, str, int]]:
    return [
        # Index 1 is reserved for the deprecated custom_fbx_export.
        (BFU_CollectionExportProcedure.AUTO.value,
            "Auto", "Use the preferred export procedure from the add-on preferences.",
            "PREFERENCES", 4),
        (BFU_CollectionExportProcedure.STANDARD_GLTF.value,
            "Blender Standard (glTF 2.0)",
            "Standard glTF 2.0.",
            "OUTLINER_OB_GROUP_INSTANCE",
            3),
        (BFU_CollectionExportProcedure.STANDARD_FBX.value,
            "Blender Standard (FBX)",
            "Standard fbx I/O.",
            "OUTLINER_OB_GROUP_INSTANCE",
            2),
        ]

def get_default_collection_export_procedure() -> str:
    return BFU_CollectionExportProcedure.default().value

def get_col_export_type(col: bpy.types.Collection) -> BFU_FileTypeEnum:
    return get_export_file_type(get_col_export_procedure(col))

def get_export_file_type(procedure: BFU_CollectionExportProcedure) -> BFU_FileTypeEnum: # Object.bfu_static_collection_export_procedure
    if procedure == BFU_CollectionExportProcedure.STANDARD_FBX:
        return BFU_FileTypeEnum.FBX
    elif procedure == BFU_CollectionExportProcedure.STANDARD_GLTF:
        return BFU_FileTypeEnum.GLTF
    raise ValueError(f"Collection export procedure {procedure.value!r} must be resolved before use")

def get_col_export_procedure(col: bpy.types.Collection) -> BFU_CollectionExportProcedure:
    value = getattr(col, "bfu_static_collection_export_procedure", None)
    if value == BFU_CollectionExportProcedure.AUTO.value:
        from .. import bfu_addon_prefs
        value = bfu_addon_prefs.get_addon_preferences().preferred_collection_export_procedure
    for procedure in BFU_CollectionExportProcedure:
        if value == procedure.value and procedure != BFU_CollectionExportProcedure.AUTO:
            return procedure

    raise ValueError(f"Collection {col.name} has unknown export procedure {value!r}")

def get_resolved_static_collection_export_procedure(col: bpy.types.Collection) -> str:
    return get_col_export_procedure(col).value

def get_col_procedure_preset(procedure: BFU_CollectionExportProcedure) -> Dict[str, Union[str, bool]]:
    preset: Dict[str, Union[str, bool]] = {}
    return preset

def draw_col_export_procedure(layout: bpy.types.UILayout, col: bpy.types.Collection) -> bpy.types.UILayout:
    from ..bfu_ui.bfu_ui_utils import draw_export_procedure
    return draw_export_procedure(layout, col, "bfu_static_collection_export_procedure", lambda: get_col_export_procedure(col).value)

def get_preset_values() -> List[str]:
    preset_values = [
        'col.bfu_static_collection_export_procedure',
        ]
    return preset_values

classes = (
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore

    bpy.types.Collection.bfu_static_collection_export_procedure = bpy.props.EnumProperty(  # type: ignore
        name="Export Procedure",
        description=(
            "This will define how a collection should be exported."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        items=get_collection_export_procedure_enum_property_list(),
        default=get_default_collection_export_procedure(),
        )
    bpy.types.Collection.bfu_resolved_static_collection_export_procedure = bpy.props.StringProperty(  # type: ignore
        name="Resolved Static Collection Export Procedure",
        description="Read-only export procedure after applying the Auto preference",
        get=get_resolved_static_collection_export_procedure,
        options={'SKIP_SAVE'},
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore

    del bpy.types.Collection.bfu_resolved_static_collection_export_procedure  # type: ignore
    del bpy.types.Collection.bfu_static_collection_export_procedure  # type: ignore