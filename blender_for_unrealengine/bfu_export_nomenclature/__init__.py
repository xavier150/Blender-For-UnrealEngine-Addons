# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import importlib

import bpy

from . import bfu_export_nomenclature_props
from . import bfu_export_nomenclature_ui
from . import bfu_export_nomenclature_utils
from . import bfu_export_nomenclature_class

if "bfu_export_nomenclature_props" in locals():
    importlib.reload(bfu_export_nomenclature_props)
if "bfu_export_nomenclature_ui" in locals():
    importlib.reload(bfu_export_nomenclature_ui)
if "bfu_export_nomenclature_utils" in locals():
    importlib.reload(bfu_export_nomenclature_utils)
if "bfu_export_nomenclature_class" in locals():
    importlib.reload(bfu_export_nomenclature_class)

classes = (
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bfu_export_nomenclature_props.register()
    bfu_export_nomenclature_class.register()

def unregister():
    bfu_export_nomenclature_class.unregister()
    bfu_export_nomenclature_props.unregister()

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)