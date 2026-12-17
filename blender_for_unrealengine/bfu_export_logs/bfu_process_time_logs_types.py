# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import time
from typing import TYPE_CHECKING, Optional

import bpy

from .. import bpl


class BFU_OT_ExportProcessTimeLog(bpy.types.PropertyGroup):

    process_id: bpy.props.StringProperty()  # type: ignore
    process_info: bpy.props.StringProperty()  # type: ignore
    start_time: bpy.props.FloatProperty(default=0.0)  # type: ignore
    end_time: bpy.props.FloatProperty(default=0.0)  # type: ignore
    sub_step: bpy.props.IntProperty(default=0)  # type: ignore
    finished_success: bpy.props.BoolProperty(default=False)  # type: ignore

    if TYPE_CHECKING:
        process_id: str
        process_info: str
        start_time: float
        end_time: float
        sub_step: int
        finished_success: bool

    def start_timer(self, process_id: str, process_info: str) -> float:
        if bpy.context is None:
            return 0.0
        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")

        self.process_id = process_id
        self.process_info = process_info
        self.sub_step = get_scene_export_process_current_sub_step(scene)
        self.start_time = time.perf_counter()

        # Increment the sub step counter
        set_scene_export_process_current_sub_step(scene, get_scene_export_process_current_sub_step(scene) + 1)
        
        return self.start_time

    def finish_timer(self) -> float:
        if bpy.context is None:
            return 0.0
        
        self.end_time = time.perf_counter()
        self.finished_success = True

        # Decrement the sub step counter
        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")
        set_scene_export_process_current_sub_step(scene, get_scene_export_process_current_sub_step(scene) - 1)

        elapsed_time = self.end_time - self.start_time
        if elapsed_time < get_scene_export_process_faster_time(scene):
            set_scene_export_process_faster_time(scene, elapsed_time)
        elif elapsed_time > get_scene_export_process_slower_time(scene):
            set_scene_export_process_slower_time(scene, elapsed_time)

        return elapsed_time


    def get_process_detail(self):
        if self.finished_success:
            result = "Success"
        else:
            result = bpl.color_set.red("Never finished")

        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")
        elapsed = self.end_time - self.start_time
        faster = get_scene_export_process_faster_time(scene)
        slower = get_scene_export_process_slower_time(scene)

        # Colorize 20% faster times in green, 20% slower in red and other in yellow
        faster_max: float = ((slower - faster) * 0.2) + faster # 20% faster
        slower_min: float = slower - ((slower - faster) * 0.2)  # 20% slower
        
        if elapsed <= faster_max:
            str_time = bpl.color_set.green(bpl.utils.get_formatted_time(elapsed))
        elif elapsed >= slower_min:
            str_time = bpl.color_set.red(bpl.utils.get_formatted_time(elapsed))
        else:
            str_time = bpl.color_set.yellow(bpl.utils.get_formatted_time(elapsed))

        str_sub_steps = self.sub_step * "   |"
        return f"{str_sub_steps}{self.process_info}, {str_time}, {result}"

class SafeTimeLogHandle():
    # I need to store a proxy class
    # because BFU_OT_ExportProcessTimeLog ref is lost
    # when scene update and this produce a crash.

    def __init__(self):
        self.process_id: str = self.get_process_time_unique_id()
        self.should_print_log: bool = False
        

    def start_timer(self, timer_name: str) -> float:
        if bpy.context is None:
            return 0.0
        self.print_log(self.get_process_info(), "Start!")
        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")
        process_task = add_scene_process_time_log(scene)
        return process_task.start_timer(self.process_id, timer_name)

    def get_process_time_unique_id(self) -> str:
        if bpy.context is None:
            return ""
        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")
        prefix = "pid_"
        index = str(len(get_scene_process_time_logs(scene)))
        return prefix + index

    def get_process_ref(self) -> Optional[BFU_OT_ExportProcessTimeLog]:
        if bpy.context is None:
            return None
        scene = bpy.context.scene
        if scene is None:
            raise RuntimeError("An active scene is required for export time logs")
        for process_task in get_scene_process_time_logs(scene):
            if process_task.process_id == self.process_id:
                return process_task
        return None
        
    def get_process_info(self) -> str:
        process_ref = self.get_process_ref()
        if process_ref:
            return process_ref.process_info
        return ""

    def end_time_log(self):
        process_ref = self.get_process_ref()
        if process_ref:
            self.print_log(process_ref.process_info, "End!")
            process_ref.finish_timer()

    def print_log(self, *args: str):
        if self.should_print_log:
            print(*args)


