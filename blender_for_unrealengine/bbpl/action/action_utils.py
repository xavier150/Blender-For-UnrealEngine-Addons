# SPDX-FileCopyrightText: Xavier Loux (BleuRaven)
#
# SPDX-License-Identifier: GPL-3.0-or-later

# ----------------------------------------------
#  BBPL -> BleuRaven Blender Python Library
#  https://github.com/xavier150/BBPL
# ----------------------------------------------

import re
from enum import Enum
from typing import Iterable, List, Set

import bpy

_BONE_PATH = re.compile(r'^pose\.bones\["((?:\\.|[^"\\])*)"\](?:\.|\[|$)')


class RelevantActionMatch(Enum):
    SLOT = "slot"
    FCURVE = "fcurve"
    SLOT_OR_FCURVE = "slot_or_fcurve"
    SLOT_AND_FCURVE = "slot_and_fcurve"


def get_used_actions(objs: List[bpy.types.Object]) -> List[bpy.types.Action]:
    """Return active and NLA actions referenced by any supplied object."""
    actions: List[bpy.types.Action] = []
    seen: Set[bpy.types.Action] = set()

    def add(action: bpy.types.Action) -> None:
        if action not in seen:
            seen.add(action)
            actions.append(action)

    def collect_strips(strips: Iterable[bpy.types.NlaStrip]) -> None:
        for strip in strips:
            if strip.action is not None:
                add(strip.action)
            if strip.type == 'META':
                collect_strips(strip.strips)

    for obj in objs:
        animation_data = obj.animation_data
        if animation_data is None:
            continue
        if animation_data.action is not None:
            add(animation_data.action)
        for track in animation_data.nla_tracks:
            collect_strips(track.strips)
    return actions


def _fcurves_match_armature(
    bone_names: Set[str],
    fcurves: Iterable[bpy.types.FCurve],
) -> bool:
    for fcurve in fcurves:
        match = _BONE_PATH.match(fcurve.data_path)
        if match is not None and match.group(1) in bone_names:
            return True

    return False


def get_relevant_actions(
    objs: List[bpy.types.Object], match: RelevantActionMatch,
) -> List[bpy.types.Action]:
    """Return local actions matching the chosen criteria for any supplied armature."""
    if match not in tuple(RelevantActionMatch):
        raise ValueError(f"Unknown relevant action match: {match!r}.")
    relevant_actions: List[bpy.types.Action] = []
    seen: Set[bpy.types.Action] = set()

    for obj in objs:
        if not isinstance(obj.data, bpy.types.Armature):
            continue

        bone_names: Set[str] = (
            {bpy.utils.escape_identifier(bone.name) for bone in obj.data.bones}
            if match != RelevantActionMatch.SLOT else set()
        )
        slot_identifier = (
            obj.animation_data.last_slot_identifier
            if bpy.app.version >= (4, 4, 0) and obj.animation_data is not None else ""
        )
        for action in bpy.data.actions:
            if action.library or action in seen:
                continue

            if bpy.app.version >= (4, 4, 0):
                slot = action.slots.get(slot_identifier) if slot_identifier else None
                if match in (RelevantActionMatch.SLOT, RelevantActionMatch.SLOT_OR_FCURVE) and slot is not None:
                    seen.add(action)
                    relevant_actions.append(action)
                    continue
                if match == RelevantActionMatch.SLOT or (
                    match == RelevantActionMatch.SLOT_AND_FCURVE and slot is None
                ):
                    continue

                # AND checks the matching slot; the other modes search every slot.
                slots = (
                    [slot] if match == RelevantActionMatch.SLOT_AND_FCURVE and slot is not None
                    else action.slots
                )
                matched = any(
                    channelbag is not None and _fcurves_match_armature(bone_names, channelbag.fcurves)
                    for layer in action.layers
                    for strip in layer.strips if strip.type == 'KEYFRAME'
                    for current_slot in slots
                    for channelbag in (strip.channelbag(current_slot),)
                )
            else:
                if match == RelevantActionMatch.SLOT:
                    continue
                # Legacy actions have no slots; the curve criterion remains available.
                matched = _fcurves_match_armature(bone_names, action.fcurves)

            if matched:
                seen.add(action)
                relevant_actions.append(action)

    return relevant_actions


def get_used_and_relevant_actions(
    objs: List[bpy.types.Object], match: RelevantActionMatch,
) -> List[bpy.types.Action]:
    """Return relevant and used actions without duplicates."""
    actions = get_relevant_actions(objs, match)
    seen = set(actions)
    for action in get_used_actions(objs):
        if action not in seen:
            seen.add(action)
            actions.append(action)
    return actions
