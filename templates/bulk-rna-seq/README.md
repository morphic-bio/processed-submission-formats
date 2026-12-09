# Bulk RNA-seq · JAX Counts and Tables layout

A JAX-style bulk RNA-seq package. Per-library or lane-level quantification sits under case-sensitive `processed/Counts/`, and dataset-wide matrices under `processed/Tables/`.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `bulk-rna-seq` |
| One unit is | One quantification unit: a library or lane-level input, named by its input-derived stem |
| Unit fields | `unit` |
| Libraries per unit | The library preparation ID whose reads were quantified |
| Example plan | `full`: one library with paired reads in one lane |
| Reference release | JAX bulk RNA-seq, November 2026 internal release |

## Package layout

Paths are relative to the dataset folder. `{unit}` is filled from each unit in the plan.

| Required path | Count | Scopes |
| --- | --- | --- |
| `metadata/<workbook>` | The DPC workbook named in the plan | full, raw |
| `source/<read file>` | Every read file expanded from `readsets` | full, raw |
| `processed/Counts/{unit}/quant.sf` | One per unit | full, processed |
| `processed/Counts/{unit}/quant.genes.sf` | One per unit | full, processed |
| `processed/Tables/genesRawCounts.csv` | One per package | full, processed |

Declared `additional_files` must sit directly in one of these directories:

| Directory | Scopes |
| --- | --- |
| `processed/Counts/{unit}` | full, processed |
| `processed/alignedfiles/{unit}` | full, processed |
| `processed/filtered/{unit}` | full, processed |
| `filtered/{unit}` | full, processed |
| `processed/Tables` | full, processed |
| `processed/trimmed` | full, processed |
| `processed/alignedfiles` | full, processed |
| `processed/filtered` | full, processed |
| `filtered` | full, processed |
| `metadata` | full, raw |

This supplement tree accepts declared files at any depth:

| Tree | Scopes |
| --- | --- |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

The reference release has a top-level `filtered/` observed empty. Declare it in `additional_dirs` when the delivery has it. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Naming and content

- `Counts/` and `Tables/` are capitalized. The checker rejects `processed/counts/`.
- Each unit keeps the full input-derived stem through `_R1_001_val`, for example `LibA_S1_L001_R1_001_val`. Keep the biological sample-to-library map separately from these technical names.
- Declare each additional matrix prepared, for example `genesCounts.csv`, `genesTPM.csv`, `txRawCounts.csv`, `txTPM.csv` and `stats.csv`. Preserve the spelling.
- Document integer versus estimated counts, TPM, strandedness and the input read population. Retain the supplied reference and quantifier versions.
- Trimming QC goes under `processed/trimmed/`. Aligned and filtered products go under their unit directories only for variants that contain them. Filtered reads and count matrices may represent different read populations.

## Raw reads and metadata

- Preserve the library IDs and the complete raw basename. The example uses `LibA_S1_L001_{read}_001.fastq.gz`.
- Keep filtered reads out of `source/`. The checker rejects FASTQs declared as additional files under `metadata/` or `source/`.
- The workbook name is normally `<dataset>.xlsx`. An existing name that differs remains valid as received.

## Example

```sh
python3 scripts/layout.py templates/bulk-rna-seq/plan.json
```

```text
DEMO_RNAseq01/
  metadata/
  metadata/DEMO_RNAseq01.xlsx
  processed/
  processed/Counts/
  processed/Counts/LibA_S1_L001_R1_001_val/
  processed/Counts/LibA_S1_L001_R1_001_val/quant.genes.sf
  processed/Counts/LibA_S1_L001_R1_001_val/quant.sf
  processed/Tables/
  processed/Tables/genesRawCounts.csv
  processed/Tables/genesTPM.csv
  source/
  source/LibA_S1_L001_R1_001.fastq.gz
  source/LibA_S1_L001_R2_001.fastq.gz
```

## Before handoff

- Every library or lane-level input in the design has a quantification unit.
- The dataset README states the count type, strandedness and read population of each matrix in `Tables/`.
- The biological sample-to-library map is kept with the study metadata.
- If the processing handoff used another layout, a rename map links its paths to `Counts/` and `Tables/`.

## Not covered

- An earlier processing handoff used `samples/` and `summary/`. A later rename map and the released `Counts/` and `Tables/` layout resolve those paths. This template does not generate the historical layout.

## Evidence

A JAX bulk RNA-seq dataset in the November 2026 MorPhiC Internal Releases holds `metadata/<dataset>.xlsx`, `processed/{Counts,Tables,trimmed}/` and a top-level `filtered/` observed empty. A quantification unit contains `quant.genes.sf` and `quant.sf`. `Tables/` holds separate gene and transcript raw counts, counts and TPM matrices. An MSK bulk RNA-seq release provides a full raw and source counterpart. [Evidence summary](../../docs/evidence.md)
