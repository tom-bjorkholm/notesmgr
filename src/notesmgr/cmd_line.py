#! /usr/local/bin/python3
"""The command line of the notesmgr application."""

# Copyright (c) 2026 Tom Björkholm
# MIT License

import argparse
from pathlib import Path
from typing import NamedTuple, Optional
import argcomplete

PROGRAM_NAME = 'notesmgr'
"""Name that the command line help calls this program."""

DESCRIPTION = 'Manage small notes and AI prompts.'
"""What the command line help says this program is for."""

FOLDER_HELP = 'Project folder to open at start up.'
"""What the command line help says about the project folder."""

FOCUS_HELP = ('Folder of the project to focus on at start up: its name, its '
              'path, or a part of either.')
"""What the command line help says about the folder to focus on."""

NO_PROJECT_TO_FOCUS = 'a folder to focus on needs a PROJECT_FOLDER'
"""What is said when a folder to focus on is named without a project."""

VERSION_HELP = 'Report the versions of notesmgr and of what it uses.'
"""What the command line help says about the version flag."""


class CommandLine(NamedTuple):
    """What the command line asked notesmgr to do."""

    project: Optional[Path]
    focus: Optional[str]
    show_version: bool


def argument_parser() -> argparse.ArgumentParser:
    """Return the parser that reads the notesmgr command line."""
    parser = argparse.ArgumentParser(prog=PROGRAM_NAME,
                                     description=DESCRIPTION)
    parser.add_argument('project', nargs='?', default=None, type=Path,
                        metavar='PROJECT_FOLDER', help=FOLDER_HELP)
    parser.add_argument('-F', '--focus', default=None, metavar='FOLDER',
                        help=FOCUS_HELP)
    parser.add_argument('--version', dest='show_version', default=False,
                        action='store_true', help=VERSION_HELP)
    return parser


def parse_command_line(argv: Optional[list[str]] = None) -> CommandLine:
    """Return what the given command line, or sys.argv, asked for.

    Whether the named folder holds a project, and whether the project
    holds the folder to focus on, is not decided here. A graphical
    application says that in a window of its own, and not on an error
    stream that a program started from a desktop has not got. A folder
    to focus on with no project to look for it in is refused, as
    notesmgr remembers no project from one run to the next.

    Args:
        argv: Command line arguments, or None for the ones this
            program was started with.

    Returns:
        What was asked for.
    """
    parser = argument_parser()
    argcomplete.autocomplete(parser)
    parsed = parser.parse_args(argv)
    assert isinstance(parsed.project, (Path, type(None)))
    assert isinstance(parsed.focus, (str, type(None)))
    assert isinstance(parsed.show_version, bool)
    if parsed.focus is not None and parsed.project is None:
        parser.error(NO_PROJECT_TO_FOCUS)
    return CommandLine(project=parsed.project, focus=parsed.focus,
                       show_version=parsed.show_version)
