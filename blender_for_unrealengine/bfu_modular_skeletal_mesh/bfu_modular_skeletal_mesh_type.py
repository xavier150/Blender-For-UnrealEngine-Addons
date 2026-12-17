# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from enum import Enum
from typing import TYPE_CHECKING, List, Tuple

import bpy

from .. import bbpl
from .. import bfu_debug_settings


class BFU_ModularSkeletalPartsTargetTypeEnum(str, Enum):
    OBJECT = "OBJECT"
    COLLECTION = "COLLECTION"

    @staticmethod
    def default() -> "BFU_ModularSkeletalPartsTargetTypeEnum":
        return BFU_ModularSkeletalPartsTargetTypeEnum.OBJECT


def get_target_type_enum_property_list() -> List[Tuple[str, str, str, int]]:
    return [
        (BFU_ModularSkeletalPartsTargetTypeEnum.OBJECT.value, "Object", "Use an Object as the target", 0),
        (BFU_ModularSkeletalPartsTargetTypeEnum.COLLECTION.value, "Collection", "Use a Collection as the target", 1),
    ]


def get_target_type_enum_property_default() -> str:
    return BFU_ModularSkeletalPartsTargetTypeEnum.default().value


BBPL_UI_TemplateItem = bbpl.blender_layout.layout_template_list.types.create_template_item_class()
BBPL_UL_TemplateItemDraw = bbpl.blender_layout.layout_template_list.types.create_template_item_draw_class()
BBPL_UI_TemplateList = bbpl.blender_layout.layout_template_list.types.create_template_list_class(BBPL_UI_TemplateItem, BBPL_UL_TemplateItemDraw)

# Export switches must not trigger animation-state RNA path searches during UI redraw.
class BFU_UI_ModularSkeletalSpecifiedPartsTargetItem(BBPL_UI_TemplateItem): # Item class (bpy.types.PropertyGroup)


    if TYPE_CHECKING:
        enabled: bool
        target_type: str
        obj: bpy.types.Object
        collection: bpy.types.Collection
    else:
        enabled: bpy.props.BoolProperty(
            name="Use",
            default=True,
            options=set(),
            )

        target_type: bpy.props.EnumProperty(  # type: ignore
            name="Target Type",
            description="Choose the type of target (Object or Collection)",
            items=get_target_type_enum_property_list(),
            default=get_target_type_enum_property_default(),
            options=set(),
        )

        obj: bpy.props.PointerProperty(
            name="Obj target",
            description="Target object for modular skeletal mesh.",
            type=bpy.types.Object,
        )

        collection: bpy.props.PointerProperty(
            name="Collection target",
            description="Target collection for modular skeletal mesh.",
            type=bpy.types.Collection,
        )

class BFU_UL_ModularSkeletalSpecifiedPartsTargetItemDraw(BBPL_UL_TemplateItemDraw): # Draw Item class (bpy.types.UIList)
    def draw_item_content(self, context, layout, data, item, icon, active_data, active_propname, index, flt_flag):

        prop_line = layout

        indexText = layout.row()
        indexText.alignment = 'LEFT'
        indexText.scale_x = 1
        indexText.label(text=str(index))

        prop_use = prop_line.row()
        prop_use.alignment = 'LEFT'
        prop_use.prop(item, "enabled", text="")

        #icon = bbpl.ui_utils.getIconByGroupTheme(item.theme)
        icon = "NONE"

        prop_data = prop_line.row()
        prop_data.alignment = 'EXPAND'
        prop_data.prop(item, "target_type", text="")
        if item.target_type == "OBJECT":
            prop_data.prop(item, "obj", text="")
        elif item.target_type == "COLLECTION":
            prop_data.prop(item, "collection", text="")
        prop_data.enabled = item.enabled
    
class BFU_UI_ModularSkeletalSpecifiedPartsTargetList(BBPL_UI_TemplateList): # Draw Item class (bpy.types.UIList)
    template_collection: bpy.props.CollectionProperty(type=BFU_UI_ModularSkeletalSpecifiedPartsTargetItem)
    template_collection_uilist_class_name = "BFU_UL_ModularSkeletalSpecifiedPartsTargetItemDraw"
    rows: bpy.props.IntProperty(default = 3)
    maxrows: bpy.props.IntProperty(default = 3)

    if TYPE_CHECKING:
        template_collection: List[BFU_UI_ModularSkeletalSpecifiedPartsTargetItem]
        def get_template_collection(self) -> List[BFU_UI_ModularSkeletalSpecifiedPartsTargetItem]:
            return self.template_collection

