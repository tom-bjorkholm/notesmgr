#! /usr/local/bin/python3
"""Tests for focusing at start up on the folder the command line names."""

# Copyright (c) 2026 Tom Björkholm
# MIT License

from pathlib import Path
import pytest
from test_notesmgr.tree_folders import ALL_FOLDERS, build_nested, \
    open_folders
from notesmgr import application as application_module
from notesmgr import main_window as window_module
from notesmgr.application import focus_folder
from notesmgr.main_window import MainWindow


def refuse_telling(_parent: object, _title: str, message: str) -> None:
    """Stand in for a message box, failing the test that shows one."""
    raise AssertionError(message)


@pytest.fixture(name='nothing_told', autouse=True)
def fixture_nothing_told(monkeypatch: pytest.MonkeyPatch) -> None:
    """Show no message box, as opening and focusing have nothing to tell."""
    for name in ('show_info', 'show_error'):
        monkeypatch.setattr(window_module, name, refuse_telling)
    monkeypatch.setattr(application_module, 'show_error', refuse_telling)


@pytest.fixture(name='root')
def fixture_root(main_window: MainWindow, tmp_path: Path) -> Path:
    """Provide the nested project, open in the main window."""
    root = build_nested(tmp_path / 'notes')
    assert main_window.load_project(root)
    return root


@pytest.mark.parametrize('wanted,selected,opened', [
    ('deep', 'apple/deep', {'.', 'apple', 'apple/deep'}),
    ('apple', 'apple', {'.', 'apple'}), ('ZEBRA', 'zebra', {'.', 'zebra'}),
    ('notes', '.', {'.'}), ('.', '.', {'.'})])
def test_folder_focused(main_window: MainWindow, root: Path, wanted: str,
                        selected: str, opened: set[str]) -> None:
    """The folder found is selected, and focused on as by Cmd-L."""
    focus_folder(main_window, wanted)
    assert main_window.explorer.selected_path() == root / selected
    assert open_folders(main_window.explorer, root) == opened


def test_folder_not_found(main_window: MainWindow, root: Path,
                          monkeypatch: pytest.MonkeyPatch) -> None:
    """A folder not found is told of, and the project is left as it is."""
    told: list[str] = []

    def record(_parent: object, _title: str, message: str) -> None:
        """Stand in for telling the user something in a window."""
        told.append(message)
    monkeypatch.setattr(application_module, 'show_error', record)
    focus_folder(main_window, 'nothing')
    assert len(told) == 1
    assert open_folders(main_window.explorer, root) == ALL_FOLDERS
    assert main_window.explorer.selected_path() is None
