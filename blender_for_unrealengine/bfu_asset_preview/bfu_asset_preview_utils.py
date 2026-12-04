# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  Blender For UnrealEngine
#  https://github.com/xavier150/Blender-For-UnrealEngine-Addons
# ----------------------------------------------

from typing import Dict, List

from ..bfu_assets_manager.bfu_asset_manager_type import AssetToExport


def get_asset_paths(assets: List[AssetToExport]) -> Dict[str, List[str]]:
    export_paths: List[str] = []
    import_paths: List[str] = []

    for asset in assets:
        for package in asset.asset_packages:
            if package.file is not None:
                export_paths.append(str(package.file.get_full_path()))

        if asset.additional_data is not None and asset.additional_data.file is not None:
            export_paths.append(str(asset.additional_data.file.get_full_path()))

        if any(package.file is not None for package in asset.asset_packages):
            import_paths.append((asset.import_dirpath / asset.import_name).as_posix())

    return {"export_paths": export_paths, "import_paths": import_paths}
