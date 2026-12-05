#! /usr/local/bin/python3
"""Start-up of the notesmgr application."""

# Copyright (c) 2026 Tom Björkholm
# MIT License

import sys
import tkinter
from contextlib import suppress
from functools import partial
from typing import Optional
from edit_cfg_json_tk import warn_if_bad_tk_version
from notesmgr.cmd_line import CommandLine, parse_command_line
from notesmgr.console import console_or_window
from notesmgr.dialogs import show_error
from notesmgr.errors import NotesmgrError
from notesmgr.failure_report import report_failures
from notesmgr.folder_lookup import find_folder
from notesmgr.main_window import MainWindow
from notesmgr.version_info import version_report

NO_WINDOW = 'notesmgr cannot open a window: {error}'
"""What is said when there is no display to show a window on."""

FOCUS_TITLE = 'Folder to focus on'
"""Title of the window saying that the folder to focus on was not found."""


def main(argv: Optional[list[str]] = None) -> None:
    """Run the notesmgr graphical user interface until the user quits.

    A command line asking for version information is answered on the
    standard output stream, and no window is opened for it. A command
    line naming a project folder opens that project, and says in a
    window of its own when the folder holds no project. A folder to
    focus on is then looked for in the project, and focused on as the
    user would by selecting it and asking to focus on it. What the
    command line has to say is shown in a window where there is no
    console to say it on.

    Args:
        argv: Command line arguments, or None for the ones this
            program was started with.
    """
    with console_or_window():
        command_line = parse_command_line(argv)
        if command_line.show_version:
            report_versions()
            return
    run_window(command_line)


def report_versions() -> None:
    """Write the version report on the standard output stream.

    Raises:
        SystemExit: The report cannot be made, which is said on the
            standard error stream in words rather than as a traceback,
            and is said before leaving, as a command line error is, so
            that a window can show it where there is no console.
    """
    try:
        version_report(sys.stdout)
    except NotesmgrError as error:
        print(error, file=sys.stderr)
        sys.exit(1)


def new_root() -> tkinter.Tk:
    """Return the root window, or leave saying why there can be none.

    Raises:
        SystemExit: There is no display, which a program started from
            a terminal with no display is told in one line.
    """
    try:
        return tkinter.Tk()
    except tkinter.TclError as error:
        sys.exit(NO_WINDOW.format(error=error))


def open_window(root: tkinter.Tk, command_line: CommandLine) -> None:
    """Fill the root window, and open the named project in it, if any.

    The folder to focus on is looked for only in a project that opened.
    """
    window = MainWindow(root)
    if command_line.project is None:
        return
    opened = window.load_project(command_line.project)
    if opened and command_line.focus is not None:
        focus_folder(window, command_line.focus)


def focus_folder(window: MainWindow, wanted: str) -> None:
    """Select a folder of the open project, and focus on it.

    That is what the user does by selecting the folder and asking to
    focus on it. A name that fits no folder, or more than one, is told
    about in a window, and the project is left shown as it is.

    Args:
        window: The main window, with a project open in it.
        wanted: The name or path of the folder, or a part of either,
            as find_folder looks for it.
    """
    project = window.session.project
    assert project is not None
    try:
        folder = find_folder(project.tree, wanted)
    except NotesmgrError as error:
        show_error(window.window, FOCUS_TITLE, str(error))
        return
    window.select(folder)
    window.explorer.focus_selected()


def run_window(command_line: CommandLine) -> None:
    """Show the main window until the user quits.

    A Tk too old for the operating system is warned about first, on
    the standard error stream and in a pop-up, as it may hang.

    Args:
        command_line: What the command line asked notesmgr to do.
    """
    root = new_root()
    warn_if_bad_tk_version(root)
    report_failures(root).run(partial(open_window, root, command_line))
    root.mainloop()
    # Quitting through the menu has already destroyed the root window.
    with suppress(tkinter.TclError):
        root.destroy()
