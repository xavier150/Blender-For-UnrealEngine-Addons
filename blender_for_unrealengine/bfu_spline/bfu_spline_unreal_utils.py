# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import bpy

from . import bfu_spline_props

def get_spline_unreal_component(spline: bpy.types.Object) -> str:
    # Engin ref:
    spline_type = bfu_spline_props.get_object_desired_spline_type(spline)
    if spline_type == bfu_spline_props.BFU_SplineDesiredComponent.SPLINE.value:
        return "/Script/Engine.SplineComponent"
    else:
        return bfu_spline_props.get_object_custom_spline_component(spline)
    