
import bpy
from idprop.types import IDPropertyGroup
from typing import List, Callable, Mapping, Optional, Any, Tuple, Union, cast

EnumValue = Union[int, str]
EnumValueMapping = Mapping[EnumValue, str]

def property_sources(data: Any) -> Tuple[Any, ...]:
    """Return stored property containers, preferring Blender 5+ system properties."""
    # Blender 5.0+ can store registered RNA values separately from custom ID properties.
    if bpy.app.version >= (5, 0, 0):
        get_system_properties = getattr(data, "bl_system_properties_get", None)
        if get_system_properties is not None:
            system_properties = get_system_properties()
            if system_properties is not None:
                return (system_properties, data)
    return (data,)

def legacy_value(data: Any, name: str) -> Any:
    """Read the first stored value for name, or raise KeyError when unset."""
    for source in property_sources(data):
        if name in source:
            return source[name]
    raise KeyError(name)

def _enum_identifier(data: Any, name: str, value: EnumValue) -> str:
    prop = data.bl_rna.properties.get(name)
    if prop is None or prop.type != "ENUM" or prop.is_enum_flag:
        raise ValueError(f'"{name}" is not a single-value enum property')
    for item in prop.enum_items:
        if value == item.value or value == item.identifier:
            return item.identifier
    # Dynamic enum items are unavailable through RNA; Blender validates on assignment.
    if not prop.enum_items and isinstance(value, str):
        return value
    raise ValueError(f'Unknown enum value {value!r} for "{name}"')

def enum_callback(
    data: Any,
    old_var_name: str,
    new_var_name: str,
    value_mapping: Optional[EnumValueMapping] = None,
) -> str:
    """Resolve a renamed enum; use functools.partial to supply value_mapping.

    Keys are stored integers or identifiers; values are destination identifiers.
    Unknown values raise ValueError so the updater retains the original property.
    Dynamic enums require identifiers and are validated by Blender on assignment.
    """
    value = legacy_value(data, old_var_name)
    if not isinstance(value, (int, str)):
        raise TypeError(f'Invalid enum value {value!r} for "{old_var_name}"')
    if value_mapping is not None:
        value = value_mapping.get(value, value)
    return _enum_identifier(data, new_var_name, value)

def object_pointer_callback(data: Any, old_var_name: str, new_var_name: str) -> Optional[bpy.types.Object]:
    del new_var_name  # Keep the migration callback signature.
    value = legacy_value(data, old_var_name)
    if isinstance(value, bpy.types.Object):
        return value
    return None

def _copy_collection(data: Any, name: str, value: object) -> None:
    if not isinstance(value, list):
        raise TypeError("expected a stored collection of property groups")

    old_items = cast(List[object], value)
    collection = getattr(data, name)
    try:
        for old_item in old_items:
            if not isinstance(old_item, IDPropertyGroup):
                raise TypeError("expected a stored collection of property groups")
            item = collection.add()
            for field, field_value in old_item.items():
                setattr(item, field, field_value)
        if not old_items:
            # Clearing an untouched collection doesn't mark it as set.
            collection.add()
            collection.remove(0)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        data.property_unset(name)
        raise

class DataVariableUpdater:
    """
    A class to update data variables in Blender by renaming them.
    """
    def __init__(self) -> None:
        self.update_variable: int = 0
        self.remove_variable: int = 0
        self.print_log: bool = False

    def update_data_variable(self, data: Any, old_var_names: List[str], new_var_name: str, callback: Optional[Callable[[Any, str, str], Any]] = None) -> None:
        """Rename stored properties, preserving an already-set destination."""
        if new_var_name in old_var_names:
            raise ValueError("Old and new property names must differ; use update_enum_value for enum values")
        sources_to_check = property_sources(data)
        data_name = getattr(data, "name", type(data).__name__)
        for old_var_name in old_var_names:
            sources = [source for source in sources_to_check if old_var_name in source]
            if sources:
                try:
                    if data.is_property_set(new_var_name) or new_var_name in data:
                        for source in sources:
                            del source[old_var_name]
                        self.remove_variable += 1
                        print(f'"{old_var_name}" removed from {data_name}; keeping "{new_var_name}"')
                    else:
                        value = callback(data, old_var_name, new_var_name) if callback else sources[0][old_var_name]
                        prop = data.bl_rna.properties[new_var_name]
                        if prop.type == "COLLECTION":
                            _copy_collection(data, new_var_name, value)
                        else:
                            setattr(data, new_var_name, value)

                        for source in sources:
                            del source[old_var_name]
                        self.update_variable += 1
                        print(f'"{old_var_name}" updated to "{new_var_name}" in {data_name}')
                except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
                    print(f'Error updating "{old_var_name}" to "{new_var_name}" in {data_name}: {str(e)}')

    def update_enum_value(self, data: Any, name: str, value_mapping: EnumValueMapping) -> None:
        """Replace mapped stored values in an existing single-value enum property.

        Unset and unmapped values are left unchanged. Keys are stored integers or
        identifiers, and values are destination identifiers. For idempotence,
        destination identifiers and their stored integers must not map elsewhere.
        Dynamic enums require identifiers and are validated by Blender on assignment.
        """
        try:
            for source in property_sources(data):
                if name not in source:
                    continue
                value = source[name]
                if not isinstance(value, (int, str)):
                    raise TypeError(f"Invalid enum value {value!r}")
                if value not in value_mapping:
                    return
                identifier = _enum_identifier(data, name, value_mapping[value])
                prop = data.bl_rna.properties[name]
                if isinstance(value, int) and any(
                    item.identifier == identifier and item.value == value
                    for item in prop.enum_items
                ):
                    return
                setattr(data, name, identifier)
                sources = property_sources(data)
                # Blender 5+ may retain the old custom property after writing RNA.
                if len(sources) > 1 and source == data and name in sources[0] and name in data and data[name] == value:
                    del data[name]
                self.update_variable += 1
                print(f'Enum value "{name}" updated in {getattr(data, "name", type(data).__name__)}')
                return
        except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as e:
            print(f'Error updating enum value "{name}" in {getattr(data, "name", type(data).__name__)}: {e}')

    def remove_data_variable(self, data: Any, old_var_names: List[str]) -> None:
        data_name = getattr(data, "name", type(data).__name__)
        for old_var_name in old_var_names:
            for source in property_sources(data):
                if old_var_name in source:
                    try:
                        del source[old_var_name]
                        self.remove_variable += 1
                        print(f'"{old_var_name}" removed from {data_name}')
                    except (KeyError, RuntimeError, TypeError) as e:
                        print(f'Error removing "{old_var_name}" from {data_name}: {str(e)}')

    def print_update_log(self) -> None:
        """
        Print a log of the number of data variables updated and removed.

        Args:
            None

        Returns:
            None
        """
        print(f'{self.update_variable} data variables have been updated.')
        print(f'{self.remove_variable} data variables have been removed.')