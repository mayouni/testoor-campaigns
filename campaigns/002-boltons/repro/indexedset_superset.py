"""boltons (commit d31d821): IndexedSet.issuperset() answers False when the other list repeats an item.
Known to boltons: the pull requests 615 and 699 repair it.

    python indexedset_superset.py
"""
from boltons.setutils import IndexedSet

other = [0, 6, 0, 3, 0]
print("set       :", {6, 0, 1, 3}.issuperset(other))
print("IndexedSet:", IndexedSet([6, 0, 1, 3]).issuperset(other))
