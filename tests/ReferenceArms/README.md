# The fast-path differential

**The reference arms that were here retired on 2026-12-27**, at milestone SJL-16 of the shared JavaScript libraries programme: the copies of
Broiler.VM's matcher (`V/`) and of Broiler.JS's translator (`J/`), the arm that ran this library beside them (`S/`), and the scripts `run.sh`
and `controls.py`. They are in git at `606751db`, with the page that describes them. Bundle
[`sjl-11-001`](../../docs/evidence/sjl-11-001/README.md) holds what they found; its `run-reference-arms.sh` needs that commit.

| What is left | What it is |
|---|---|
| `FastPaths/` | Compiles every pattern of population P4 with the program compiler's fast paths and without, and compares the answers. It copies no engine |
| `Common/` | The harness it links, and its limits |
| `stops.tsv` | The cases a limit of time stopped, which `scripts/reference-arms/stops.py` reads |

```sh
dotnet build tests/ReferenceArms/FastPaths -c Release
dotnet tests/ReferenceArms/FastPaths/bin/Release/net10.0/Regex.ReferenceArms.FastPaths.dll OUT/population/P4.tsv.gz OUT/fast-paths
```

[`scripts/reference-arms/generate_population.py`](../../scripts/reference-arms/README.md) writes the population.
