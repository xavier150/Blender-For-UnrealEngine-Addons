# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------


from typing import Callable, List, Union

import bpy

from ..bfu_propertys import bfu_scene_propertys

def draw_export_procedure(
    layout: bpy.types.UILayout,
    data: Union[bpy.types.Object, bpy.types.Collection],
    property_name: str,
    resolve: Callable[[], str],
) -> bpy.types.UILayout:
    column = layout.column(align=True)
    column.prop(data, property_name)
    if getattr(data, property_name) == "auto":
        value = resolve()
        prop = data.bl_rna.properties[property_name]
        if not isinstance(prop, bpy.types.EnumProperty):
            raise TypeError(f"{property_name} is not an enum property")
        item = prop.enum_items[value]
        name = {
            "standard_gltf": "glTF",
            "standard_fbx": "FBX",
            "standard_alembic": "Alembic",
        }.get(value, item.name)
        row = column.row()
        row.scale_y = 0.8
        row.label(text=f"Selected: {name}")
    return layout

def DisplayPropertyFilterList(active_tab:str, active_sub_tabs:List[str], include_all: bool = True) -> bool:
    # Define more easily the options which must be displayed or not

    scene = bpy.context.scene
    if scene is None:
        raise RuntimeError("An active scene is required for property filters")
    if bfu_scene_propertys.get_scene_active_tab(scene) == active_tab == "OBJECT":
        if bfu_scene_propertys.get_scene_active_object_tab(scene) in active_sub_tabs or (include_all and bfu_scene_propertys.get_scene_active_object_tab(scene) == "ALL"):
            return True
        
    if bfu_scene_propertys.get_scene_active_tab(scene) == active_tab == "SCENE":
        return True
    
    return False

def DisplayPropertyFilter(active_tab:str, active_sub_tab:str) -> bool:
    # Define more easily the options which must be displayed or not

    return DisplayPropertyFilterList(active_tab, [active_sub_tab], include_all=True)



classes = (
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

