# scRNA-seq · JAX sample layout

A JAX-style single-cell package. Each demultiplexed sample has one processed folder. The reads of each sequenced library, pooled or not, appear once under `source/`.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `scrna-seq` |
| One unit is | One demultiplexed biological sample |
| Unit fields | `unit` |
| Libraries per unit | The sample's library preparation ID. Samples multiplexed on chip each list their shared pool library ID. |
| Example plan | `full`: one sample from one pooled library, paired reads in one lane |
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

## Naming and content

- Name each unit with the sample name used in the release, keeping the contributor's spelling and case. The example's `Sample-Day-4` follows the released form.
- The folder name `downstream_genefull_velocyto_cellbender` preserves the recorded processing history. Selecting the template performs no analysis.
- The released sample folder also holds filtered and unfiltered matrix variants, barcode lists, QC and a `cellbender/` directory. Declare each by its released name.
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
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/filtered_counts.h5ad
  processed/Sample-Day-4/downstream_genefull_velocyto_cellbender/summary.txt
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
