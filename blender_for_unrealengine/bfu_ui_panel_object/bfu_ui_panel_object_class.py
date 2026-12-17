# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

import bpy

from .. import addon_cached_propertys
from .. import bbpl
from .. import bfu_adv_object
from .. import bfu_alembic_animation
from .. import bfu_anim_action
from .. import bfu_anim_action_adv
from .. import bfu_anim_base
from .. import bfu_anim_nla
from .. import bfu_anim_nla_adv
from .. import bfu_assets_references
from .. import bfu_base_collection
from .. import bfu_base_object
from .. import bfu_camera
from .. import bfu_collection_as_staticmesh
from .. import bfu_collision
from .. import bfu_debug_settings
from .. import bfu_export_control
from .. import bfu_groom
from .. import bfu_light_map
from .. import bfu_lod
from .. import bfu_material
from .. import bfu_modular_skeletal_mesh
from .. import bfu_nanite
from .. import bfu_skeletal_mesh
from .. import bfu_spline
from .. import bfu_static_mesh
from .. import bfu_ui
from .. import bfu_uv_map
from .. import bfu_vertex_color
from ..bfu_presets import bfu_object_presets
from ..bfu_propertys import bfu_scene_propertys



class BFU_PT_BlenderForUnrealObject(bpy.types.Panel):
    # Unreal engine export panel

    bl_idname = "BFU_PT_BlenderForUnrealObject"
    bl_label = "Unreal Engine Assets Exporter"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Unreal Engine"

    def draw(self, context: bpy.types.Context):
        import datetime
        
        layout = self.layout
        if layout is None:
            return
        
        bfu_debug_settings.start_draw_record()
        events = bfu_debug_settings.root_events
        events.new_event("Draw Object Properties")

        # Extension details
        events.add_sub_event("Draw Extension Details")
        events.add_sub_event("S1")
        credit_box = layout.box()
        credit_box.label(text=bpy.app.translations.pgettext("Unreal Engine Assets Exporter by Xavier Loux. (BleuRaven)", "interface.intro"))
        credit_box.label(text='Version '+ addon_cached_propertys.ADDON_VERSION_STR)

        events.stop_last_and_start_new_event("S2")
        bbpl.blender_layout.layout_doc_button.functions.add_doc_page_operator(
            layout = layout,
            url = "https://github.com/xavier150/Blender-For-UnrealEngine-Addons",
            text = "Open Github page",
            icon="HELP"
            )
        events.stop_last_event()
        
        # Presets
        events.stop_last_and_start_new_event("Draw Presets")
        bfu_object_presets.bfu_object_presets_ui.draw_object_presets_object_ui(layout, context)

        # Tab Buttons
        events.stop_last_and_start_new_event("Draw Tab Buttons")
        scene = context.scene
        layout.row().prop(scene, "bfu_active_tab", expand=True)
        if scene is not None and bfu_scene_propertys.get_scene_active_tab(scene) == "OBJECT":
            layout.row().prop(scene, "bfu_active_object_tab", expand=True)
        events.stop_last_event()

        # Modules UI
        if context.object is None:
            layout.row().label(text='No active object.')

        else:
            obj: bpy.types.Object = context.object
        
            # Object
            events.add_sub_event("Draw Object UI")
            # Global properties
            bfu_base_object.bfu_base_obj_ui.draw_general_ui_object(layout, context, obj)
            
            bfu_alembic_animation.bfu_alembic_animation_ui.draw_general_ui_object(layout, obj)
            bfu_groom.bfu_groom_ui.draw_general_ui_object(layout, obj)
            bfu_skeletal_mesh.bfu_skeletal_mesh_ui.draw_general_ui_object(layout, obj)
            bfu_spline.bfu_spline_ui.draw_general_ui_object(layout, obj)

            # Specific properties
            bfu_adv_object.bfu_adv_obj_ui.draw_ui_object(layout, context, obj)
            bfu_static_mesh.bfu_static_mesh_ui.draw_ui_object(layout, context, obj)
            bfu_skeletal_mesh.bfu_skeletal_mesh_ui.draw_ui_object(layout, context, obj)
            bfu_modular_skeletal_mesh.bfu_modular_skeletal_mesh_ui.draw_ui_object(layout, context, obj)
            bfu_alembic_animation.bfu_alembic_animation_ui.draw_ui_object(layout, context, obj)
            bfu_groom.bfu_groom_ui.draw_ui_object(layout, context, obj)
            bfu_camera.bfu_camera_ui.draw_ui_object_camera(layout, context, obj)
            bfu_spline.bfu_spline_ui.draw_ui_object_spline(layout, context, obj)
            bfu_lod.bfu_lod_ui.draw_ui_object(layout, context, obj)
            bfu_collision.bfu_collision_ui.draw_ui_object(layout, context, obj)
            bfu_uv_map.bfu_uv_map_ui.draw_obj_ui(layout, context, obj)
            bfu_light_map.bfu_light_map_ui.draw_obj_ui(layout, context, obj)
            bfu_nanite.bfu_nanite_ui.draw_obj_ui(layout, context, obj)
            bfu_material.bfu_material_ui.draw_ui_object(layout, context, obj)
            bfu_vertex_color.bfu_vertex_color_ui.draw_ui_object(layout, context, obj)
            bfu_assets_references.bfu_asset_ref_ui.draw_ui_object(layout, context, obj)

            # Animations
            events.stop_last_and_start_new_event("Draw Animations UI")
            bfu_anim_action.bfu_anim_action_ui.draw_ui_object(layout, context, obj)
            bfu_anim_action_adv.bfu_anim_action_adv_ui.draw_ui_object(layout, context, obj)
            bfu_anim_nla.bfu_anim_nla_ui.draw_ui_object(layout, context, obj)
            bfu_anim_nla_adv.bfu_anim_nla_adv_ui.draw_ui_object(layout, context, obj)
            bfu_anim_base.bfu_anim_base_ui.draw_ui_object(layout, context, obj)
            events.stop_last_event()

            if bfu_export_control.bfu_export_control_utils.is_not_export_self(obj):
                if bfu_ui.bfu_ui_utils.DisplayPropertyFilterList("OBJECT", ["ANIM", "MISC"], include_all=False):
                    layout.label(text="The object is not set as exportable. no properties to show.")

        # Scene
        events.add_sub_event("Draw Scene UI")
        bfu_base_collection.bfu_base_col_ui.draw_ui_scene(layout, context)
        bfu_collection_as_staticmesh.bfu_static_col_ui.draw_ui_scene(layout, context)
        events.stop_last_event()

        events.stop_last_event()
        bfu_debug_settings.stop_draw_record_and_print()

# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
    BFU_PT_BlenderForUnrealObject,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
