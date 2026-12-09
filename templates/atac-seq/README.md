# ATAC-seq · NW bulk replicate layout

An NW-style processed ATAC-seq revision. Replicate folders are grouped by target and time point, and each holds sample-prefixed fragments, peaks and tracks.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `atac-seq` |
| One unit is | One assay replicate |
| Unit fields | `unit`, `target`, `timepoint` |
| Libraries per unit | The replicate's library preparation ID |
| Example plan | `processed`: one replicate, with a base release locator |
| Reference release | NW ATAC-seq, May 2026 internal release, processed v3 packet |

## Package layout

Paths are relative to the dataset folder. `{target}`, `{timepoint}` and `{unit}` are filled from each unit in the plan.

| Required path | Count | Scopes |
| --- | --- | --- |
| `metadata/<workbook>` | The DPC workbook named in the plan | full, raw |
| `source/<read file>` | Every read file expanded from `readsets` | full, raw |
| `processed/{target}/{timepoint}/{unit}/{unit}.fragments.bed` | One per unit | full, processed |
| `processed/{target}/{timepoint}/{unit}/{unit}.peaks.narrowPeak` | One per unit | full, processed |

Declared `additional_files` must sit directly in one of these directories:

| Directory | Scopes |
| --- | --- |
| `processed` | full, processed |
| `processed/{target}/{timepoint}/{unit}` | full, processed |
| `metadata` | full, raw |

These supplement trees accept declared files at any depth:

| Tree | Scopes |
| --- | --- |
| `processed/metadata_processing` | full, processed |
| `processed/scripts` | full, processed |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

Files directly in `processed/{target}/` or `processed/{target}/{timepoint}/` fail. Declare intentional empty directories in `additional_dirs`. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Naming and content

- Supply target, time point and unit exactly as curated. The example's `processed/TargetA/6h/ATAC-TargetA-6h-1/` follows the released form. The unit stem is repeated in each filename.
- Preserve replicate identities and existing control or unknown categories from the contributor map.
- Declare any supplied `.peaks.summits.bed`, `_unstranded.bw`, summaries, QC and processing manifests. Processing metadata goes under `processed/metadata_processing/` and scripts under `processed/scripts/`.
- Record the reference build, track units, peak caller and version in the release metadata.
- These names describe the exemplar's outputs. A project that delivers a different set needs an evidenced variant.

## Raw reads and metadata

- The example is a processed revision. `workbook` and `readsets` are empty, and `base_release` names the base packet by accession, dataset ID, or collection UUID and path. In the reference dataset, an earlier v2 packet holds the workbook.
- The historical NW derived-results handoff moved the large BAM/BAI files and filtered FASTQs separately. Record those collection paths and receipts when they are part of the delivery. A derived-results tree verifies only its own scope.

## Example

```sh
python3 scripts/layout.py templates/atac-seq/plan.json
```

```text
DEMO_ATACseq01_DRACC_processed_v2/
  processed/
  processed/TargetA/
  processed/TargetA/6h/
  processed/TargetA/6h/ATAC-TargetA-6h-1/
  processed/TargetA/6h/ATAC-TargetA-6h-1/ATAC-TargetA-6h-1.fragments.bed
  processed/TargetA/6h/ATAC-TargetA-6h-1/ATAC-TargetA-6h-1.peaks.narrowPeak
  processed/TargetA/6h/ATAC-TargetA-6h-1/ATAC-TargetA-6h-1_unstranded.bw
```

## Before handoff

- Every replicate in the contributor map has a unit with its target and time point, controls included.
- Each separate large-file leg has its own receipt, or the delivery record states that it is out of scope.
- The release metadata records the reference build, track units, peak caller and version.

## Not covered

- BAM/BAI and filtered FASTQ legs outside the derived-results tree.
- An output set that differs from the exemplar's.

## Evidence

An NW ATAC-seq processed v3 packet in the May 2026 MorPhiC Internal Releases holds `processed/<target>/<timepoint>/<replicate>/` with sample-prefixed fragments, peaks, summits, summary and bigWig. [Evidence summary](../../docs/evidence.md)
