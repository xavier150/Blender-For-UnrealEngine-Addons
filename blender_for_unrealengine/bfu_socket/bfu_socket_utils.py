# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import math
from typing import List, Any, Dict, Tuple

import bpy
import mathutils

from .. import bbpl
from .. import bfu_addon_prefs
from .. import bfu_basics
from .. import bfu_export_control
from .. import bfu_skeletal_mesh
from .. import bfu_static_mesh
from .. import bfu_unreal_utils
from .. import bfu_utils
from ..bfu_skeletal_mesh.bfu_export_procedure import BFU_SkeletonExportProcedure
from . import bfu_socket_props
from .bfu_socket_types import SocketType



def is_a_socket(obj: bpy.types.Object) -> bool:
    '''
    Retrun True is object is an Socket.
    https://docs.unrealengine.com/en-US/WorkingWithContent/Importing/FBX/StaticMeshes/#sockets
    '''
    prefix_list: List[str] = SocketType.get_prefix_list()

    if obj.data is None and obj.type == 'EMPTY':
        if obj.name.startswith(tuple(prefix_list)):
            return True
    return False

def get_socket_desired_children(target_obj: bpy.types.Object) -> List[bpy.types.Object]:
    sockets: List[bpy.types.Object] = []
    for obj in bfu_utils.get_export_desired_childs(target_obj):
        if is_a_socket(obj):
            sockets.append(obj)

    return sockets

def set_sockets_export_name(socket: bpy.types.Object) -> str:
    '''
    Get the current socket custom name
    '''
    if bfu_socket_props.get_object_use_socket_custom_name(socket):
        return bfu_socket_props.get_object_socket_custom_name(socket)
    return socket.name[7:]

def get_static_export_should_rescale_sockets(obj: bpy.types.Object) -> bool:
    # This will return if the socket should be rescale.

    scene = bpy.context.scene
    if scene is None:
        raise Exception("No active scene found.")

    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    if addon_prefs.rescale_sockets_at_export == "auto":
        if scene.unit_settings:
            if bfu_static_mesh.bfu_static_mesh_utils.is_fbx_static_mesh(obj):
                if scene.unit_settings.scale_length == 0.01:
                    return False  # False because that useless to rescale at 1.
            elif bfu_static_mesh.bfu_static_mesh_utils.is_gltf_static_mesh(obj):
                if scene.unit_settings.scale_length == 1:
                    return False  # False because that useless to rescale at 1.
        return True
    if addon_prefs.rescale_sockets_at_export == "custom_rescale":
        return True
    if addon_prefs.rescale_sockets_at_export == "dont_rescale":
        return False
    return False

def get_skeletal_export_should_rescale_sockets(obj: bpy.types.Object) -> bool:
    # This will return if the socket should be rescale.

    scene = bpy.context.scene
    if scene is None:
        raise Exception("No active scene found.")

    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    if addon_prefs.rescale_sockets_at_export == "auto":
        if scene.unit_settings:
            if bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_fbx_skeletal_mesh(obj):
                if scene.unit_settings.scale_length == 0.01:
                    return False  # False because that useless to rescale at 1.
            elif bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_gltf_skeletal_mesh(obj):
                if scene.unit_settings.scale_length == 1:
                    return False  # False because that useless to rescale at 1.
        return True
    if addon_prefs.rescale_sockets_at_export == "custom_rescale":
        return True
    if addon_prefs.rescale_sockets_at_export == "dont_rescale":
        return False
    return False

def get_static_export_rescale_socket_factor(obj: bpy.types.Object) -> float:
    # This will return the rescale factor.

    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    if addon_prefs.rescale_sockets_at_export == "auto":
        if bfu_static_mesh.bfu_static_mesh_utils.is_fbx_static_mesh(obj):
            return 1/(100*bfu_utils.get_scene_unit_scale())
        elif bfu_static_mesh.bfu_static_mesh_utils.is_gltf_static_mesh(obj):
            return 1/(1*bfu_utils.get_scene_unit_scale())
        return 1.0
    else:
        return addon_prefs.static_sockets_imported_size
    
def get_skeletal_export_rescale_socket_factor(obj: bpy.types.Object) -> float:
    # This will return the rescale factor.

    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    if addon_prefs.rescale_sockets_at_export == "auto":
        if bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_fbx_skeletal_mesh(obj):
            return 1/(100*bfu_utils.get_scene_unit_scale())
        elif bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_gltf_skeletal_mesh(obj):
            return 1/(1*bfu_utils.get_scene_unit_scale())
        return 1.0
    else:
        return addon_prefs.skeletal_sockets_imported_size
    
