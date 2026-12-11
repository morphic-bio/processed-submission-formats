# Bulk RNA-seq · JAX Counts and Tables layout

A JAX-style bulk RNA-seq package. Per-library or lane-level quantification sits under case-sensitive `processed/Counts/`, and dataset-wide matrices under `processed/Tables/`.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `bulk-rna-seq` |
| One unit is | One quantification unit: a library or lane-level input, named by its input-derived stem |
| Unit fields | `unit` |
| Libraries per unit | The library preparation ID whose reads were quantified |
| Example plan | `full`: one library with paired reads in one lane, every table of the reference release and its trimming QC. `y_policy` is `removed` |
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

## Products

| Product | Format | Contents | Present |
| --- | --- | --- | --- |
| `processed/Counts/{unit}/quant.sf` | TSV | Transcript quantification | Required |
| `processed/Counts/{unit}/quant.genes.sf` | TSV | Gene quantification | Required |
| `processed/Tables/genesRawCounts.csv` | CSV | Gene raw counts, all units | Required, one per package |
| `processed/Tables/genesCounts.csv`, `genesTPM.csv`, `txRawCounts.csv`, `txCounts.csv`, `txTPM.csv`, `featureCounts.csv`, `stats.csv` | CSV | Gene and transcript counts and TPM, feature counts and statistics, all units | Optional |
| `processed/trimmed/<input>.trim_qc.html`, `<input>.trim_qc.json` | HTML, JSON | Trimming QC for each input | Optional |
| `processed/alignedfiles/{unit}/Aligned.sortedByCoord.out_noY.bam`, `Aligned.sortedByCoord.out_noY.bam.bai` | BAM, BAI | Coordinate-sorted alignments without Y-chromosome reads | `y_policy` `removed` only. Seen in a submission, not in the reference release |
| `processed/filtered/{unit}/{unit}_noY_mate1.fastq.gz`, `{unit}_noY_mate2.fastq.gz` | Gzipped FASTQ | Reads without Y-chromosome reads | `y_policy` `removed` only. Seen in a submission, not in the reference release |
| `processed/alignedfiles/{unit}/Aligned.sortedByCoord.out.bam`, `Aligned.sortedByCoord.out.bam.bai` | BAM, BAI | Coordinate-sorted alignments of all reads | `y_policy` `none` only. Seen in a submission, not in the reference release |

The reference release comes from a KOLF-derived line, so its units are `removed`, like the example's. It holds no read files: its quantification and tables were made from all reads, as the cell-line audit recorded. The submissions held their BAM and FASTQ files in each unit's folder. In a package, put alignments under `processed/alignedfiles/{unit}/` and filtered reads under `processed/filtered/{unit}/`. [Y-chromosome policy](../../docs/package.md#y-chromosome-policy)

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
  processed/Tables/featureCounts.csv
  processed/Tables/genesCounts.csv
  processed/Tables/genesRawCounts.csv
  processed/Tables/genesTPM.csv
  processed/Tables/stats.csv
  processed/Tables/txCounts.csv
  processed/Tables/txRawCounts.csv
  processed/Tables/txTPM.csv
  processed/trimmed/
  processed/trimmed/LibA_S1_L001.trim_qc.html
  processed/trimmed/LibA_S1_L001.trim_qc.json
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

A JAX bulk RNA-seq dataset in the November 2026 MorPhiC Internal Releases holds `metadata/<dataset>.xlsx`, `processed/{Counts,Tables,trimmed}/` and a top-level `filtered/` observed empty. A quantification unit contains `quant.genes.sf` and `quant.sf`. `Tables/` holds separate gene and transcript raw counts, counts and TPM matrices. An MSK bulk RNA-seq release provides a full raw and source counterpart. Our processing submission of the reference dataset, from a KOLF-derived line, held `Aligned.sortedByCoord.out_noY.bam` with its index and `_noY_mate1` and `_noY_mate2` FASTQs in each unit folder. A submission of another JAX bulk dataset, from a line without Y removal, held the unsplit BAM and index. Neither dataset's release includes these files. [Evidence summary](../../docs/evidence.md)
