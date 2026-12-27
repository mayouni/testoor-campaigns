# What Testoor learned from its campaigns

Each campaign ends with what it showed about Testoor itself. A lesson that asks for a change is made in Testoor's own
repository, and this page then names the version that carries it.

## Campaign 001: click 8.5.1 (27 December 2026, Testoor 3.7.2)

**What worked**

- **The list of functions that no test runs found the defect.** It pointed at a public class with no test, and the
  defect was one method away. On a library as well tested as click, this list is the shortest way to a place that
  nobody looked at.
- **Click's 43 test files ran as tours with no change to them**, and Testoor's counts agreed with pytest's.
- **Breaking 418 functions on purpose took 8 minutes**, because each change runs only the test files that reach the
  function, which Testoor's record of the run names.

**What Testoor does next** (lesson 6 comes from choosing the second library)

| | What the campaign showed | What Testoor will do |
|---|---|---|
| 1 | Breaking each function on purpose is a tool of this repository, `tools/planted.py`. Testoor has it for programs in Haro. | **Done** in pytest-testoor 0.4.0 (27 December 2026): `python -m pytest_testoor mutate`. |
| 2 | The list of functions that no test runs mixed three kinds: code for another system, code of tests skipped here, and code with no test anywhere. Only the third matters. | **Done** in pytest-testoor 0.6.0 (27 December 2026): `python -m pytest_testoor untested` sorts them by the reason, and names first the classes that no test runs. |
| 3 | A test file that could not be read gave one line, "the file can be collected", with no cause. The cause was one line of Python's error. | **Done** in pytest-testoor 0.6.0 (27 December 2026): the claim ends with the line and the error. |
| 4 | Click's tests read click's installed version, which a source folder does not have. | **Done** in pytest-testoor 0.6.0 (27 December 2026): the guide has the section, tried on click in a new environment. |
| 5 | `tools/planted.py` stopped at its time limit and started again from the first function. | **Done** in pytest-testoor 0.4.0 (27 December 2026): `mutate --out` goes on from its last record. |
| 6 | For a library of one file, `xmltodict.py`, the option `--src xmltodict.py` recorded none of its functions; without the option, all were recorded. | **Done** in pytest-testoor 0.7.0 (27 December 2026): `--src` takes a file. |

**What the method learned**

- **Read the library's rule on AI before choosing it.** Click's maintainers refuse reports prepared with AI tools. The
  study was still worth making, for the lessons above, and the finding stays in our record.
- **Search the issues before believing a finding is new.** One of the two defects was known and declined seven weeks
  before the campaign.
- **A library of this quality gives few findings.** Its tests noticed every function broken on purpose. The next
  campaign looks for a library whose maintainers welcome reports, and where step 4 leaves functions unnoticed.

## Campaign 002: boltons (27 December 2026, Testoor 3.7.2)

**What worked**

- **Every finding was in a function that no test runs.** The list of 223 such functions held the four defects.
- **The examples of the documentation ran as tours**, beside the test files, and the counts agreed with pytest's.
- **Breaking all 671 tested functions took 208 seconds**, with three copies of the library at work.
- **Comparing a class with a simple model found three of the four defects**, in thousands of short random series of
  steps.

**What Testoor does next**

| | What the campaign showed | What Testoor will do |
|---|---|---|
| 7 | The tours for the documentation's examples were added to the manifest by hand, one for each module. | **Done** in pytest-testoor 0.4.0 (27 December 2026): `manifest --doctest-modules`. |
| 8 | The comparisons with a model were plain programs, outside Testoor's record. Testoor records a claim checked over many inputs for a program in Haro. | **Done** in pytest-testoor 0.5.0 (27 December 2026): `testoor_inputs.for_all`, one claim with its inputs and its seed. |
| 9 | Two functions were reported as unnoticed for reasons of the system: a second form of the function for another system, and a destructor. | **Done** in pytest-testoor 0.4.0 (27 December 2026): `mutate` gives an error to every form of the function, and gives the reason when it cannot judge. |
| 10 | A function with one form for each system is one dot in the graph. | **Done** in pytest-testoor 0.7.0 (27 December 2026): `kit.system`, then `kit.system#2`, and `untested` says which one this system uses. |

