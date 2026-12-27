"""click 8.5.1: a write opened with atomic=True that fails half-way still replaces the file.
Known to click's maintainers (issue 3903), who keep the behaviour as it is.

    python atomic.py
"""
import os
import tempfile

import click

folder = tempfile.mkdtemp()
path = os.path.join(folder, "settings.txt")
with open(path, "w") as f:
    f.write("the complete old content\n")

try:
    with click.open_file(path, "w", atomic=True) as f:
        f.write("half of the new con")
        raise RuntimeError("the program fails before it has written everything")
except RuntimeError:
    pass

with open(path) as f:
    print("after the failed write, the file holds:", repr(f.read()))
