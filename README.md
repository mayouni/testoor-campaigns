# Testoor campaigns

A **campaign** is one study of a known library with [Testoor](https://github.com/mayouni/testoor), Softanza's testing
framework. Its aim is to find a defect that the library's own tests do not show, and to learn what Testoor needs next.

Each campaign has a folder of its own, with the library's exact version, the commands to run the study again, what was
found, what the library's maintainers know or answered, and what Testoor learned.

## The campaigns

| | Library | Version | Language | Result |
|---|---|---|---|---|
| [001](campaigns/001-click-8.5.1/README.md) | click | 8.5.1 | Python | one defect found, one found again |
| [002](campaigns/002-boltons/README.md) | boltons | commit d31d821 | Python | one defect found, three found again |
| [003](campaigns/003-textwrap/README.md) | textwrap | commit 07fdbbb | Rust | one defect found, four found again |
| [004](campaigns/004-xmltodict/README.md) | xmltodict | 1.1.1 | Python | 29 rules of 34 hold; five defects found again, and one found in Testoor |

## How a campaign is run

A library's own tests pass every day, so running them again finds nothing new. A campaign looks where those tests do
not look. An AI agent does the study, Testoor judges every run, and a person confirms each finding.

1. **Choose the library and read its rules.** Record its exact version, the address and the SHA-256 of the file
   downloaded, and its licence. Read how its maintainers want reports to be sent, and what they say about reports
   prepared with AI tools. Count the reports that it received in the last two months.
2. **Run its tests as they are**, plain and with Testoor. The two runs must agree before the study starts.
3. **List the functions that no test runs.** Testoor draws the program as a graph, with one dot for each function, and
   records the functions that each test file ran.
4. **Break each tested function on purpose**, one at a time, and run the tests that reach it. A function whose tests
   still pass is run by the tests and checked by none of them. For Python, Testoor does it with
   `python -m pytest_testoor mutate`; campaigns 001 and 002 used its first form, `tools/planted.py`.
5. **Study those places against the library's own documentation.** For each one the agent writes a short program that
   shows what the library does, and compares it with what the documentation says. Where a class has a simpler
   equivalent, a program compares the two over many short random series of steps. Where the documentation states a rule,
   a program checks it over many random inputs and options (`for_all`, in Python and in Rust).
6. **Search the library's issues and pull requests** for each finding, open and closed, in their titles and their
   texts, and read its newest code.
7. **Write each finding** as a program of a few lines, with what was expected, what happened, and the sentence of the
   documentation it contradicts.

## Four rules

1. A finding is reported only when a program of a few lines reproduces it, and the library's own documentation says
   otherwise.
2. A campaign documents and learns. Its findings stay in this record, and no report goes to a library's maintainers
   (the author's decision of 27 December 2026).
3. A security problem goes to the maintainers in private, and is published here once it is repaired.
4. A finding is written as **found**: reproduced by its program, and absent from the library's issues on the day of the
   study. It is written as confirmed only when the library's maintainers say so.

## What Testoor learns

[LESSONS.md](LESSONS.md) lists what each campaign showed about Testoor itself: what worked, and what Testoor will do
next because of it.

## Licence

The text and the tools of this repository are under the MIT licence: see `LICENSE`. Each library studied stays under its
own licence, and its code is downloaded for the study, never copied here.

Testoor is a [Softanza](https://mayouni.github.io/stzsite/) project. © 2020–2026 Mansour Ayouni.
