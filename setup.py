#! /usr/local/bin/python3
"""Setup file specifying build of .whl."""

from setuptools import setup

setup(
  name='notesmgr',
  version='0.4.0',
  description='Manager for small notes and AI prompts.',
  author='Tom Björkholm',
  author_email='klausuler_linnet0q@icloud.com',
  python_requires='>=3.12',
  packages=['notesmgr'],
  package_dir={'notesmgr': 'src/notesmgr'},
  package_data={'notesmgr': ['py.typed']},
  entry_points={
    'gui_scripts': [
      'notesmgr=notesmgr.application:main'
    ]
  },
  install_requires=[
    'argcomplete >= 3.8.0',
    'edit-cfg-json-tk >= 1.2.0',
    'edit-cfg-json >= 1.2.0',
    'config-as-json >= 1.9',
    'markdown >= 3.11.4',
    'types-Markdown >= 3.11.4.20261128',
    'packaging >= 26.4',
    'send2trash >= 2.2.0',
    'types-Send2Trash >= 2.2.0.20261114',
    'versionreporter >= 0.5'
  ]
)
