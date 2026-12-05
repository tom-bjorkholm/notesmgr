#! /usr/local/bin/python3
"""Tests for finding the folder of a project that the command line names."""

# Copyright (c) 2026 Tom Björkholm
# MIT License

import os
from pathlib import Path
import pytest
from notesmgr.errors import NotesmgrError
from notesmgr.folder_lookup import find_folder
from notesmgr.project import Folder

ROOT = Path('/projects/notes').absolute()
"""The root folder of the project in these tests, named notes."""

NFD_CAFE = 'Cafe\u0301'
"""A folder name as the file system may give it, decomposed (NFD)."""

NFC_CAFE = 'Caf\u00e9'
"""The same folder name as it is usually typed, composed (NFC)."""

FOLDERS = ['plans', 'Work', 'Work/plans', 'Work/archive', 'Work/drafts',
           'home', 'home/drafts', 'Archive', NFD_CAFE]
"""The folders below the root of the project, written with slashes."""


def build_tree(path: Path, below: list[str]) -> Folder:
    """Return a folder holding the folders at the given paths below it.

    Args:
        path: Where the folder is.
        below: The folders below it, relative to it and written with
            slashes, each one after the folder that holds it.

    Returns:
        The folder, holding no template and no notes.
    """
    tops = [name for name in below if '/' not in name]
    return Folder(path, [build_tree(path / top, inner_paths(below, top))
                         for top in tops], None, [])


def inner_paths(below: list[str], top: str) -> list[str]:
    """Return the paths below one folder, made relative to that folder."""
    return [name.removeprefix(top + '/') for name in below
            if name.startswith(top + '/')]


def found(wanted: str, folders: list[str]) -> str:
    """Return the folder found, relative to the root, with slashes."""
    folder = find_folder(build_tree(ROOT, folders), wanted)
    return folder.relative_to(ROOT).as_posix()


@pytest.mark.parametrize('wanted,expected', [
    ('.', '.'), ('', '.'), ('Work/plans', 'Work/plans'),
    ('plans', 'plans'), ('./Work', 'Work'), ('Work/', 'Work'),
    ('Work//plans', 'Work/plans')])
def test_full_path(wanted: str, expected: str) -> None:
    """A path from the root wins, even where others end the same way."""
    assert found(wanted, FOLDERS) == expected


@pytest.mark.parametrize('wanted,expected', [
    ('notes', '.'), ('notes/Work', 'Work'), ('notes/plans', 'plans'),
    ('archive', 'Work/archive'), ('notes/Work/plans', 'Work/plans')])
def test_path_from_anywhere(wanted: str, expected: str) -> None:
    """A path that ends a folder path finds it, the root name included.

    A case sensitive match anywhere wins over a case insensitive match
    of the full path, so archive is not taken for Archive.
    """
    assert found(wanted, FOLDERS) == expected


@pytest.mark.parametrize('wanted,expected', [
    ('work/PLANS', 'Work/plans'), ('ARCHIVE', 'Archive'),
    ('NOTES', '.'), ('NOTES/WORK', 'Work'), ('HOME/Drafts', 'home/drafts')])
def test_case_insensitive(wanted: str, expected: str) -> None:
    """A path differing only in case is found when nothing else is.

    The full path wins here too, so ARCHIVE is Archive, not
    Work/archive.
    """
    assert found(wanted, FOLDERS) == expected


@pytest.mark.parametrize('wanted,expected', [
    ('ork/pla', 'Work/plans'), ('ome', 'home'), ('otes', '.'),
    ('ORK/PLA', 'Work/plans'), ('HOM', 'home'), ('Caf', NFD_CAFE),
    ('CAF', NFD_CAFE), ('es/Wo', 'Work')])
def test_substring(wanted: str, expected: str) -> None:
    """A part of a folder path is enough when it fits only one folder.

    The part has to end in the name of the folder itself, so that ome
    finds home and not home/drafts.
    """
    assert found(wanted, FOLDERS) == expected


@pytest.mark.parametrize('wanted', [NFC_CAFE, NFD_CAFE, NFD_CAFE.upper(),
                                    f'notes/{NFC_CAFE}'])
def test_unicode_normalized(wanted: str) -> None:
    """A name is found whether it is typed composed or decomposed."""
    assert found(wanted, FOLDERS) == NFD_CAFE


def test_typed_as_stored() -> None:
    """A composed folder name is found by a decomposed one too."""
    assert found(NFD_CAFE, [NFC_CAFE]) == NFC_CAFE


def test_root_name_as_folder() -> None:
    """A folder named as the root is found by its path from the root."""
    assert found('notes', ['notes']) == 'notes'
    assert found('.', ['notes']) == '.'


@pytest.mark.parametrize('wanted,listed', [
    ('drafts', ['Work/drafts', 'home/drafts']),
    ('raft', ['Work/drafts', 'home/drafts']),
    ('DRAFTS', ['Work/drafts', 'home/drafts']),
    ('rchive', ['Work/archive', 'Archive']),
    ('lan', ['plans', 'Work/plans'])])
def test_ambiguous(wanted: str, listed: list[str]) -> None:
    """More than one folder found by the deciding way is refused.

    The folders found are listed, so that the user can tell them apart.
    """
    with pytest.raises(NotesmgrError) as refusal:
        found(wanted, FOLDERS)
    assert all(f'\n{name}' in str(refusal.value) for name in listed)


@pytest.mark.parametrize('wanted', [
    'nothing', 'Work/nothing', 'drafts/Work', '/projects/notes/Work',
    '../notes', 'notes/notes'])
def test_no_match(wanted: str) -> None:
    """A name that fits no folder is refused, saying what was wanted."""
    with pytest.raises(NotesmgrError) as refusal:
        found(wanted, FOLDERS)
    assert wanted in str(refusal.value)


@pytest.mark.skipif(os.name != 'nt', reason='backslash separates on Windows')
def test_backslash_on_windows() -> None:
    """On Microsoft Windows a backslash separates folders too."""
    assert found('Work\\plans', FOLDERS) == 'Work/plans'


@pytest.mark.skipif(os.name == 'nt', reason='backslash separates on Windows')
def test_backslash_elsewhere() -> None:
    """Elsewhere a backslash is a part of a name, as in a file name."""
    assert found('Work\\plans', ['Work', 'Work\\plans']) == 'Work\\plans'


def test_root_given_as_dot(tmp_path: Path,
                           monkeypatch: pytest.MonkeyPatch) -> None:
    """A root given as '.' is found by the name of the folder it is."""
    (tmp_path / 'notes').mkdir()
    monkeypatch.chdir(tmp_path / 'notes')
    assert find_folder(build_tree(Path('.'), ['Work']), 'notes') == Path('.')
