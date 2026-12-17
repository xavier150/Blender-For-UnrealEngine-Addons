# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from typing import List

import bpy

from .. import bfu_export_control
from . import bfu_modular_skeletal_mesh_props
from .bfu_modular_skeletal_mesh_type import BFU_UI_ModularSkeletalSpecifiedPartsMeshs, BFU_UI_ModularSkeletalSpecifiedPartsMeshItem

def get_modular_skeletal_specified_parts_meshs_template(obj: bpy.types.Object) -> BFU_UI_ModularSkeletalSpecifiedPartsMeshs:
    return obj.bfu_modular_skeletal_specified_parts_meshs_template  # type: ignore[attr-defined]

def get_modular_skeletal_specified_parts_active_index(obj: bpy.types.Object) -> int:
    return get_modular_skeletal_specified_parts_meshs_template(obj).get_active_index()  # type: ignore

def get_modular_objects_from_part(part: BFU_UI_ModularSkeletalSpecifiedPartsMeshItem) -> List[bpy.types.Object]:
    objects: List[bpy.types.Object] = []
    scene = bpy.context.scene
    if scene is None:
        raise ValueError("No active scene found in the current Blender context.")
    

    for skeletal_part in part.skeletal_parts.get_template_collection():
        if skeletal_part.enabled:

            if skeletal_part.target_type == 'OBJECT':
                # Object target
                if skeletal_part.obj:
                    if bfu_export_control.bfu_export_control_utils.is_not_dont_export(skeletal_part.obj):
                        if skeletal_part.obj.library is None: # type: ignore
                            if skeletal_part.obj.name in scene.objects:
                                objects.append(skeletal_part.obj)
                            else:
                                print(f"Warning: Object '{skeletal_part.obj.name}' is not present in the current scene!")
                        else:
                            # When the object come from a linked library, get the scene reference
                            scene_obj = scene.objects.get(skeletal_part.obj.name)
                            if scene_obj:
                                if scene_obj.name in scene.objects:
                                    objects.append(scene_obj)
                                else:
                                    print(f"Warning: Object '{scene_obj.name}' from linked library is not present in the current scene!")

            elif skeletal_part.target_type == 'COLLECTION':
                # Objects from collection target
                if skeletal_part.collection:
                    for collection_obj in skeletal_part.collection.objects:
                        if bfu_export_control.bfu_export_control_utils.is_not_dont_export(collection_obj):
                            if collection_obj.library is None: # type: ignore
                                if collection_obj.name in scene.objects:
                                    objects.append(collection_obj)
                                else:
                                    print(f"Warning: Object '{collection_obj.name}' is not present in the current scene!")
                            else:
                                # When the object come from a linked library, get the scene reference
                                scene_obj = scene.objects.get(collection_obj.name)
                                if scene_obj:
                                    if scene_obj.name in scene.objects:
                                        objects.append(scene_obj)
                                    else:
                                        print(f"Warning: Object '{scene_obj.name}' from linked library is not present in the current scene!")
    return objects

def modular_mode_is_all_in_one(obj: bpy.types.Object) -> bool:
    return bfu_modular_skeletal_mesh_props.get_object_modular_skeletal_mesh_mode_enum(obj).is_all_in_one()

def modular_mode_is_every_meshs(obj: bpy.types.Object) -> bool:
    return bfu_modular_skeletal_mesh_props.get_object_modular_skeletal_mesh_mode_enum(obj).is_every_meshs()

def modular_mode_is_specified_parts(obj: bpy.types.Object) -> bool:
    return bfu_modular_skeletal_mesh_props.get_object_modular_skeletal_mesh_mode_enum(obj).is_specified_parts()