class BFU_UI_ModularSkeletalSpecifiedPartsMeshItem(BBPL_UI_TemplateItem): # Item class (bpy.types.PropertyGroup)

    
    if TYPE_CHECKING:
        enabled: bool
        name: str
        category: str
        sub_folder: str
        skeletal_parts: BFU_UI_ModularSkeletalSpecifiedPartsTargetList
    else:
        enabled: bpy.props.BoolProperty(
            name="Use",
            default=True,
            options=set(),
            )

        name: bpy.props.StringProperty(
            name="Name",
            description="Bone group name.",
            default="MyGroupName",
            )

        category: bpy.props.StringProperty(
            name="Category",
            description="Category used to group the items in the Blender UI. Leave empty for no category.",
            default="",
            )
        
        sub_folder: bpy.props.StringProperty(
            name="Sub Folder",
            description="Sub folder to export the mesh.",
            default="",
            )
        
        skeletal_parts: bpy.props.PointerProperty(
            type=BFU_UI_ModularSkeletalSpecifiedPartsTargetList
        )

class BFU_UL_ModularSkeletalSpecifiedPartsMeshItemDraw(BBPL_UL_TemplateItemDraw): # Draw Item class (bpy.types.UIList)
    def draw_item_content(self, context, layout, data, item, icon, active_data, active_propname, index, flt_flag):

        prop_line = layout

        indexText = layout.row()
        indexText.alignment = 'LEFT'
        indexText.scale_x = 1
        indexText.label(text=str(index))

        prop_use = prop_line.row()
        prop_use.alignment = 'LEFT'
        prop_use.prop(item, "enabled", text="")

        prop_data = prop_line.row()
        prop_data.alignment = 'EXPAND'
        prop_data.enabled = item.enabled
        prop_data.prop(item, "name", text="")

        if item.enabled:
            obj_len = 0
            col_len = 0
            for part_item in item.skeletal_parts.get_template_collection():
                if part_item.target_type == "OBJECT":
                    obj_len += 1
                elif part_item.target_type == "COLLECTION":
                    col_len += 1
            preview_text = str(obj_len) + " obj(s) and " + str(col_len) + " collections(s)."
            prop_data.label(text=preview_text)

            if obj_len+col_len == 0:
                prop_data.label(text="", icon="ERROR")
 
class BFU_UI_ModularSkeletalSpecifiedPartsMeshs(BBPL_UI_TemplateList): # Draw Item class (bpy.types.UIList)
    template_collection: bpy.props.CollectionProperty(type=BFU_UI_ModularSkeletalSpecifiedPartsMeshItem)
    template_collection_uilist_class_name = "BFU_UL_ModularSkeletalSpecifiedPartsMeshItemDraw"
    use_categories = True
    
    if TYPE_CHECKING:
        template_collection: List[BFU_UI_ModularSkeletalSpecifiedPartsMeshItem]
        def get_template_collection(self) -> List[BFU_UI_ModularSkeletalSpecifiedPartsMeshItem]:
            return self.template_collection

    def get_item_category(self, item: BFU_UI_ModularSkeletalSpecifiedPartsMeshItem) -> str:
        return item.category

    def draw(self, layout: bpy.types.UILayout):
        with bfu_debug_settings.draw_event("Draw modular skeletal parts editor"):
            with bfu_debug_settings.draw_event("Main BBPL list"):
                super().draw(layout)

            box = layout.box()
            item = self.get_active_item()
            if item:
                with bfu_debug_settings.draw_event("Active part fields"):
                    prop_data = box.column()
                    prop_data.enabled = item.enabled
                    prop_data.prop(item, "name")
                    prop_data.prop(item, "category")
                    prop_data.prop(item, "sub_folder")

                with bfu_debug_settings.draw_event("Target BBPL list"):
                    item.skeletal_parts.draw(box).enabled = item.enabled


# -------------------------------------------------------------------
#   Register & Unregister
# -------------------------------------------------------------------

classes = (
    BFU_UI_ModularSkeletalSpecifiedPartsTargetItem,
    BFU_UL_ModularSkeletalSpecifiedPartsTargetItemDraw,
    BFU_UI_ModularSkeletalSpecifiedPartsTargetList,

    BFU_UI_ModularSkeletalSpecifiedPartsMeshItem,
    BFU_UL_ModularSkeletalSpecifiedPartsMeshItemDraw,
    BFU_UI_ModularSkeletalSpecifiedPartsMeshs,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Object.bfu_modular_skeletal_specified_parts_meshs_template = bpy.props.PointerProperty(type=BFU_UI_ModularSkeletalSpecifiedPartsMeshs)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Object.bfu_modular_skeletal_specified_parts_meshs_template