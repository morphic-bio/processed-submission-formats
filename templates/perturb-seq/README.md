# Perturb-seq · MSK sample and feature layout

An MSK-style Perturb-seq package. Each pool has one processed folder holding its expression matrix and a feature matrix per captured feature class. The reads of every capture library appear under `source/`.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `perturb-seq` |
| One unit is | One processed pool |
| Unit fields | `unit` |
| Libraries per unit | Every capture library of the pool, each with its own contributor library ID: expression, guide capture and, when supplied, lineage capture |
| Example plan | `full`: one pool with expression, guide and lineage libraries, paired reads in one lane each, and every product of the reference pool folder. `y_policy` is `none` |
| Reference release | MSK Perturb-seq, May 2026 internal release |

## Package layout

Paths are relative to the dataset folder. `{unit}` is filled from each unit in the plan.

| Required path | Count | Scopes |
| --- | --- | --- |
| `metadata/<workbook>` | The DPC workbook named in the plan | full, raw |
| `source/<read file>` | Every read file expanded from `readsets` | full, raw |
| `processed/{unit}/counts.h5ad` | One per unit | full, processed |
| `processed/{unit}/features/gene/features.h5ad` | One per unit | full, processed |

Declared `additional_files` must sit directly in one of these directories:

| Directory | Scopes |
| --- | --- |
| `processed` | full, processed |
| `processed/{unit}` | full, processed |
| `processed/{unit}/features/gene` | full, processed |
| `processed/{unit}/features/larry` | full, processed |
| `processed/{unit}/QC/counts` | full, processed |
| `metadata` | full, raw |

These supplement trees accept declared files at any depth:

| Tree | Scopes |
| --- | --- |
| `processed/documentation` | full, processed |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

A file directly in `processed/{unit}/QC/` fails; QC files go in `QC/counts/`. Declare intentional empty directories in `additional_dirs`. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Products

Paths are relative to `processed/{unit}/`. The reference release's pool folder holds every product listed.

| Product | Format | Contents | Present |
| --- | --- | --- | --- |
| `counts.h5ad` | AnnData (HDF5) | Expression count matrix | Required |
| `features/gene/features.h5ad` | AnnData (HDF5) | Feature matrix of the `gene` feature class | Required |
| `features/larry/features.h5ad` | AnnData (HDF5) | Lineage feature matrix | Pools with a lineage library |
| `QC/counts/gene_quantile_histogram.html`, `QC/counts/gene_quantile_histogram.png` | HTML, PNG | QC plot of the count matrix | Optional |

No product of this assay is a read file, so the [Y-chromosome policy](../../docs/package.md#y-chromosome-policy) changes nothing in this tree. Record each unit's `y_policy` all the same. The example uses `none`.

## Naming and content

- Name each unit with the pool name used in the release.
- Keep the observed feature-class folder names: `features/gene/` and, where a lineage library was supplied, `features/larry/features.h5ad`.
- Record what each feature matrix and assignment contains, which guide reference was used and which cells each output covers.
- Add each agreed QC, lineage, assignment or reference file under its supported parent.

## Raw reads and metadata

- List every capture library of the pool in the unit and give each its own readsets. The reference release source holds mRNA, POLY and LARRY libraries with index reads.
- Declare the index reads actually supplied. The synthetic example has none.
- Keep the metadata mapping between pool, library type and input file. A flowcell folder name alone can mislead for guide libraries.
- Add a lineage library only when the contributor supplied one.

## Example

```sh
python3 scripts/layout.py templates/perturb-seq/plan.json
```

```text
DEMO_Perturbseq01/
  metadata/
  metadata/DEMO_Perturbseq01.xlsx
  processed/
  processed/Pool_DE/
  processed/Pool_DE/QC/
  processed/Pool_DE/QC/counts/
  processed/Pool_DE/QC/counts/gene_quantile_histogram.html
  processed/Pool_DE/QC/counts/gene_quantile_histogram.png
  processed/Pool_DE/counts.h5ad
  processed/Pool_DE/features/
  processed/Pool_DE/features/gene/
  processed/Pool_DE/features/gene/features.h5ad
  processed/Pool_DE/features/larry/
  processed/Pool_DE/features/larry/features.h5ad
  source/
  source/Pool_DE_LARRY_S3_L001_R1_001.fastq.gz
  source/Pool_DE_LARRY_S3_L001_R2_001.fastq.gz
  source/Pool_DE_POLY_S2_L001_R1_001.fastq.gz
  source/Pool_DE_POLY_S2_L001_R2_001.fastq.gz
  source/Pool_DE_mRNA_S1_L001_R1_001.fastq.gz
  source/Pool_DE_mRNA_S1_L001_R2_001.fastq.gz
```

## Before handoff

- Every pool in the design has a unit, and each unit lists every capture library that contributed to it.
- Lineage products are declared only for pools with a lineage library.
- The dataset README states the guide reference, the contents of each feature matrix and assignment, and the cells each output covers.

## Not covered

- A UCSF Perturb-seq revision uses `processed/{alignments,counts_h5ad}/`. Its broker-facing raw names include sample, assay, library, sample index, flowcell, true lane and read. The historical UCSF rename map and checksums identify the final basenames. Distinguish ordinary guide reads from chromosome-filtered expression reads when reviewing those packets.
- A packet whose name starts with `WITHDRAWN_` carries an explicit withdrawal label. Treat corrections and withdrawals by their own scope.

## Evidence

An MSK Perturb-seq dataset in the May 2026 MorPhiC Internal Releases holds `metadata/<dataset>.xlsx`, source reads for mRNA, POLY and LARRY libraries with index reads, and `processed/<pool>/` with `counts.h5ad`, `QC/counts/` and `features/{gene,larry}/`. A June revision of another MSK screen confirms the pool-first feature layout. [Evidence summary](../../docs/evidence.md)
