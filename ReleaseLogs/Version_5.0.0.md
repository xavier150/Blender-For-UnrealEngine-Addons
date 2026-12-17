# Unreal Engine Assets Exporter - Release Log
Release Logs: https://github.com/xavier150/Blender-For-UnrealEngine-Addons/wiki/Release-Logs

### Update Notes
This version supports Unreal Engine 5.0 through 5.9 and no longer supports Unreal Engine 4.
The standard FBX and glTF formats replace the custom FBX format. Export procedures now default to Auto, which follows the preferred procedure for each asset type in the add-on preferences. glTF is the default preference for static and skeletal meshes; cameras and splines still default to additional data only, and Alembic workflows still default to Alembic.

### Version 5.0.0
- New: Added preferred export procedures in the add-on preferences and an Auto option for each asset type.
- New: Added read-only API properties to get the resolved export procedure.
- Changed: Export procedures now use in priority glTF than FBX.
- Removed: Custom FBX format
    (Now replaced by Blender's standard FBX exporter)