def get_skeletal_spacing_export_rescale_socket_factor(obj: bpy.types.Object) -> float:
    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    if addon_prefs.rescale_sockets_at_export == "auto":
        if bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_fbx_skeletal_mesh(obj):
            return 100*bfu_utils.get_scene_unit_scale()
        elif bfu_skeletal_mesh.bfu_skeletal_mesh_utils.is_gltf_skeletal_mesh(obj):
            return 1*bfu_utils.get_scene_unit_scale()
        return 1.0
    else:
        return 1.0



def get_skeletal_mesh_socket_data(obj: bpy.types.Object, invert_ordered: bool = False) -> List[Dict[str, Any]]:

    if not isinstance(obj.data, bpy.types.Armature):
        return []

    sockets: List[bpy.types.Object] = []

    for socket in get_socket_desired_children(obj):
        sockets.append(socket)

    socket_dict: Dict[str, Dict[str, Any]] = {}

    for socket in sockets:
        socket_parent = socket.parent

        if socket_parent is None:
            print("Socket ", socket.name, " parent is None!")
            break
        if not isinstance(socket_parent.data, bpy.types.Armature):
            print("Socket parent", socket_parent.name, " parent is not an Armature!")
            break

        # Found the deform bone parent to use.
        if bfu_skeletal_mesh.bfu_skeletal_mesh_props.get_object_export_deform_only(socket_parent):
            b = bfu_basics.get_first_deform_bone_parent(socket_parent.data.bones[socket.parent_bone])
        else:
            b = socket_parent.data.bones[socket.parent_bone]

        # get_skeletal_mesh_socket_data should get the data without doing any pose resets
        # TODO: What was the use? I commented it out for now.
        # bbpl.anim_utils.reset_armature_pose(socket_parent)

        # GetRelativePosition
        bml: mathutils.Matrix = b.matrix_local  # Bone
        am: mathutils.Matrix = socket_parent.matrix_world  # Armature
        em: mathutils.Matrix = socket.matrix_world  # Socket
        
        
        object_export_procedure: BFU_SkeletonExportProcedure = bfu_skeletal_mesh.bfu_export_procedure.get_object_export_procedure(obj)

        # Calculate relative matrix depending on the export procedure
        if object_export_procedure.value == BFU_SkeletonExportProcedure.STANDARD_GLTF.value:
            relative_matrix = (bml.inverted() @ am.inverted() @ em)
            relative_matrix = mathutils.Matrix.Rotation(math.radians(90), 4, 'X') @ relative_matrix
        elif object_export_procedure.value == BFU_SkeletonExportProcedure.STANDARD_FBX.value:
            relative_matrix = (bml.inverted() @ am.inverted() @ em)
        elif object_export_procedure.value == BFU_SkeletonExportProcedure.CUSTOM_FBX_EXPORT.value:
            relative_matrix = (bml.inverted() @ am.inverted() @ em)
            relative_matrix = mathutils.Matrix.Rotation(math.radians(90), 4, 'Y') @ relative_matrix
            relative_matrix = mathutils.Matrix.Rotation(math.radians(-90), 4, 'Z') @ relative_matrix
        else:
            raise ValueError("Unknown export procedure!")
        
        # Decompose matrix
        t = relative_matrix.to_translation() * get_skeletal_spacing_export_rescale_socket_factor(obj)
        r = relative_matrix.to_euler()
        s = socket.scale

        # Convert to array for Json and apply final change of axis
        if object_export_procedure.value == BFU_SkeletonExportProcedure.STANDARD_GLTF.value:
            array_location: List[float] = [t[0]*100, t[1]*-100, t[2]*100]
            array_rotation: List[float] = [math.degrees(r[0]), math.degrees(r[1])*-1, math.degrees(r[2])*-1]
            array_scale: List[float] = [s[0], s[1], s[2]]
        elif object_export_procedure.value == BFU_SkeletonExportProcedure.STANDARD_FBX.value:
            array_location: List[float] = [t[0], t[1]*-1, t[2]]
            array_rotation: List[float] = [math.degrees(r[0]), math.degrees(r[1])*-1, math.degrees(r[2])*-1]
            array_scale: List[float] = [s[0], s[1], s[2]]
        elif object_export_procedure.value == BFU_SkeletonExportProcedure.CUSTOM_FBX_EXPORT.value:
            array_location: List[float] = [t[0], t[1]*-1, t[2]]
            array_rotation: List[float] = [math.degrees(r[0]), math.degrees(r[1])*-1, math.degrees(r[2])*-1]
            array_scale = [s[0], s[1], s[2]]
        else:
            raise ValueError("Unknown export procedure")



        my_sockets: Dict[str, Any] = {}
        socket_name = set_sockets_export_name(socket)
        my_sockets["SocketName"] = socket_name
        my_sockets["BoneName"] = b.name.replace('.', '_')
        my_sockets["Location"] = array_location
        my_sockets["Rotation"] = array_rotation
        my_sockets["Scale"] = array_scale
        socket_dict[socket_name] = my_sockets  

    # Sort the sockets by name
    orderred_socket_data: List[Dict[str, Any]] = []
    socket_names = list(socket_dict.keys())
    if invert_ordered:
        ordered_socket_names = sorted(socket_names, key=lambda x: x.lower(), reverse=True)
    else:
        ordered_socket_names = sorted(socket_names, key=lambda x: x.lower())
    
    for socket_name in ordered_socket_names:
        orderred_socket_data.append(socket_dict[socket_name])

    return orderred_socket_data

