"""Scientific output preflight. Explicit overwrite authorizes writes, never deletion.

Call before input processing or creating output folders. Multi-file guards check all
paths first. Use unique job folders: this is not a multi-process locking protocol.
"""
from pathlib import Path
import sys


def guard_outputs(paths, *, overwrite=False):
    paths = [Path(p) for p in paths]
    existing = [str(p) for p in paths if p.exists() or p.is_symlink()]
    if existing and not overwrite:
        raise FileExistsError('refusing to overwrite existing scientific output: ' + ', '.join(existing) +
                              '; choose a fresh destination or explicitly pass --overwrite')
    if overwrite:
        print('EXPLICIT --overwrite authorized for: ' + ', '.join(map(str, paths)), file=sys.stderr)
    return paths


def add_overwrite_argument(parser):
    parser.add_argument('--overwrite', action='store_true', help='explicitly allow replacing this job\'s outputs; never deletes a directory')


def consume_overwrite_flag():
    """For historical positional-argv CLIs only; remove the documented explicit flag."""
    enabled = '--overwrite' in sys.argv[1:]
    if enabled:
        sys.argv.remove('--overwrite')
    return enabled
