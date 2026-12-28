# The fast-path differential

Compiles every pattern of a drawn population twice, with the program compiler's fast paths and without them, runs every subject through both
programs and compares the answers. It copies no engine. It is not in the solution and CI does not run it; `FastPathDifferentialTests` makes the
same comparison there, over the test suite's populations.

```sh
python3 -I scripts/fast-paths/generate_population.py --out OUT/population
dotnet build tests/FastPaths -c Release
dotnet tests/FastPaths/bin/Release/net10.0/Regex.FastPaths.dll OUT/population/P4.tsv.gz OUT/fast-paths
```

The exit code is 1 where an answer differs. `--reduced` draws fewer patterns, for a quick run. The scripts' tests are
`python3 -m unittest discover -s scripts/fast-paths/tests`.

**The reference arms** that stood beside it, copies of both engines' old regular expressions, retired on 2026-12-27 with their scripts. They are in
git at `606751db`, under `tests/ReferenceArms/` and `scripts/reference-arms/`; bundle [`sjl-11-001`](../../docs/evidence/sjl-11-001/README.md) holds what
they found.
