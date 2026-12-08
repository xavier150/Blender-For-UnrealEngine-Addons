# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------


# This handle all FBX Export version of Blender.
# Better to look about an class that amange all export type in future?

import traceback
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Dict, Any, Generator, List, Optional, Set, Tuple

import bpy
import mathutils

from .. import bpl


debug_show_arguments: bool = False

_nla_export_data: ContextVar[Optional[Tuple[bpy.types.Object, mathutils.Matrix, bool]]] = ContextVar(
    "bfu_nla_export_data", default=None
)


@contextmanager
def filter_nla_armature_object_animation(
    armature: bpy.types.Object,
    export_matrix: mathutils.Matrix,
    export_object_transforms: bool = False,
) -> Generator[None, None, None]:
    token = _nla_export_data.set((armature, export_matrix.copy(), export_object_transforms))
    try:
        yield
    finally:
        _nla_export_data.reset(token)


class GltfNlaExportExtension:
    is_critical = True

    def __init__(self) -> None:
        export_data = _nla_export_data.get()
        self.armature = export_data[0] if export_data is not None else None
        self.export_matrix = export_data[1] if export_data is not None else None
        self.export_object_transforms = export_data[2] if export_data is not None else False
        self.excluded_channels: Set[int] = set()

    def gather_node_hook(
        self,
        node: Any,
        blender_object: bpy.types.Object,
        export_settings: Dict[str, Any],
    ) -> None:
        if self.export_matrix is None or blender_object != self.armature:
            return

        # Keep BFU's prepared transform instead of the reevaluated world placement.
        matrix = self.export_matrix
        if export_settings['gltf_yup']:
            basis = mathutils.Matrix((
                (1, 0, 0, 0),
                (0, 0, 1, 0),
                (0, -1, 0, 0),
                (0, 0, 0, 1),
            ))
            matrix = basis @ matrix @ basis.transposed()
        translation, rotation, scale = matrix.decompose()
        rotation.normalize()
        node.matrix = None
        node.translation = [translation.x, translation.y, translation.z]
        node.rotation = [rotation.x, rotation.y, rotation.z, rotation.w]
        node.scale = [scale.x, scale.y, scale.z]

    def gather_animation_channel_hook(
        self,
        animation_channel: Any,
        channel: str,
        blender_object: bpy.types.Object,
        bone: Optional[str],
        *args: Any,
    ) -> None:
        if (
            self.armature is not None
            and not self.export_object_transforms
            and blender_object == self.armature
            and bone is None
            and animation_channel.target.path in {'translation', 'rotation', 'scale'}
        ):
            self.excluded_channels.add(id(animation_channel))

    def gather_gltf_hook(
        self,
        active_scene_idx: Optional[int],
        scenes: List[Any],
        animations: List[Any],
        export_settings: Dict[str, Any],
    ) -> None:
        if not self.excluded_channels:
            return
        for animation in animations:
            animation.channels[:] = [
                channel for channel in animation.channels
                if id(channel) not in self.excluded_channels
            ]
        animations[:] = [animation for animation in animations if animation.channels]


def export_scene_gltf(
        filepath: str = '', 
        check_existing: bool = True, 
        filter_glob: str = "*.glb",
        use_selection: bool = False, 
        use_visible: bool = False, 
        use_armature_deform_only: bool = False,
        use_active_collection: bool = False, 
        use_mesh_edges: bool = False, 
        bake_anim: bool = True,
    ):
    from . import bfu_export_utils

    saved_scene_name: bfu_export_utils.SaveSceneName = bfu_export_utils.SaveSceneName()

    # Base parameters for all versions
    params: Dict[str, Any] = {
        'filepath': filepath,
        'check_existing': check_existing,
        'filter_glob': filter_glob,
        'use_selection': use_selection,
        'use_active_scene': True,
        'use_visible': use_visible,
        'use_active_collection': use_active_collection,
        'use_mesh_edges': use_mesh_edges,
        'export_def_bones': use_armature_deform_only,
        'export_bake_animation': bake_anim,
    }

    export_result = None
    try:
        saved_scene_name.set_export_name()
        # Call the FBX export operator with the appropriate parameters
        if debug_show_arguments:
            print("(Blender) EXPORT PARMS:", params)
        export_result = bpy.ops.export_scene.gltf(**params)
    except Exception as e:  # type: ignore
        # Capture and print the detailed error information
        error_message = traceback.format_exc()
        print(bpl.color_set.red(error_message))

    saved_scene_name.reset_scene()
    return export_result