def get_all_scene_socket_objs() -> List[bpy.types.Object]:
    # Get any socket objects from bpy.context.scene.objects or List if valid.
    scene = bpy.context.scene
    if scene is None:
        raise ValueError("No active scene found!")
    
    objs = scene.objects
    prefix_list: List[str] = SocketType.get_prefix_list()

    socket_objs: List[bpy.types.Object] = []
    for obj in objs:
        if obj.data is None and obj.type == 'EMPTY':
            if obj.name.startswith(tuple(prefix_list)):
                socket_objs.append(obj)
    
    return socket_objs

def fix_scene_socket_export_type() -> int:
    # Corrects bad properties
    objs = get_all_scene_socket_objs()
    return fix_socket_export_type(objs)

def fix_socket_export_type(obj_list: List[bpy.types.Object]) -> int:
    # Corrects bad properties
    fixed_sockets = 0
    for obj in obj_list:
        if bfu_export_control.bfu_export_control_utils.is_export_self(obj):
            bfu_export_control.bfu_export_control_utils.set_auto(obj)
            fixed_sockets += 1
    return fixed_sockets

def fix_scene_socket_names() -> int:
    # Updates hierarchy names
    objs: List[bpy.types.Object] = get_all_scene_socket_objs()
    return fix_socket_names(objs)

def fix_socket_names(obj_List: List[bpy.types.Object]) -> int:
    fixed_socket_names: int = 0
    for obj in obj_List:
        for member in SocketType:
            if obj.name.startswith(member.get_unreal_engine_prefix()):
                update_length = update_socket_names(member, [obj])
                fixed_socket_names += update_length

    return fixed_socket_names

def update_socket_names(socket_type: SocketType, objList: List[bpy.types.Object]) -> int:
    # Update socket names for Unreal Engine.

    update_length: int = 0
    for obj in objList:
        ownerObj = obj.parent

        if ownerObj is not None:
            if obj != ownerObj:
                if obj.data is None and obj.type == 'EMPTY':
                    # StaticMesh Socket
                    if socket_type.value == SocketType.STATIC_SOCKET.value:
                        if ownerObj.type == 'MESH':
                            if not is_a_socket(obj):
                                new_name = bfu_unreal_utils.generate_name_for_unreal_engine("SOCKET_"+obj.name, obj.name)
                                if new_name != obj.name:
                                    obj.name = new_name 
                                    update_length += 1

                    # SkeletalMesh Socket
                    if socket_type.value == SocketType.SKELETAL_SOCKET.value:
                        if ownerObj.type == 'ARMATURE':
                            if not is_a_socket(obj):
                                new_name = bfu_unreal_utils.generate_name_for_unreal_engine("SOCKET_"+obj.name, obj.name)
                                if new_name != obj.name:
                                    obj.name = new_name 
                                    update_length += 1
    return update_length

def fix_scene_sockets() -> Tuple[int, int]:
    objs: List[bpy.types.Object] = get_all_scene_socket_objs()
    fixed_sockets_export = fix_socket_export_type(objs)
    fixed_socket_names = fix_socket_names(objs)
    return fixed_sockets_export, fixed_socket_names

