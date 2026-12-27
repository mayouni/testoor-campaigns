# Campaign 001: click 8.5.1

**click** is a library for writing command-line programs in Python, maintained by the Pallets project. It is one of the
most used Python libraries, and its tests are careful: this is a hard library to find a defect in.

| | |
|---|---|
| Library | click 8.5.1, licence BSD-3-Clause |
| Source | `click-8.5.1.tar.gz` from PyPI, 399,151 bytes, SHA-256 `9bbfada76703fd1d784b83eea012e3e8c6a001a876543ef104fa56aaaeb072b4` |
| Studied on | 27 December 2026, Windows 11, Python 3.13.15, pytest 9.1.1 |
| Testoor | 3.7.2, with its pytest plug-in and its graph tool for Python |

## The result in four lines

- **One defect found.** A mistyped command gets no suggestion when the commands come from a `CommandCollection`, or from
  a group that loads its commands when they are needed. It is in click's newest code, and click's list of issues holds no report of it.
- **One defect found again.** A write opened with `atomic=True` that fails half-way still replaces the file. Click's
  maintainers know it and keep it as it is.
- **One observation.** "Did you mean" names hidden commands and hidden options.
- **No report is sent to click.** Its maintainers refuse reports prepared with AI tools, and we respect that.

## What was run

**1. Click's own tests, as they are.** pytest: 2,356 passed, 102 skipped, 1 expected failure. With Testoor, each of the
43 test files is a tour, Testoor's word for a test as it runs it: 2,357 claims kept, none different, 102 that this
system could not judge (the tests that click skips on Windows). The two runs agree.

```
python -m pytest_testoor manifest tests --src src > tours.json
python -m pytest_testoor graph src --out click.lines.txt
testoor graph --lines click.lines.txt --out click.graph.json
testoor run tours.json --graph click.graph.json --ladder --prose
```

The tests read click from its source folder. One test file asks Python for click's installed version, so the folder
`src/click-8.5.1.dist-info` holds a copy of the archive's `PKG-INFO`, named `METADATA`. Nothing of click was changed.

**2. The functions that no test runs.** Testoor's graph of click has 505 functions. The tests ran 425 of them; 80 were
run by no test on this system (`records/never_ran.json`). Eighteen of the 80 are click's code for the Windows console,
and others belong to tests that click skips on Windows. Among the rest, one group stood out: the four methods of
`CommandCollection`, a class of click's public interface, are run by no test at all.

**3. Each tested function broken on purpose.** `tools/planted.py` put an error at the start of a function, ran the test
files that reach it, and took the error out again. In 7 minutes it tried 375 of the 425 functions: 371 times a test
failed, as it should, and 4 functions that Python declares with several signatures were left alone. No function was run by the tests and checked by none
(`records/planted.json`). Click's tests notice a broken function.

**4. The places of step 2, studied against click's documentation.** This step found the defect.

## Finding 1: no suggestion for a mistyped command of a collection

Since version 8.4, click answers a mistyped command with a suggestion (its list of changes: "Add `NoSuchCommand`
exception with suggestions for misspelled commands"). The suggestion is given for a plain `Group` only:

```
> python repro/suggestion.py
Group                      Error: No such command 'deplyo'. Did you mean 'deploy'?
CommandCollection          Error: No such command 'deplyo'.
Group with list_commands   Error: No such command 'deplyo'.
```

The second line is a `CommandCollection`, click's own class for joining several groups. The third is a group that gives
its commands by `list_commands()` and `get_command()`, the pattern that click's documentation teaches for commands
loaded when they are needed (`docs/complex.md`, "Defining the Lazy Group"). In both, `deploy` runs when it is typed
correctly.

**The cause.** `Group.resolve_command` builds the suggestion from `self.commands`, the group's own dictionary
(`src/click/core.py`, line 2111). A collection's commands are in its sources, and a lazy group's commands are behind
`list_commands()`, so the dictionary is empty. Asking `self.list_commands(ctx)` would give the names in the three cases.

**Is it known?** Click's code of 27 December 2026 (commit `fb0a8e1`) reads the same dictionary. A search of click's
issues and pull requests for the exception's name, "Did you mean", "possibilities" and "misspelled command" gives the
request for the feature (3107) and its pull request (3228); neither speaks of collections or of lazy groups.

**How Testoor led to it.** The list of step 2 showed that no test runs `CommandCollection`. Reading what a collection
inherits from `Group`, method by method, showed the one place that reads the dictionary where every other reads
`list_commands()`.

## Finding 2: a failed atomic write replaces the file (known)

Click's documentation says that with `atomic=True` "all writes go into a separate file in the same folder, and upon
completion the file will be moved over to the original location". A write that fails half-way is moved too:

```
> python repro/atomic.py
after the failed write, the file holds: 'half of the new con'
```

`_AtomicFile.__exit__` passes `delete=True` to `close()` when an error left the block, and `close()` does not read it.
Testoor's list showed that no test runs `__exit__`. **Click's maintainers know this**: issue 3903, closed on 3 November
2026 with the answer that they do not plan to extend the atomic mode. The campaign found it again without knowing; the
search of step 6 told us.

## Observation: "Did you mean" names what is hidden

```
> python repro/hidden.py
Error: No such command 'secrte'. Did you mean 'secret'?
Error: No such option '--internl'. Did you mean '--internal'?
```

A command or an option marked `hidden=True` is left out of the help page, and is named by a suggestion. Click's
documentation says only that hidden things are left out of the help, so this is a question of design for click's
maintainers, and we count it as an observation.

## Click's rule on AI, and what we do

Pallets publishes a policy on contributions made with AI tools (`palletsprojects.com/contributing/llm-ai`): a
contribution that looks generated is closed, and its author may be blocked. Twenty issues of click have a title that begins
"[rejected AI]", among them finding 2.

This campaign was made by an AI agent with Testoor, so **we send no report to click**. Finding 1 stays in this record,
with its program. Rule 4 of this repository counts a defect when the maintainers confirm it: finding 1 is reproduced and
unreported, and it is counted as **found, not confirmed**.

## What Testoor learned

See [LESSONS.md](../../LESSONS.md), campaign 001.
