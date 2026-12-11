# scRNA-seq · JAX sample layout

A JAX-style single-cell package. Each demultiplexed sample has one processed folder. The reads of each sequenced library, pooled or not, appear once under `source/`.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `scrna-seq` |
| One unit is | One demultiplexed biological sample |
| Unit fields | `unit` |
| Libraries per unit | The sample's library preparation ID. Samples multiplexed on chip each list their shared pool library ID. |
| Example plan | `full`: one sample from one pooled library, paired reads in one lane, with every product of the reference sample folder. `y_policy` is `none` |
| Reference release | JAX scRNA-seq, May 2026 internal release |

## Package layout

Paths are relative to the dataset folder. `{unit}` is filled from each unit in the plan.

| Required path | Count | Scopes |
| --- | --- | --- |
| `metadata/<workbook>` | The DPC workbook named in the plan | full, raw |
| `source/<read file>` | Every read file expanded from `readsets` | full, raw |
| `processed/{unit}/downstream_genefull_velocyto_cellbender/counts.h5ad` | One per unit | full, processed |

Declared `additional_files` must sit directly in one of these directories:

| Directory | Scopes |
| --- | --- |
| `processed` | full, processed |
| `processed/{unit}/downstream_genefull_velocyto_cellbender` | full, processed |
| `processed/{unit}/downstream_genefull_velocyto_cellbender/cellbender` | full, processed |
| `metadata` | full, raw |

These supplement trees accept declared files at any depth:

| Tree | Scopes |
| --- | --- |
| `source/cellranger-logs` | full, raw |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

Declare intentional empty directories in `additional_dirs`. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Products

Paths are relative to `processed/{unit}/downstream_genefull_velocyto_cellbender/` unless they start with `source/`. The reference release's sample folder holds every product listed. Declare the optional ones supplied.

| Product | Format | Contents | Present |
| --- | --- | --- | --- |
| `counts.h5ad` | AnnData (HDF5) | Count matrix | Required |
| `unfiltered_counts.h5ad`, `filtered_counts.h5ad`, `final_counts.h5ad`, `default_singlet_filtered_counts.h5ad` | AnnData (HDF5) | Matrix variants; the dataset README names the cell population of each and the default | Optional |
| `non_empty_barcodes.txt`, `filtered_barcodes_with_scores.txt`, `doublet_barcodes.txt` | Text | Barcode lists | Optional |
| `adaptive_qc_threshold.json` | JSON | QC thresholds | Optional |
| `summary.txt` | Text | Processing summary | Optional |
| `gene_quantile_histogram.html`, `gene_quantile_histogram.png` | HTML, PNG | QC plot | Optional |
| `cellbender/cellbender_counts.log`, `cellbender_counts_report.html`, `cellbender_counts.pdf`, `cellbender_counts_metrics.csv`, `cellbender_counts_cell_barcodes.csv` | Text, HTML, PDF, CSV | CellBender log, report, metrics and cell barcodes | Optional |
| `source/cellranger-logs/<any depth>` | Text | Contributor processing logs | Optional, full and raw scopes |

No product of this assay is a read file, so the [Y-chromosome policy](../../docs/package.md#y-chromosome-policy) changes nothing in this tree. Record each unit's `y_policy` all the same: a read file added later follows it. The example uses `none`.

## Naming and content

- Name each unit with the sample name used in the release, keeping the contributor's spelling and case. The example's `Sample-Day-4` follows the released form.
- The folder name `downstream_genefull_velocyto_cellbender` preserves the recorded processing history. Selecting the template performs no analysis.
- The released sample folder also holds the matrix variants, barcode lists, QC and `cellbender/` outputs listed under Products. Declare each by its released name.
- Document the cell population in each matrix and identify the intended default in the dataset README.
- Contributor processing logs go under `source/cellranger-logs/` in full and raw scopes.

## Raw reads and metadata

- Enter each multiplexed sample as its own unit and reuse its pool library ID. List the pool's reads once in `readsets`. Each physical FASTQ appears once under `source/`.
- Write one readset per library and lane. In the reference release each library has R1 and R2 in two lanes.
- Keep the workbook's case-sensitive filename and the library, run and lane tokens.
- Keep the contributor's pool/barcode-to-sample key with the metadata.
- List index reads only when the contributor supplied them.

## Example

```sh
python3 scripts/layout.py templates/scrna-seq/plan.json
```

```text
DEMO_scRNAseq01/
  metadata/
  metadata/DEMO_scRNAseq01.xlsx
  processed/
  processed/Sample-Day-4/
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/adaptive_qc_threshold.json
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/cellbender_counts.log
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/cellbender_counts.pdf
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/cellbender_counts_cell_barcodes.csv
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/cellbender_counts_metrics.csv
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/cellbender/cellbender_counts_report.html
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/default_singlet_filtered_counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/doublet_barcodes.txt
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/filtered_barcodes_with_scores.txt
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/filtered_counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/final_counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/gene_quantile_histogram.html
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/gene_quantile_histogram.png
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/non_empty_barcodes.txt
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/summary.txt
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/unfiltered_counts.h5ad
  source/
  source/Pool-A_S1_L001_R1_001.fastq.gz
  source/Pool-A_S1_L001_R2_001.fastq.gz
```

## Before handoff

- Every sample in the contributor design has a unit, including any whose payload is still missing.
- The contributor's pool/barcode-to-sample key is kept with the study metadata.
- The dataset README states the cell population of each matrix variant and names the default.

## Not covered

- A completion packet that stores sample folders at its own root. Compare it against its own published paths.
- A different DPC workbook header or raw read-naming grammar needs its own reviewed mapping.

## Evidence

A JAX scRNA-seq dataset in the May 2026 MorPhiC Internal Releases holds `metadata/<dataset>.xlsx`, `source/` and `processed/<sample>/downstream_genefull_velocyto_cellbender/counts.h5ad`. Every workbook FASTQ name matched the release listing. [Evidence summary](../../docs/evidence.md)