class SafeTimeGroup():
    def __init__(self) -> None:
        self.log_handles: List[SafeTimeLogHandle] = []

    def start_timer(self, timer_name: str) -> SafeTimeLogHandle:
        process_task_proxy = SafeTimeLogHandle()
        process_task_proxy.start_timer(timer_name)
        self.log_handles.append(process_task_proxy)
        return process_task_proxy

    def end_last_timer(self) -> None:
        if self.log_handles:
            self.log_handles[-1].end_time_log()

def get_scene_export_process_current_sub_step(scene: bpy.types.Scene) -> int:
    return scene.bfu_export_process_current_sub_step  # type: ignore[attr-defined]

def set_scene_export_process_current_sub_step(scene: bpy.types.Scene, value: int) -> None:
    scene.bfu_export_process_current_sub_step = value  # type: ignore[attr-defined]

def get_scene_export_process_faster_time(scene: bpy.types.Scene) -> float:
    return scene.bfu_export_process_faster_time  # type: ignore[attr-defined]

def set_scene_export_process_faster_time(scene: bpy.types.Scene, value: float) -> None:
    scene.bfu_export_process_faster_time = value  # type: ignore[attr-defined]

def get_scene_export_process_slower_time(scene: bpy.types.Scene) -> float:
    return scene.bfu_export_process_slower_time  # type: ignore[attr-defined]

def set_scene_export_process_slower_time(scene: bpy.types.Scene, value: float) -> None:
    scene.bfu_export_process_slower_time = value  # type: ignore[attr-defined]

def get_scene_process_time_logs(scene: bpy.types.Scene) -> "bpy.types.bpy_prop_collection[BFU_OT_ExportProcessTimeLog]":
    return scene.bfu_export_process_time_logs  # type: ignore[attr-defined]

def add_scene_process_time_log(scene: bpy.types.Scene) -> BFU_OT_ExportProcessTimeLog:
    return scene.bfu_export_process_time_logs.add()  # type: ignore[attr-defined]

def clear_scene_process_time_logs(scene: bpy.types.Scene) -> None:
    scene.bfu_export_process_time_logs.clear()  # type: ignore[attr-defined]

classes = (
    BFU_OT_ExportProcessTimeLog,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)  # type: ignore

    bpy.types.Scene.bfu_export_process_current_sub_step = bpy.props.IntProperty(  # type: ignore
        name="Current Sub Step",
        default=0,
    )
    bpy.types.Scene.bfu_export_process_faster_time = bpy.props.FloatProperty(  # type: ignore
        name="Faster Time",
        default=0.0,
        description="Faster time.",
    )
    bpy.types.Scene.bfu_export_process_slower_time = bpy.props.FloatProperty(  # type: ignore
        name="Slower Time",
        default=0.0,
        description="Slower time.",
    )
    bpy.types.Scene.bfu_export_process_time_logs = bpy.props.CollectionProperty(    # type: ignore
        type=BFU_OT_ExportProcessTimeLog)


def unregister():
    del bpy.types.Scene.bfu_export_process_time_logs  # type: ignore
    del bpy.types.Scene.bfu_export_process_slower_time  # type: ignore
    del bpy.types.Scene.bfu_export_process_faster_time  # type: ignore
    del bpy.types.Scene.bfu_export_process_current_sub_step  # type: ignore


    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)  # type: ignore
