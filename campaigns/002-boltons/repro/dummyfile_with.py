"""boltons (commit d31d821): `with DummyFile(path) as f` gives None in place of the file.
Known to boltons: the pull request 635 repairs it.

    python dummyfile_with.py
"""
from boltons.fileutils import DummyFile

with DummyFile("anything", "w") as f:
    print("inside the block, f is:", f)
