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


class BFU_ActiveTabEnum(str, Enum):
    OBJECT = "OBJECT"
    SCENE = "SCENE"

    @staticmethod
    def default() -> "BFU_ActiveTabEnum":
        return BFU_ActiveTabEnum.OBJECT


def get_active_tab_enum_property_list() -> List[Tuple[str, str, str, int]]:
    return [
        (BFU_ActiveTabEnum.OBJECT.value, "Object", "Object tab.", 0),
        (BFU_ActiveTabEnum.SCENE.value, "Scene", "Scene and world tab.", 1),
    ]


def get_active_tab_enum_property_default() -> str:
    return BFU_ActiveTabEnum.default().value


class BFU_ActiveObjectTabEnum(str, Enum):
    GENERAL = "GENERAL"
    ANIM = "ANIM"
    MISC = "MISC"
    ALL = "ALL"

    @staticmethod
    def default() -> "BFU_ActiveObjectTabEnum":
        return BFU_ActiveObjectTabEnum.GENERAL


def get_active_object_tab_enum_property_list() -> List[Tuple[str, str, str, int]]:
    return [
        (BFU_ActiveObjectTabEnum.GENERAL.value, "General", "General object tab.", 0),
        (BFU_ActiveObjectTabEnum.ANIM.value, "Animations", "Animations tab.", 1),
        (BFU_ActiveObjectTabEnum.MISC.value, "Misc", "Misc tab.", 2),
        (BFU_ActiveObjectTabEnum.ALL.value, "All", "All tabs.", 3),
    ]


def get_active_object_tab_enum_property_default() -> str:
    return BFU_ActiveObjectTabEnum.default().value


def get_scene_active_tab(scene: bpy.types.Scene) -> str:
    return scene.bfu_active_tab  # type: ignore[attr-defined]


def get_scene_active_object_tab(scene: bpy.types.Scene) -> str:
    return scene.bfu_active_object_tab  # type: ignore[attr-defined]


# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
)



def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.bfu_active_tab = bpy.props.EnumProperty(  # type: ignore[attr-defined]
            items=get_active_tab_enum_property_list(),
            default=get_active_tab_enum_property_default(),
            options={"HIDDEN", "SKIP_SAVE"}
        )
    

    bpy.types.Scene.bfu_active_object_tab = bpy.props.EnumProperty(  # type: ignore[attr-defined]
        items=get_active_object_tab_enum_property_list(),
        default=get_active_object_tab_enum_property_default(),
            options={"HIDDEN", "SKIP_SAVE"}
        )


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.bfu_active_object_tab  # type: ignore[attr-defined]
    del bpy.types.Scene.bfu_active_tab  # type: ignore[attr-defined]

