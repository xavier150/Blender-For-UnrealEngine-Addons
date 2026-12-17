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

class BFU_GroomExportProcedure(str, Enum):
    AUTO = "auto"
    STANDARD_ALEMBIC = "standard_alembic"

    @staticmethod
    def default() -> "BFU_GroomExportProcedure":
        return BFU_GroomExportProcedure.AUTO

    @classmethod
    def _missing_(cls, value: object) -> "BFU_GroomExportProcedure":
        # Fallback for old scenes/transient states with empty or invalid value.
        return cls.default()

def get_groom_export_procedure_enum_property_list() -> List[Tuple[str, str, str, str, int]]:
    return [
        (BFU_GroomExportProcedure.AUTO.value,
            "Auto", "Use the preferred export procedure from the add-on preferences.",
            "PREFERENCES", 2),
        (BFU_GroomExportProcedure.STANDARD_ALEMBIC.value,
            "Blender Standard",
            "Standard ALEMBIC.",
            "OUTLINER_OB_FONT",
            1),
        ]

def get_default_groom_export_procedure() -> str:
    return BFU_GroomExportProcedure.default().value

def get_obj_export_file_type(obj: bpy.types.Object) -> BFU_FileTypeEnum:
    return get_export_file_type(get_object_export_procedure(obj))

def get_export_file_type(procedure: BFU_GroomExportProcedure) -> BFU_FileTypeEnum:
    return BFU_FileTypeEnum.ALEMBIC

def get_object_export_procedure(obj: bpy.types.Object) -> BFU_GroomExportProcedure:
    value = getattr(obj, "bfu_groom_export_procedure", None)
    if value == BFU_GroomExportProcedure.AUTO.value:
        from .. import bfu_addon_prefs
        value = bfu_addon_prefs.get_addon_preferences().preferred_groom_export_procedure
    for procedure in BFU_GroomExportProcedure:
        if value == procedure.value and procedure != BFU_GroomExportProcedure.AUTO:
            return procedure

    raise ValueError(f"Object {obj.name} has unknown groom export procedure {value!r}")

def get_resolved_groom_export_procedure(obj: bpy.types.Object) -> str:
    return get_object_export_procedure(obj).value

def get_groom_procedure_preset(procedure: BFU_GroomExportProcedure) -> Dict[str, Union[str, bool]]:
    preset: Dict[str, Union[str, bool]] = {}
    return preset

def draw_object_export_procedure(layout: bpy.types.UILayout, obj: bpy.types.Object) -> bpy.types.UILayout:
    from ..bfu_ui.bfu_ui_utils import draw_export_procedure
    return draw_export_procedure(layout, obj, "bfu_groom_export_procedure", lambda: get_object_export_procedure(obj).value)

def get_preset_values() -> List[str]:
    preset_values = [
        'obj.bfu_groom_export_procedure',
        ]
    return preset_values

classes = (
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore
    
    bpy.types.Object.bfu_groom_export_procedure = bpy.props.EnumProperty(  # type: ignore
        name="Export Procedure",
        description=(
            "This will define how a groom animation should be exported."
            ),
        override={'LIBRARY_OVERRIDABLE'},
        items=get_groom_export_procedure_enum_property_list(),
        default=get_default_groom_export_procedure()
        )
    bpy.types.Object.bfu_resolved_groom_export_procedure = bpy.props.StringProperty(  # type: ignore
        name="Resolved Groom Export Procedure",
        description="Read-only export procedure after applying the Auto preference",
        get=get_resolved_groom_export_procedure,
        options={'SKIP_SAVE'},
        )

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore

    del bpy.types.Object.bfu_resolved_groom_export_procedure  # type: ignore
    del bpy.types.Object.bfu_groom_export_procedure  # type: ignore