**What the method learned**

- **Search the texts, not only the titles.** A search of titles missed two of the three known defects; the pull
  requests that repair them name the method in their text.
- **Count the reports a library receives before choosing it.** Boltons has about 100 open reports of two months. A new
  report joins a long line, and most of what a study finds is already there.
- **Study the newest code, not the last release.** The release of boltons was two months behind its code, and that code
  had repaired dozens of defects.

## Campaign 003: textwrap (27 December 2026, Testoor 3.7.2 with cargo-testoor)

**What worked**

- **The tool for Rust ran a known library with no change to it**: 14 tours, 169 claims, as cargo's own run gives.
- **One build was enough to break every function.** The mark that the tool puts in each function can also stop it, so the
  45 functions took 11 seconds, where the Python campaigns took minutes.
- **Rules taken from the documentation, checked on random inputs, found the defect** and three of the four known ones. The
  fourth, on line endings, came from reading the function `dedent`.

**What Testoor does next**

| | What the campaign showed | What Testoor will do |
|---|---|---|
| 11 | Breaking each function of a Rust program needed a private copy of cargo-testoor, with one more line in the mark. | **Done** in cargo-testoor 0.2.0 (27 December 2026): `cargo testoor mutate`. |
| 12 | cargo runs 61 examples of the documentation, and the tours leave them out. | **Done** in cargo-testoor 0.4.0 (27 December 2026): the manifest says how many. On textwrap it counts 61, as cargo does. |
| 13 | The rules and the random inputs were a program of 100 lines, outside Testoor's record: lesson 8 again, now in Rust. | **Done** (27 December 2026): the crate `testoor-inputs`, and `for_all` in Python, with the inputs of Testoor's core. |

**What the method learned**

- **The list of functions that no test runs is one way of two.** It led to the defects of campaigns 001 and 002. Here it was
  almost empty, and the defect was in a function that many tests run.
- **A test that runs a function does not try its combinations.** The defect needed three things at once: a line break, two
  indents of different widths, and a full line. Random options met them 641 times in 300,000.
- **Check a cause by changing it.** One line changed in a private copy made the rule hold, and turned a guess into a cause.

## Campaign 004: xmltodict (27 December 2026, Testoor 3.7.2 with pytest-testoor 0.5.0)

**What worked**

- **Testoor's own commands did the whole study**: the run, the list of untested functions, each function broken on purpose, and
  the rules. The first three campaigns each needed a tool made for them.
- **34 rules were checked in 67 seconds**, 29 of them on 584,000 documents in all.
- **The simplest document was a real help.** Each false rule ended on a document of one or two elements, which said at once
  whether the library or the rule was wrong. Several times it was the rule.

**What Testoor does next**

| | What the campaign showed | What Testoor will do |
|---|---|---|
| 14 | A control character in a test's text goes as it is into the JSON record, and other programs cannot read the record. | **Done** in Testoor 3.7.3 (27 December 2026), for control characters and for text that is not UTF-8. |
| 15 | A `;` cannot be one of a rule's letters or options, since it separates the values. | **Done**, 27 December 2026, in Python, in Rust and in the core: a `;` between the quotes is a letter. An option of `one` cannot hold one. |
| 16 | A tree, here a document, is made from a list of steps, and each campaign that needs one writes that again. | **Done**, 27 December 2026: the guide has the recipe, and the test it shows is one that Testoor's own checks run. |

**What the method learned**

- **Read the open pull requests after writing the rules.** Read before, they guide the rules, and a defect found again proves less.
- **A campaign that finds nothing new is a result.** It says how well a library is made, and here it showed a defect of the tool.
- **Work the answer out apart.** The rules compare the library with what the steps say, and never with the library itself.
  A library compared with itself agrees with its own mistakes.
