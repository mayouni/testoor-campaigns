"""boltons (commit d31d821): FastIterOrderedMultiDict gives the first value of a key where OrderedMultiDict gives the latest.
Known to boltons: the pull request 620 repairs it.

    python fastiter_omd.py
"""
from boltons.dictutils import FastIterOrderedMultiDict, OrderedMultiDict

for kind in (OrderedMultiDict, FastIterOrderedMultiDict):
    d = kind()
    d.add("a", 1)
    d.add("a", 3)
    print(f"{kind.__name__:26} items: {list(d.iteritems())}")
