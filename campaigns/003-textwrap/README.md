# Campaign 003: textwrap

**textwrap** is a Rust library that breaks a text into lines of a given width, indents it, and arranges it in columns.
Programs that write help pages in a terminal use it: it was downloaded 83 million times in the last three months. This
is the first campaign on a program in Rust.

| | |
|---|---|
| Library | textwrap, at commit `07fdbbb` of 17 September 2026, its newest code on the day of the study; licence MIT |
| Source | the archive of that commit from GitHub, 110,849 bytes, SHA-256 `fce6acc72f7061bd775a475a245d70529056b4a9fbddec8430262c4457a5608d` |
| Studied on | 27 December 2026, Windows 11, Rust 1.99.1, with all the library's options on (`--all-features`) |
| Testoor | 3.7.2, with cargo-testoor, its tool for Rust |

## The result in four lines

- **One defect found.** After a line break in the text, a line can come out wider than the width that was asked, or break
  too early. The issues and the open pull requests of textwrap hold no report of it.
- **Four defects found again.** Each one has a pull request waiting in textwrap's repository.
- **Two observations**, on empty lines and on spaces at the end of a line.
- **No report is sent.** A campaign documents and learns.

## What was run

**1. The library's tests, as they are.** cargo runs 169 tests, and 61 examples of the documentation: all pass. With
Testoor, each module of tests is a tour, Testoor's word for a test as it runs it, and so is each file of `tests/`: 14
tours, 169 claims kept, none different. The two runs of the 169 tests agree.

```
cargo testoor manifest --out tours.json -- --all-features
cargo testoor graph --out lines.txt
testoor graph --lines lines.txt --out graph.json
testoor run tours.json --graph graph.json --ladder --prose
```

**2. The functions that no test runs.** The library has 57 functions in `src/`. The tests ran 45 of them, and 12 were run
by none (`records/never_ran.json`): comparisons of two options, a default value, the text of an error, the width of the
terminal, three functions kept for random testing, and a second form of one function for a build without an option.

**3. Each tested function broken on purpose.** Testoor's tool for Rust puts a mark at the start of each function, in a
copy of the sources. In a private copy of the tool, the mark also stopped the function whose name was asked for. So one
build served for every function, and the 45 functions took 11 seconds. A test failed 45 times of 45
(`records/mutants.json`).

**4. The library compared with its documentation.** The lists of steps 2 and 3 pointed nowhere: the tests run the code,
and they notice when it stops. So the study went to the documentation. The program `compare/` makes 15 checks of the rules
that it states, such as "a line is never wider than the width, when long words may be broken", on 400,000 short random
texts with random options. This step found the defect.

## Finding 1: a line that is too wide after a line break

textwrap can put one indent before the first line and another before the lines that follow. The documentation of `width`
says "The width in columns at which the text will be wrapped", and that lines may be longer when long words are not
allowed to be broken. Here they are allowed, no word is long, and the width is 12:

```
> cargo run --example wide_line
second indent of 4, width 12
   7 wide  "one two"
   9 wide  "    three"
  13 wide  "    four five"
   7 wide  "    six"
   9 wide  "    seven"
first indent of 4, width 12
  11 wide  "    one two"
   4 wide  "four"
   8 wide  "five six"
   5 wide  "seven"
```

The text has a line break before "four". In the first case, the line after it is 13 wide. In the second, "four" stands
alone although "four five" is 9 wide.

**The cause.** `wrap` treats each line of the text on its own, in `wrap_single_line_slow_path` (`src/wrap.rs`). It
measures the first line that it makes with the width left by the first indent, always. It prints it with the first indent
only when no line came before, and with the second indent otherwise. After a line break, the measure and the print
use two different indents.

**The check of the cause.** In a private copy, one line was changed: the measure uses the second indent when lines came
before. The rule on the width then held on 300,000 random texts, where it had failed 641 times, and the library's 159
tests of `src/` still passed.

**Is it known?** The titles of textwrap's issues and pull requests, the texts of its 118 issues, and the code of its 19
open pull requests give no report of it. The released version 0.16.4 behaves in the same way.

**Why the tests pass.** Two tests of the library wrap a text with line breaks and an indent, and their words are so
short that every line fits. Every function involved is run by many tests, and a test fails when any one of them is broken.
The missing test is a combination: a line break, two indents of different widths, and enough words to fill a line.

## Four defects found again

The program `repro/examples/known.rs` shows the four, and each has a pull request waiting:

| What | textwrap's pull request |
|---|---|
| `fill` drops the last spaces when it was asked to keep them; `wrap` keeps them | 652 |
| `dedent` removes no indent when a line of the text holds only another kind of space, such as a tab | 654 |
| `dedent` changes the line endings of a Windows text | 658 |
| `wrap_columns` gives lines narrower than the total width, for some numbers of columns | 659 |

## Two observations

- **An empty line gets the second indent in one case of three.** It depends on whether the first indent is empty, and on
  `break_words`, which concern something else (`repro/examples/empty_line.rs`).
- **A line can end with a space.** The documentation says that lines "do not have trailing whitespace". With the Unicode
  rules for line breaks, `wrap("see  /usr/bin", 4)` gives `"see "`, then `" /"`.

## textwrap's rules

textwrap's repository has a page for AI coding agents, `AGENTS.md`, on how to build it, test it and prepare a change. This
campaign follows the rule of this repository and sends nothing. Finding 1 is counted as **found**.

## What Testoor learned

See [LESSONS.md](../../LESSONS.md), campaign 003.
