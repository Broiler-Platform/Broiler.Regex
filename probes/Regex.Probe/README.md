# The Native AOT probe

`probes/Regex.Probe` is the shared JavaScript libraries programme's convention 12 for Broiler.Regex
([`docs/conventions.md`](../../docs/conventions.md)): an executable published with the settings of Broiler.VM's
composition roots (Native AOT, full trimming, invariant globalization, system resource keys, every trim warning on
its own, warnings as errors) that runs fixed populations through the library, so that CI can show the library
compiles into a Native AOT image with no warning and answers there as it answers under the JIT, byte for byte. It
is not packed. Since task 2.14 of SJL-11.2 it also runs bundle `sjl-11-001`'s part C, the adversarial corpus
([the rule](../../docs/evidence/sjl-11-001/decision-rule.md)).

*Written 2026-10-27, at task 2.14 of SJL-11.2; before it the probe's modes were described in `Program.cs` alone.*

## Modes

| Command | What it does | Exit |
|---|---|---|
| `Broiler.Regex.Probe [--report path]` | On a thread of 1 MiB, the smallest stack the corpus declares: the smoke population `smoke-1` (`ProbePopulation.cs`), the new backend's cases `engine-1` (`EnginePopulation.cs`) and the text helpers' populations `text-1` (`TextPopulation.cs`); the report to standard output and, with `--report`, to the file | 0; 2 on arguments it does not read |
| `Broiler.Regex.Probe --adversarial corpus.tsv [--report path]` | Part C: every row of the adversarial corpus, each in a child process of the probe, against its declared status (below) | 0 when every row gives its declared status; 1 when a row differs, a child ends abnormally or a row waits; 2 on arguments or a corpus it cannot read |
| `Broiler.Regex.Probe --vectors dir [--report path]` | Part D, since task 2.12: the pinned copy of Broiler.JS's regular-expression vectors in `dir` (`tests/Vectors`), its pin checked first, run through the library runner of `Broiler.Regex.Tests/Vectors/` on a 1 MiB thread (below) | 0 when every vector the rule holds to its `out` gives it; 1 when one does not; 2 on arguments, a pin it refuses or a file it cannot read |
| `Broiler.Regex.Probe --test262 dir --unreadable list [--report path]` | Check B-2, since task 2.10: test262's literal syntax tests, `property-escapes/generated` and `unicodeSets/generated` in the checkout `dir`, run through the library runner of `Broiler.Regex.Tests/Test262Library/` on a 16 MiB thread, with the unreadable list `list` (`test262/library-unreadable.txt`; below) | 0 when every file passes and the list names exactly the files the runner cannot judge; 1 otherwise; 2 on arguments, or a checkout or list it cannot read |
| `Broiler.Regex.Probe --engine-row corpus.tsv id` | Hidden: one row of the corpus in this process, on a thread of the corpus's declared stack; writes `id status` on standard output and `units n` on standard error | 0 when the row ran, whatever it answered; 3 when the corpus cannot be read or has no such row; a crash ends the process |

Under the JIT the probe runs as `dotnet probes/Regex.Probe/bin/Release/net10.0/Broiler.Regex.Probe.dll`; under Native
AOT as the image `dotnet publish probes/Regex.Probe -c Release -r <rid>` writes to
`probes/Regex.Probe/bin/Release/net10.0/<rid>/publish/`.

## The adversarial corpus (`--adversarial`)

The rule's part C asks for `probes/Regex.Probe --adversarial` "built under the JIT and published with Native AOT
under Broiler.VM's root settings, on ubuntu-latest and windows-latest, each row in a child process on a thread of
the smallest stack the corpus's header declares", with "each child's exit and status line retained".

- **The corpus** is read by `AdversarialCorpus.cs`, the corpus's one reader, which the child mode and
  `Broiler.Regex.Tests` read too: the format of [`tests/Adversarial/README.md`](../../tests/Adversarial/README.md)
  section 1, its `corpus-format` (1) and `stack-bytes` headers, the column line and the rows. A corpus in another
  format is refused, and the mode exits 2.
- **The children.** The probe starts itself once per row, one at a time, in ordinal order of the ids, with
  `--engine-row`: as `dotnet` and the probe's assembly when it runs under `dotnet`, and otherwise as its own
  executable, the Native AOT image or the apphost. The child builds the row's pattern and subject from their
  expressions (`EngineRun.Expression`) and runs its operation under its policy through the new backend's entry
  (`EngineRun.Answer`), all on a thread of the header's `stack-bytes`, 1,048,576 bytes. A child that exits other
  than 0, writes anything but one line `id status`, or runs past 120 seconds (it is then stopped) has **ended
  abnormally**. Otherwise its status, with the corpus's `x^k` written out, either **gives the declared status** or
  **differs**.
