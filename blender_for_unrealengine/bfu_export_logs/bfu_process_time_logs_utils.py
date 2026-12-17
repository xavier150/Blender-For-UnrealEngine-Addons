# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from typing import List, Union

import bpy

from . import bfu_process_time_logs_types


def get_process_time_logs() -> Union[List[bfu_process_time_logs_types.BFU_OT_ExportProcessTimeLog], "bpy.types.bpy_prop_collection[bfu_process_time_logs_types.BFU_OT_ExportProcessTimeLog]"]:
    if bpy.context is None:
        return []
    scene = bpy.context.scene
    if scene is None:
        raise RuntimeError("An active scene is required for export time logs")
    return bfu_process_time_logs_types.get_scene_process_time_logs(scene)

def start_time_log(process_info: str) -> bfu_process_time_logs_types.SafeTimeLogHandle:
    process_task_proxy = bfu_process_time_logs_types.SafeTimeLogHandle()
    process_task_proxy.start_timer(process_info)
    return process_task_proxy

def clear_process_time_logs():
    if bpy.context is None:
        return
    scene = bpy.context.scene
    if scene is None:
        raise RuntimeError("An active scene is required for export time logs")
    bfu_process_time_logs_types.set_scene_export_process_current_sub_step(scene, 0)
    bfu_process_time_logs_types.set_scene_export_process_faster_time(scene, 0)
    bfu_process_time_logs_types.set_scene_export_process_slower_time(scene, 0)
    bfu_process_time_logs_types.clear_scene_process_time_logs(scene)

def get_process_time_logs_details():
    export_log = ""
    for log in get_process_time_logs():
        export_log += f"- {log.get_process_detail()} \n"

    return export_log