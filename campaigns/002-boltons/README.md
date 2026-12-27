# Campaign 002: boltons

**boltons** is a collection of small utilities for Python: sets that keep their order, dictionaries with several values
for a key, statistics, tracebacks, files, and more. Its author, Mahmoud Hashemi, welcomes work prepared with AI tools
when it names the tool and shows what was asked.

| | |
|---|---|
| Library | boltons, at commit `d31d821` of 25 October 2026, its newest code on the day of the study; licence BSD-3-Clause |
| Source | the archive of that commit from GitHub, 282,755 bytes, SHA-256 `11898c309cb94381f3b854b622d39fa2a351fe6c0670227f15709fd7282fd681` |
| Studied on | 27 December 2026, Windows 11, Python 3.13.15, pytest 9.1.1 |
| Testoor | 3.7.2, with its pytest plug-in and its graph tool for Python |

## The result in four lines

- **One defect found.** `TracebackInfo.from_dict()` returns an object that can be neither saved again nor printed.
  Boltons' issues and pull requests hold no report of it.
- **Three defects found again.** Each one has a pull request waiting in boltons' repository.
- **One observation**, on a sentence of the documentation of `Stats.trim_relative()`.
- **No report is sent yet.** The author of this repository decides whether finding 1 goes to boltons, and sends it.

## What was run

**1. Boltons' tests and the examples of its documentation, as they are.** Boltons checks two things: its test files, and
the examples written in the documentation of its functions. pytest runs both: 773 passed, 1 skipped, 1 failed. The
failure is a test of line endings on Windows, which boltons knows (issue 893). With Testoor, each of the 29 test files
is a tour, Testoor's word for a test as it runs it, and so is each of the 30 modules with its examples: 773 claims kept,
1 different, 1 that this system could not judge. The two runs agree.

```
python -m pytest_testoor manifest tests --src boltons > tours.json     (then one tour added for each module's examples)
python -m pytest_testoor graph boltons --out lines.txt
testoor graph --lines lines.txt --out graph.json
testoor run tours.json --graph graph.json --ladder --prose
```

**2. The functions that no test runs.** Testoor's graph of boltons has 894 functions. The tests and the examples ran
671 of them; 223 were run by none (`records/never_ran.json`). Whole classes are among them: `FastIterOrderedMultiDict`,
`DummyFile`, and most of the comparison methods of `IndexedSet`.

**3. Each tested function broken on purpose.** `tools/planted.py` put an error at the start of each of the 671
functions, ran the tests and the examples that reach it, and took the error out again: 208 seconds in all. A test
failed 669 times. The two other functions cannot be noticed on this system: one is the Linux form of a function that
has a second form for Windows, and one is a destructor, whose errors Python ignores (`records/planted.json`).

**4. The 223 functions, studied against boltons' documentation.** Two programs did this study. The first compares four
classes with a simple model, over thousands of short random series of steps: `IndexedSet` with a list without repeats,
the complement sets with sets on a small universe, `BarrelList` with a list, `FastIterOrderedMultiDict` with
`OrderedMultiDict`. The second calls the other functions of the list, about fifty calls, and prints what they return, to be read against
their documentation. Every finding below is in a function of the list of step 2.

## Finding 1: a traceback read back from its saved form cannot be used

`TracebackInfo` is boltons' record of a traceback, the list of calls that Python prints when an error stops a program.
`to_dict()` saves it as plain data, and the documentation of `from_dict()` says in full: "Complements
`TracebackInfo.to_dict()`".

```
> python repro/traceback_from_dict.py
the first object prints : Traceback (most recent call last):
a frame of the first    : Callpoint
a frame of the second   : dict
the second, to_dict() : AttributeError: 'dict' object has no attribute 'to_dict'
the second, str()     : AttributeError: 'dict' object has no attribute 'tb_frame_str'
```

**The cause.** `from_dict()` is one line, `return cls(d['frames'])`, under the note "TODO: check this." (`boltons/tbutils.py`,
line 314). It keeps each frame as the plain data it was given. Every other method expects a `Callpoint`, boltons' object
for one call of the traceback, so the object that `from_dict()` returns fails as soon as it is saved or printed.

**Is it known?** A search of boltons' 275 issues and 639 pull requests, titles and texts, for `from_dict`,
`TracebackInfo`, `Callpoint` and `tb_frame_str` gives no report of it. The nearest are issue 112, of 2017, on saving as
JSON, and issue 772, on another class.

## Three defects found again

Each was found by the study before the search, and each has a pull request waiting:

| What | The program | Boltons' pull request |
|---|---|---|
| `IndexedSet.issuperset()` answers False when the other list repeats an item | `repro/indexedset_superset.py` | 615 and 699 |
| `FastIterOrderedMultiDict` gives the first value of a key where `OrderedMultiDict` gives the latest | `repro/fastiter_omd.py` | 620 |
| `with DummyFile(path) as f` gives None in place of the file | `repro/dummyfile_with.py` | 635 |

## Observation: `trim_relative()` and the list it was given

The documentation of `Stats.trim_relative()` says: "This operation modifies the data in-place. It does not make or
return a copy." A `Stats` made with `use_copy=False` holds the caller's own list. After `trim_relative()`, the caller's
list is as it was, and the `Stats` holds a new, sorted list. The sentence and the code say two things; either can be
the one intended.

## Boltons' rule on AI, and what we do

The template of boltons' pull requests says: "AI-assisted PRs are welcome here, on two conditions: say what you used,
and show what you asked it." It also asks each contributor to say, in their own words, how they came to the library.

Boltons receives many reports: about 100 issues opened from October to December 2026 are open, most of them defects.
Three of our four findings were already there. So we would send one report at most, finding 1, as an issue of a few
lines with its program, naming Claude and Testoor. The author decides, and writes the part that only he can write.
Finding 1 is counted as **found, not confirmed**.

## What Testoor learned

See [LESSONS.md](../../LESSONS.md), campaign 002.