- **Rows that wait.** None: since the integration of tasks 2.8 and 2.14, `EngineRun.Answer` runs a row whose
  operation is `validate` through the validate entry, and the seven such rows run as every other row does. The mode
  still names a `validate` row on the report's `waiting` line, and counts it, if the runner answers that operation
  `unsupported`, a regression, and such a row fails the run (exit 1); `eng/adversarial-controls.py` refuses such a
  report, and `AdversarialCorpusTests` lists no row that waits.
- **The report** is deterministic: a header with the corpus's SHA-256, then one line per row with the child's exit
  code, its status line, the units it wrote, and the verdict; then the counts, the rows waiting and the rows
  reported (those that differ or end abnormally). It holds no time, path or machine and no text of a child's
  standard error, which differs between the JIT and Native AOT when a child crashes. So when no child ends
  abnormally, the JIT's report and the Native AOT image's compare byte for byte on one platform, which is part C's
  comparison. A child that crashes still makes them differ, by the exit code the report keeps (134 under the JIT and
  139 under Native AOT for a stack overflow on linux-x64); such a run fails already, and part C cannot be met by it.

*Dated note, 2026-11-01 (the integration of tasks 2.8 and 2.14 of SJL-11.2): task 2.8's validate entry runs the
`validate` rows, so none waits, and a row that waits now fails the run. The modes table gave the mode's exit as "0
when no row differs and no child ends abnormally; 1 otherwise", so a run with rows waiting exited 0. The bullet on
rows that wait read: "A row whose operation is `validate` waits for task 2.8, the validate entry, and is not run,
while `EngineRun.Answer` answers that operation `unsupported`. It is named on the report's `waiting` line and counted.
When task 2.8 gives the runner the operation, those rows run with no change to the mode." The paragraph below said "a
row that differs or a child that ends abnormally fails the step". The report's format is unchanged: a row that waits
is still named in task 2.14's words, "not run: waits for task 2.8 (the validate entry)".*

CI's `native-aot-probe` job runs the mode under Native AOT and under the JIT on ubuntu-latest (linux-x64) and
windows-latest (win-x64) and compares the two reports with `cmp`; a row that differs, a child that ends abnormally or
a row that waits fails the step. On 2026-10-27 at linux-x64 locally, the mode took about 2 seconds under Native AOT and 6 under the
JIT, and the two reports were the same file. On 2026-11-01, at the integration of tasks 2.8 and 2.14, with the seven
`validate` rows run, about 2 seconds and 7, and the two reports were again the same file: all 65 rows give their
declared statuses.

## Part C's controls

The rule names two controls, each "a scratch build", each "reverted and the revert checked":

| Build | The line changed | What the report must show |
|---|---|---|
| `dotnet build probes/Regex.Probe -c Release -p:RegexAdversarialControl=steps` | `Engine/RegexProgram.cs`, in `RegexProgram.Match`: after the machine runs, a `LimitExceeded` naming steps is answered `NoMatch` | (1) every K, A, L, W and G row reported, and no other |
| `dotnet build probes/Regex.Probe -c Release -p:RegexAdversarialControl=nesting` | `Parsing/RegexNesting.cs`, in `RegexNesting.Descend`: the check of the caller's limit never refuses | (2) every N row past the limit, all 15, reported, ending abnormally or differing, and no other |

[`AdversarialControls.targets`](AdversarialControls.targets) makes the build: with the switch set the probe does not
reference the library project, but compiles the library's sources into itself, with the declared file replaced by a
copy under `obj/` in which the declared line is changed; the build fails if the line is not in the file exactly
once. The changed line holds a string of its own (`adversarial control 1 (part C)`, `... 2 ...`), so a search finds
the control where it is. The library's source is never changed, and the library project is not built in either
mode, so `Broiler.Regex.dll` and the package cannot carry a control: the switch is MSBuild's alone, with no
preprocessor directive (convention 17), as the fuzz target's planted defect is. The revert is the next build without
the switch.

[`eng/adversarial-controls.py`](../../eng/adversarial-controls.py) holds a report to its control, reading the corpus
itself: the report's SHA-256 is the corpus's, every row is there once in id order, the rows reported are exactly the
control's (`--control steps` or `nesting`) or none (`--control none`, the revert), every other row gives its declared
status, no row waits, and the probe's exit code agrees. Its `--holds` and `--lacks` search files
for a text in UTF-16 and UTF-8. CI's `adversarial-controls` job builds each control, runs it and checks its report,
shows the control's text in the control's probe assembly, shows that no control built `Broiler.Regex/bin`, then
builds the probe as usual, checks that report as the revert, and shows that the library's DLL lacks both the
controls' text and the switch's name. 30 to 45 seconds of builds and runs locally on linux-x64 (35 and 36 on two
fresh copies of the tree at `57002e0`, every build without build servers); 46 and 50 seconds on two fresh copies at
the integration of tasks 2.8 and 2.14, on a busier machine (load average about 8), with the seven `validate` rows
run.

