# OpMig replication archive

This archive accompanies SPML_HK_0104 and contains the results for 39 repositories and three migration methods. The authors used a shared Hygon Z100L (gfx906) HIP compilation environment for the repository experiments. Individual job logs vary in how much compiler-version information they retain.

**Table 2 numbering.** Original experiment 09 (`edo01/NMCH`) was excluded before the analysis. Table 2 uses the paper IDs assigned to the 39 included repositories. Its row 9 is original experiment 10, `themathgeek13/N-Body-Simulations-CUDA`.

**Look up a build.** Open the [repository toolchain workbook](Table_S1_Repository_Toolchains.xlsx) or [browse Table S1](Supplementary_Table_S1.md). In the workbook, select a repository name to see its three method records, compiler-version evidence and linked Build / GPU Smoke results.

| Evidence | File |
|---|---|
| Source URLs, full historical commit SHAs and results | [Supplementary Table S1](Supplementary_Table_S1.md) |
| Original and selected Build and GPU Smoke outcomes | [117 method records](per_method_results_117.csv) |
| Toolchains by batch, repository and method | [Mapping](toolchain_by_batch.csv) and [interpretation](BATCH_EVIDENCE.md) |
| Build commands, job receipts and compiler evidence | [Toolchain manifest](toolchain_manifest.csv) and [case records](evidence/cases/) |
| October and November reconciliation | [Harness changes](evidence/continuation/SPH_CUDA_HARNESS_CHANGE.csv) |
| Candidate tokens, ablations, numerical agreement and CASS-Bench | [Supplementary ledgers](evidence/supplement/) |

Download the ZIP and accompanying SHA-256 checksum from the [fixed release](https://github.com/y52guo/OpMig-SPML-Artifact/releases/tag/spml-hk-0104-evidence-v2). After extraction, run the following commands with Python 3.11 or later from the archive root.

```sh
python verify_results.py --archive ../OpMig-SPML-Artifact.zip
python verify_supplement.py
```

The first command checks ZIP member hashes, historical receipts, the main outcome and paired-test tables, the repair cohort and compiler evidence coverage. The second recalculates Tables 5–9, including the large-repository token reduction. Table 2 shows 14 illustrative cases. The denominator for the main comparisons is 39. In Table 7 both repair arms retain an interrupted case in the six allocated repositories.

The two November 2 harness reevaluations used frozen candidates. SPH-CUDA changed from a build failure to a GPU Smoke pass for all three methods. The outcome of gpu_finite_element remained a build failure for all three. No migration or model repair was performed for those reevaluations. All source repositories remain under their upstream licenses.
