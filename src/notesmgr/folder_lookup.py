#! /usr/local/bin/python3
"""Finding the folder of a project that the command line names."""

# Copyright (c) 2026 Tom Björkholm
# MIT License

import os
import unicodedata
from pathlib import Path, PurePath
from typing import Callable, NamedTuple
from notesmgr.errors import NotesmgrError
from notesmgr.project import Folder, folder_paths

NO_MATCH = 'No folder of the project matches "{wanted}".'
"""What is said when no folder fits what the command line names."""

AMBIGUOUS = 'More than one folder of the project matches "{wanted}":\n{found}'
"""What is said when several folders fit what the command line names."""


class LookupStep(NamedTuple):
    """One way of comparing the names leading to a folder with a wanted one.

    Both the names leading to a folder, the name of the root folder
    first, and the names wanted are given through the key, before the
    test compares them.
    """

    key: Callable[[str], str]
    test: Callable[[tuple[str, ...], tuple[str, ...]], bool]


def exact(name: str) -> str:
    """Return a name as it is compared case sensitively.

    A name typed on the command line is usually composed (NFC), while
    the file system may give it decomposed (NFD), so both are composed.
    """
    return unicodedata.normalize('NFC', name)


def folded(name: str) -> str:
    """Return a name as it is compared case insensitively."""
    return exact(name).casefold()


def is_full_path(names: tuple[str, ...], wanted: tuple[str, ...]) -> bool:
    """Return whether the wanted path leads from the root to the folder.

    The root folder itself is wanted by an empty path, such as '.'.
    """
    return names[1:] == wanted


def ends_with(names: tuple[str, ...], wanted: tuple[str, ...]) -> bool:
    """Return whether the wanted path leads to the folder from anywhere.

    A wanted path of one name is the name of the folder, and the root
    folder is wanted by its own name.
    """
    return 0 < len(wanted) <= len(names) and names[-len(wanted):] == wanted


def ends_in_name(names: tuple[str, ...], wanted: tuple[str, ...]) -> bool:
    """Return whether the wanted path is a substring of the folder path.

    The substring has to end in the name of the folder itself, so that
    a folder is not found through a name of a folder above it.
    """
    path, part = '/'.join(names), '/'.join(wanted)
    start = path.rfind(part)
    return start >= 0 and '/' not in path[start + len(part):]


STEPS = (LookupStep(exact, is_full_path), LookupStep(exact, ends_with),
         LookupStep(folded, is_full_path), LookupStep(folded, ends_with),
         LookupStep(exact, ends_in_name), LookupStep(folded, ends_in_name))
"""The ways of finding a folder, tried in order until one finds any."""


def find_folder(tree: Folder, wanted: str) -> Path:
    """Return the folder of a project that the command line names.

    The ways in STEPS are tried in order, and the first one that finds
    any folder decides. Folders are separated by '/', and on Microsoft
    Windows also by a backslash. Hidden folders, and folders reached through
    a symbolic link, are no folders of the project and are never found.

    Args:
        tree: The folders of the project, the root folder at the top.
        wanted: The name or path of the folder, or a part of either.

    Returns:
        The folder that was found.

    Raises:
        NotesmgrError: No folder fits, or the first way that finds
            any finds more than one.
    """
    folders = folder_names(tree)
    parts = PurePath(wanted).parts
    for step in STEPS:
        found = [path for path, names in folders.items()
                 if step.test(keyed(step, names), keyed(step, parts))]
        if found:
            return only_one(found, tree.path, wanted)
    raise NotesmgrError(NO_MATCH.format(wanted=wanted))


def folder_names(tree: Folder) -> dict[Path, tuple[str, ...]]:
    """Return every folder of a tree, with the names leading to it.

    The names start with the name of the root folder, which is taken
    from its absolute path, as a root given as '.' has no name.
    """
    root_name = Path(os.path.abspath(tree.path)).name
    return {path: (root_name, *path.relative_to(tree.path).parts)
            for path in folder_paths(tree)}


def keyed(step: LookupStep, names: tuple[str, ...]) -> tuple[str, ...]:
    """Return names as one way of finding a folder compares them."""
    return tuple(step.key(name) for name in names)


def only_one(found: list[Path], root: Path, wanted: str) -> Path:
    """Return the one folder found, or say which ones were found.

    Raises:
        NotesmgrError: More than one folder was found.
    """
    if len(found) > 1:
        listed = '\n'.join(path.relative_to(root).as_posix()
                           for path in found)
        raise NotesmgrError(AMBIGUOUS.format(wanted=wanted, found=listed))
    return found[0]