*Dated note, 2026-11-01 (the integration of tasks 2.8 and 2.14 of SJL-11.2): with the `validate` rows run, the table's
cell for control (2) read "(2) every N row past the limit reported, ending abnormally or differing, and no other", and
the script's rule above read "every other row gives its declared status or, for a `validate` row, waits, and the
probe's exit code agrees". The script now refuses a report with a row that waits, under any control, and holds control
(2) to all 15 N rows past the limit; the exit code it agrees with is 1 when a row is reported or waits, as the mode's
now is.*

What the controls reported on 2026-10-27, the same under the JIT and under Native AOT on linux-x64:

- Control (1): the 17 rows of the classes K, A, L, W and G answered `nomatch` where they declare `limit:steps`, and
  were reported as differing; the other 41 rows run gave their declared statuses.
- Control (2): N02, N08 and N14, one level past the limit, compiled (`ok`) and differed; N04, N05, N10, N11, N16 and
  N17, 20,000 and 1,000,000 levels deep, overflowed the 1 MiB stack in the parser and ended abnormally (exit 134
  under the JIT, 139 under Native AOT); N01, N07 and N13, at the limit, gave their declared statuses. The six N rows
  past the limit whose operation is `validate` wait for task 2.8 and are not reached.

What they reported on 2026-11-01, at the integration of tasks 2.8 and 2.14, the same under the JIT and under Native
AOT on linux-x64 but for the exit code of a crash, with no row waiting:

- Control (1): the same 17 rows reported, differing; the other 48 rows gave their declared statuses, the seven
  `validate` rows among them.
- Control (2): all 15 N rows past the limit reported. N02, N08 and N14 (`compile`) and N03, N09 and N15
  (`validate`), one level past the limit, answered `ok` and differed; N04, N05, N10, N11, N16 and N17 (`compile`)
  and N06, N12 and N18 (`validate`), 20,000 and 1,000,000 levels deep, overflowed the stack in the parser and ended
  abnormally; N01, N07 and N13 gave their declared statuses, and so did the 47 rows of the other classes.

## Locally

```sh
dotnet build probes/Regex.Probe -c Release
dotnet probes/Regex.Probe/bin/Release/net10.0/Broiler.Regex.Probe.dll --adversarial tests/Adversarial/corpus.tsv --report adversarial-jit.txt
dotnet publish probes/Regex.Probe -c Release -r linux-x64
probes/Regex.Probe/bin/Release/net10.0/linux-x64/publish/Broiler.Regex.Probe --adversarial tests/Adversarial/corpus.tsv --report adversarial-aot.txt
cmp adversarial-jit.txt adversarial-aot.txt

dotnet build probes/Regex.Probe -c Release -p:RegexAdversarialControl=steps
dotnet probes/Regex.Probe/bin/Release/net10.0/Broiler.Regex.Probe.dll --adversarial tests/Adversarial/corpus.tsv --report control-steps.txt
python3 eng/adversarial-controls.py --control steps --corpus tests/Adversarial/corpus.tsv --report control-steps.txt --exit $?
dotnet build probes/Regex.Probe -c Release   # the revert, before any other use of the probe's build
```

A control build leaves the probe's `bin/` and `obj/` holding the control; build the probe without the switch before
the tests, which run its child mode, or the architecture tests, which read its assembly.

## The vectors (`--vectors`)

