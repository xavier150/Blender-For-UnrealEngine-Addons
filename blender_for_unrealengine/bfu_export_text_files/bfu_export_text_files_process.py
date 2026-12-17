# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from pathlib import Path
from shutil import copyfile
from typing import List

import bpy

from .. import bbpl
from .. import bfu_basics
from .. import bfu_export_logs
from .. import bfu_export_nomenclature
from . import bfu_export_text_files_asset_data
from . import bfu_export_text_files_sequencer_data
from . import bfu_export_text_files_utils


def write_all_data_files(exported_asset_log: List[bfu_export_logs.bfu_asset_export_logs_types.ExportedAssetLog]) -> None:
    from ..bfu_export_filter import bfu_export_filter_props

    time_log = bfu_export_logs.bfu_process_time_logs_utils.start_time_log("Write text files")
    scene = bpy.context.scene
    if scene is None:
        raise ValueError("No active scene found!")

    root_dirpath = bfu_export_nomenclature.bfu_export_nomenclature_utils.get_export_other_dirpath(scene)


    # Export log
    if bfu_export_filter_props.scene_use_text_export_log(scene):
        Text = bpy.app.translations.pgettext("This file was generated with the addons Blender for UnrealEngine : https://github.com/xavier150/Blender-For-UnrealEngine-Addons", "interface.write_text_additional_track_start") + "\n"
        Text += "" + "\n"
        Text += bfu_export_logs.bfu_asset_export_logs_utils.get_export_asset_logs_details(exported_asset_log)

        Filename = bfu_basics.valid_file_name(bfu_export_nomenclature.bfu_export_nomenclature_props.get_file_export_log_name(scene))
        log_fullpath = root_dirpath / Filename
        bfu_export_text_files_utils.export_single_text_file(Text, log_fullpath)


    # Import script
    if bpy.app.version >= (4, 2, 0):
        package_path = bbpl.blender_extension.extension_utils.get_package_path()
        if package_path:
            bfu_path = Path(package_path) / "bfu_import_module"
        else:
            bfu_path = Path("unknown")
    else:
        bfu_path = Path(bbpl.blender_addon.addon_utils.get_addon_path("Unreal Engine Assets Exporter")) / "bfu_import_module"

    # Asset data
    if bfu_export_filter_props.scene_use_text_import_asset_script(scene):
        json_data = bfu_export_text_files_asset_data.write_main_assets_data(exported_asset_log)
        asset_data_fullpath = bfu_export_nomenclature.bfu_export_nomenclature_utils.get_import_asset_data_path(scene)
        bfu_export_text_files_utils.export_single_json_file(json_data, asset_data_fullpath)

        source = bfu_path / "asset_import_script.py"
        destination = bfu_export_nomenclature.bfu_export_nomenclature_utils.get_import_asset_script_path(scene)
        if bfu_export_text_files_utils.is_read_only(destination):
            print(f"Cannot replace '{destination}': File is read-only.")
        else:
            copyfile(source, destination)

    # Sequencer data
    if bfu_export_filter_props.scene_use_text_import_sequence_script(scene):
        json_data = bfu_export_text_files_sequencer_data.write_sequencer_tracks_data(exported_asset_log)
        sequencer_data_fullpath = root_dirpath / "ImportSequencerData.json"
        bfu_export_text_files_utils.export_single_json_file(json_data, sequencer_data_fullpath)


        source = bfu_path / "sequencer_import_script.py"
        filename = bfu_basics.valid_file_name(bfu_export_nomenclature.bfu_export_nomenclature_props.get_file_import_sequencer_script_name(scene))
        destination = root_dirpath / filename
        if bfu_export_text_files_utils.is_read_only(destination):
            print(f"Cannot replace '{destination}': File is read-only.")
        else:
            copyfile(source, destination)
    time_log.end_time_log()

