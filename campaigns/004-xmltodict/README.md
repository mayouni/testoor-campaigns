# Campaign 004: xmltodict

**xmltodict** is a Python library that turns an XML document into a dictionary, and a dictionary back into XML. It is one
file of 717 lines, with about 5,800 stars on GitHub. This is the first campaign made with Testoor's own commands from its first
step to its last.

| | |
|---|---|
| Library | xmltodict 1.1.1, of 8 December 2026, its newest code on the day of the study; licence MIT |
| Source | `xmltodict-1.1.1.tar.gz` from PyPI, 34,043 bytes, SHA-256 `3a039b00d42d599c1d558cfde30e53b803f3cb4328631b56cd2b154f86998445` |
| Studied on | 27 December 2026, Windows 11, Python 3.13.15, pytest 9.1.1 |
| Testoor | 3.7.2, with pytest-testoor 0.5.0 |

## The result in four lines

- **The library keeps its promises.** 29 rules written from its guide hold on 584,000 small documents.
- **Five defects found again.** Five more rules are false, and each has a pull request waiting in xmltodict's repository.
- **A defect found in Testoor.** One of the rules uses control characters, and Testoor wrote them as they are in its record,
  which is then no JSON that another program can read.
- **No report is sent.** A campaign documents and learns.

## What was run

**1. The library's tests, as they are.** 329 pass with pytest, and 329 claims are kept with Testoor.

```
python -m pytest_testoor manifest tests > tours.json
python -m pytest_testoor graph > lines.txt
testoor graph --lines lines.txt --out graph.json
testoor run tours.json --graph graph.json --json > run.json
```

**2. The functions that no test runs.** One of 23: the few lines that serve the command line (`records/never_ran.json`).

**3. Each tested function broken on purpose.** A test failed for each of the 22, in 9 seconds (`records/mutants.json`).

```
python -m pytest_testoor mutate run.json --graph graph.json --manifest tours.json --out mutants.json
```

**4. The guide's promises, as rules.** The lists of steps 2 and 3 are as good as they can be, so the study went to the guide.
Each promise became a rule, checked by `for_all` on thousands of documents. The documents are made from a list of steps, "open
a, add a text, close", and what xmltodict should read in each is worked out from the steps, never from the XML
(`rules/documents.py`). Some of the rules:

- what `parse` gives is what the document holds, with each choice of spaces, lists, comments and text;
- `parse(unparse(d))` gives `d` back, indented or not;
- a document cut into pieces at any place reads as the whole;
- the items given one by one are those of the whole document;
- names with namespaces go there and back, with any separator;
- `unparse` leaves the dictionary that it was given as it was.

```
python -m pytest rules/test_hold.py          29 passed
python -m pytest rules/test_known.py         5 failed
```

## Five defects found again

The titles of the open pull requests were read at the start of this study, to know the library, and the last rules were aimed
at callbacks, where many of them are. So these five say that the rules can find such defects; they were no discovery. Each has a
pull request waiting:

| The rule that is false | The simplest document found | xmltodict's pull request |
|---|---|---|
| the path given with a comment or a text names the element that holds it | `<r><!--c--></r>` | 478 |
| a name that is no XML name is refused | an element named `1` | 424, and issue 418 |
| a function that changes the values changes them in streaming too | `<r>x</r>`, item by item | 479 |
| a path that a program keeps stays as it was given | `<r></r>` | 472 |
| a list that the program gives for one element stays one value | `<r><b></b><b></b></r>` | 459 |

The five pull requests are of August to December 2026, and the newest is of the day of the study: xmltodict is looked at closely, by
people and by agents.

**One thing that is so on purpose.** An empty comment is left out on the way back to XML. A rule showed it, and a test of
xmltodict says that it is meant.

## The defect found in Testoor

A rule on odd characters has a control character in its text. Testoor's record holds the rule's text, and wrote that character as
it is. JSON asks for it to be written `\u0001`, so the record could not be read by Python. The same happens when a test prints
one, such as the code that colours a terminal's text. It is lesson 14.

## What Testoor learned

See [LESSONS.md](../../LESSONS.md), campaign 004.