def convert_to_unrealengine_socket(
    socket_owner: bpy.types.Object, 
    objs_to_convert: List[bpy.types.Object], 
    socket_type: SocketType
) -> List[bpy.types.Object]:
    # Convert objects to Unreal Engine Sockets

    def deselect_all_except_active() -> None:
        if bpy.context.selected_objects:
            for obj in bpy.context.selected_objects:
                if obj != bpy.context.active_object:
                    obj.select_set(False)

    converted_objs: List[bpy.types.Object] = []

    for obj in objs_to_convert:
        deselect_all_except_active()
        obj.select_set(True)
        if obj != socket_owner:
            if obj.data is None and obj.type == 'EMPTY':

                # StaticMesh Socket
                if socket_type.value == SocketType.STATIC_SOCKET.value:
                    if isinstance(socket_owner.data, bpy.types.Mesh):
                        if is_a_socket(obj):
                            # Update the name if needed
                            obj.name = bfu_unreal_utils.generate_name_for_unreal_engine(obj.name, obj.name)
                        else:
                            # Set a new name using the owner name as reference
                            obj.name = bfu_unreal_utils.generate_name_for_unreal_engine("SOCKET_"+socket_owner.name, obj.name)
                        bpy.ops.object.parent_set(type='OBJECT',keep_transform=True)
                        converted_objs.append(obj)

                # SkeletalMesh Socket
                if socket_type.value == SocketType.SKELETAL_SOCKET.value:
                    if isinstance(socket_owner.data, bpy.types.Armature):
                        if is_a_socket(obj):
                            # Update the name if needed
                            obj.name = bfu_unreal_utils.generate_name_for_unreal_engine(obj.name, obj.name)
                        else:
                            # Set a new name using the owner name as reference
                            obj.name = bfu_unreal_utils.generate_name_for_unreal_engine("SOCKET_"+socket_owner.name, obj.name)
                        bpy.ops.object.parent_set(type='BONE',keep_transform=True)
                        converted_objs.append(obj)

    deselect_all_except_active()
    for obj in objs_to_convert:
        obj.select_set(True)  # Resets previous selected object
    return converted_objs

def convert_select_to_unrealengine_socket(socket_type: SocketType) -> List[bpy.types.Object]:
    # Convert selected objects to Unreal Engine Sockets

    if bpy.context.selected_objects is None:
        print("No selected objects found!")
        return []
    if bpy.context.active_object is None:
        print("No active object found!")
        return []
    if len(bpy.context.selected_objects) < 2:
        print("Please select two objects. (Active object is the owner of the collision)")
        return []
    
    # Convert sequence to list.
    return convert_to_unrealengine_socket(bpy.context.active_object, list(bpy.context.selected_objects), socket_type)

def get_import_skeletal_mesh_socket_script_command(obj: bpy.types.Object) -> str:

    if obj and isinstance(obj.data, bpy.types.Armature):
        sockets = get_skeletal_mesh_socket_data(obj, True)
        t = "SocketCopyPasteBuffer" + "\n"
        t += "NumSockets=" + str(len(sockets)) + "\n"
        t += "IsOnSkeleton=1" + "\n"
        for socket in sockets:
            t += "Begin Object Class=/Script/Engine.SkeletalMeshSocket" + "\n"
            t += "\t" + 'SocketName="' + socket["SocketName"] + '"' + "\n"
            t += "\t" + 'BoneName="' + socket["BoneName"] + '"' + "\n"
            loc = socket["Location"]
            r = socket["Rotation"]
            s = socket["Scale"]
            t += "\t" + 'RelativeLocation=' + "(X="+str(loc[0])+",Y="+str(loc[1])+",Z="+str(loc[2])+")" + "\n"
            t += "\t" + 'RelativeRotation=' + "(Pitch="+str(r[1])+",Yaw="+str(r[2])+",Roll="+str(r[0])+")" + "\n"
            t += "\t" + 'RelativeScale=' + "(X="+str(s[0])+",Y="+str(s[1])+",Z="+str(s[2])+")" + "\n"
            t += "End Object" + "\n"
        return t
    return "Please select an armature."
    
def set_sockets_export_transform(obj: bpy.types.Object):
    '''
    Save the previous transform and apply the Unreal Engine transform for export.
    '''

    # Save socket transform for reset after export.
    for socket in get_socket_desired_children(obj):
        socket["BFU_PreviousSocketScale"] = socket.scale
        socket["BFU_PreviousSocketLocation"] = socket.location
        socket["BFU_PreviousSocketRotationEuler"] = socket.rotation_euler

    # Set socket Transform for Unreal
    addon_prefs = bfu_addon_prefs.get_addon_preferences()
    for socket in get_socket_desired_children(obj):
        if get_static_export_should_rescale_sockets(obj):
            socket.delta_scale *= get_static_export_rescale_socket_factor(obj)

        if bfu_static_mesh.bfu_static_mesh_utils.is_fbx_static_mesh(obj):
            if addon_prefs.fbx_static_sockets_add_90x:
                savedScale = socket.scale.copy()
                savedLocation = socket.location.copy()
                AddMat = mathutils.Matrix.Rotation(math.radians(90.0), 4, 'X')
                socket.matrix_world = socket.matrix_world @ AddMat
                socket.scale.x = savedScale.x
                socket.scale.z = savedScale.y
                socket.scale.y = savedScale.z
                socket.location = savedLocation