"""boltons (commit d31d821): TracebackInfo.from_dict() "complements TracebackInfo.to_dict()", says its
documentation. The object it returns cannot be saved again, nor printed.

    python traceback_from_dict.py
"""
from boltons.tbutils import TracebackInfo

try:
    1 / 0
except ZeroDivisionError:
    info = TracebackInfo.from_traceback()

saved = info.to_dict()
print("the first object prints :", str(info).splitlines()[0])

again = TracebackInfo.from_dict(saved)
print("a frame of the first    :", type(info.frames[0]).__name__)
print("a frame of the second   :", type(again.frames[0]).__name__)
for name, call in (("to_dict()", again.to_dict), ("str()", lambda: str(again))):
    try:
        call()
        print(f"the second, {name:10}: works")
    except AttributeError as e:
        print(f"the second, {name:10}: AttributeError: {e}")