*Added 2026-11-02, at task 2.12 of SJL-11.2.* The rule's part D asks for "the library runner in Broiler.Regex.Tests,
mapping each op to the library (compile and validate, exec at a lastIndex under the flags, the helpers), under the JIT
and through the Native AOT probe". The runner's sources are `Broiler.Regex.Tests/Vectors/*.cs`, which the probe's project
file compiles in (`VectorsMode.cs` is the mode's own file); [`tests/Vectors/README.md`](../../tests/Vectors/README.md)
describes the pinned copy and its pin. The mode reads `dir/regexp.pin`, checks `dir/regexp/` against it (every named
file's length and SHA-256, and no `.vectors` file it does not name) and only then reads the vectors; a problem is
written to standard error after `refused: `, and the mode exits 2 with no report. Otherwise it runs every vector on a
thread of 1 MiB, the adversarial corpus's smallest stack, and writes the report: the pin, the counts by class and
verdict, every op not implemented (the object model's) by name with its count and reason, and one line per vector,
ordered by id, with its class, op, `out`, the library's answer and the verdict (`match`, `difference`,
`not-implemented`, or, for an `impl-defined` vector, `reported` and what the answer meets). No time, path or machine is
in it, so the Native AOT run's report and the JIT run's are compared with `cmp`.

```sh
dotnet probes/Regex.Probe/bin/Release/net10.0/Broiler.Regex.Probe.dll --vectors tests/Vectors --report vectors-jit.txt
probes/Regex.Probe/bin/Release/net10.0/linux-x64/publish/Broiler.Regex.Probe --vectors tests/Vectors --report vectors-aot.txt
cmp vectors-jit.txt vectors-aot.txt
```

## test262, the library job (`--test262`)

*Added 2026-11-15, at task 2.10 of SJL-11.2.* The rule's check B-2 asks for "this repository's runner over (i) every
file under the two literal directories whose regular-expression literals the runner's declared grammar extracts - a
negative syntax test's literal refused by the validate entry and by compile, a positive file's literals accepted - (ii)
test/built-ins/RegExp/property-escapes/generated through its structured helpers, every listed code point matching and
every other code point not, and (iii) test/built-ins/RegExp/unicodeSets/generated likewise; a file it cannot read is
listed in test262/library-unreadable.txt with why; under the JIT and through the Native AOT probe, the two reports
byte-identical". The runner's sources are `Broiler.Regex.Tests/Test262Library/*.cs`, which the probe's project file
compiles in (`Test262Mode.cs` is the mode's own file) and `Test262LibraryRunnerTests` tests over sources it writes:
- **The declared grammar** (`JavaScriptTokens.cs`) is population P2's `scan_javascript`
  (`scripts/reference-arms/generate_population.py`, in git at `606751db`) over UTF-16 code units, with two changes its summary states: a
  literal's flags run over backslashes too, so an escape in them is refused by the flag parser, and a backslash before
  a line terminator ends the body with no literal.
- **A literal** is read by `BroilerRegex.Validate` over the flags' text and by `RegexFlagsText.Parse` then
  `BroilerRegex.Compile`, at the nesting limit 512, with no compile budget and no meter; the two must agree. A
  positive file passes when every literal is accepted, a negative one (`negative:` with `phase: parse` and `type:
  SyntaxError`) when a literal is refused.
- **A generated file** is read by `GeneratedReader` as `buildString`, `testPropertyEscapes`,
  `testPropertyOfStrings`, `testExtendedCharacterClass`, `assert(!/.../.test("..."), ...)` and `$DONOTEVALUATE()`
  statements and nothing else, and each call is run as `harness/regExpUtils.js` runs it: `regExp.test` is the offset
  entry from index 0 under no step ceiling and the frame and trail maxima.
- **The unreadable list** names every file the runner cannot judge, with why: a file with no literal the grammar
  extracts (the literals of `eval`'s strings, lexical errors of the literal token), and a negative file whose
  SyntaxError is not a literal's. A listed file is still run, and its reading is reported beside the reason; the run
  fails when a file it cannot judge is not listed, when a listed file passes, and when a listed path is not in the
  populations. *(Added 2026-11-15, after the review of the tail: each entry also gives the reading the runner gives the
  file, `unreadable` or, for `S7.8.5_A2.2_T2.js` alone, `FAIL`, and the run fails when a listed file reads otherwise.
  Before, a listed file was accepted with any reading but a pass.)*

The report holds a line per file in ordinal order of the paths, the list's SHA-256, the policy and the counts, and no
time, absolute path or machine, so the Native AOT run's report and the JIT run's are compared with `cmp`. The mode does
not check the checkout's revision: CI's `test262-library` job checks the commit `ccaac100` and the tree of its `test/`,
`c022917`, before the run. On linux-x64 locally (2026-11-15): 829 files, 203 literal files, 469 property-escape files and
114 set files passing, 43 literal files listed; about 15 seconds under the JIT and 24 under Native AOT, the two reports
one file.

```sh
dotnet probes/Regex.Probe/bin/Release/net10.0/Broiler.Regex.Probe.dll --test262 <test262> --unreadable test262/library-unreadable.txt --report test262-library-jit.txt
probes/Regex.Probe/bin/Release/net10.0/linux-x64/publish/Broiler.Regex.Probe --test262 <test262> --unreadable test262/library-unreadable.txt --report test262-library-aot.txt
cmp test262-library-jit.txt test262-library-aot.txt
```
