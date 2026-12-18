"""bc_paths.py - where the scripts in book_checks/code find their files. Paths only; no computation.

ROOT     the repository root, two folders above this file ('.' when a script is run from the root)
DATA     data/                  the downloads listed in book_checks/README.md
BC_DATA  book_checks/data/      the two derived records shipped with this folder
OUT      book_checks/outputs/   recorded outputs; the scores and results that later scripts read
WORK     book_checks/work/      made at run time (a copy of panels/panel2.csv with the real-time death columns)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    ROOT = os.path.relpath(os.path.join(HERE, '..', '..'))
except ValueError:                                   # no relative path exists (another drive)
    ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))


def _p(*parts):
    return os.path.normpath(os.path.join(ROOT, *parts))


DATA = _p('data')
BC_DATA = _p('book_checks', 'data')
OUT = _p('book_checks', 'outputs')
WORK = _p('book_checks', 'work')
RECORD = os.path.join(BC_DATA, 'realtime_record.npz')                 # written by build_realtime_record.py
RECORD2 = os.path.join(BC_DATA, 'realtime_record_second.npz')         # written by build_realtime_record_second.py
