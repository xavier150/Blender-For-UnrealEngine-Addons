# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import bpy

from . import bfu_camera_props

def get_camera_unreal_actor(camera: bpy.types.Object) -> str:
    # Engin ref:
    camera_type = bfu_camera_props.get_object_desired_camera_type(camera).value
    if camera_type == "REGULAR":
        return "/Script/Engine.CameraActor"
    elif camera_type == "CINEMATIC":
        return "/Script/CinematicCamera.CineCameraActor"
    elif camera_type == "ARCHVIS":
        return "/Script/ArchVisTools.ArchVisCineCameraActor"
    else:
        # Custom camera actor
        return bfu_camera_props.get_object_custom_camera_actor(camera)

def get_camera_unreal_actor_default(camera: bpy.types.Object) -> str:
    # Engin ref:
    camera_type = bfu_camera_props.get_object_desired_camera_type(camera).value
    if camera_type == "REGULAR":
        return "/Script/Engine.Default__CameraActor"
    elif camera_type == "CINEMATIC":
        return "/Script/CinematicCamera.Default__CineCameraActor"
    elif camera_type == "ARCHVIS":
        return "/Script/ArchVisTools.Default__ArchVisCineCameraActor"
    else:
        # Custom camera actor default
        return bfu_camera_props.get_object_custom_camera_default_actor(camera)

def get_camera_unreal_component(camera: bpy.types.Object) -> str:
    # Engin ref:
    camera_type = bfu_camera_props.get_object_desired_camera_type(camera).value
    if camera_type == "REGULAR":
        return "/Script/Engine.CameraComponent"
    elif camera_type == "CINEMATIC":
        return "/Script/CinematicCamera.CineCameraComponent"
    elif camera_type == "ARCHVIS":
        return "/Script/ArchVisTools.ArchVisCineCameraComponent"
    else:
        # Custom camera component
        return bfu_camera_props.get_object_custom_camera_component(camera)

def get_camera_unreal_projection(camera: bpy.types.Object) -> str:
    # Engin ref:
    camera_type = camera.data.type  # type: ignore
    if camera_type == "PERSP":
        return "Perspective"
    elif camera_type == "ORTHO":
        return "Orthographic"
    elif camera_type == "PANO":
        # Panoramic is not yet supported native in Unreal Engine.
        return "Perspective"
    else:
        print(f"Warning: Unsupported camera type '{camera_type}' for Unreal Engine export.")
        return "Perspective"