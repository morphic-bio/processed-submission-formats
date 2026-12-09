# SLAM-seq · NW sample and time-course layout

An NW-style processed SLAM-seq revision. Each sample, time point and replicate has one folder holding sample-prefixed quantification, QC, logs and run records.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `slam-seq` |
| One unit is | One sample, time point and replicate |
| Unit fields | `unit` |
| Libraries per unit | The unit's library preparation ID |
| Example plan | `processed`: one unit, with a base release locator |
| Reference release | NW SLAM-seq, May 2026 internal release, processed v2 packet |

## Package layout

Paths are relative to the dataset folder. `{unit}` is filled from each unit in the plan.

| Required path | Count | Scopes |
| --- | --- | --- |
| `metadata/<workbook>` | The DPC workbook named in the plan | full, raw |
| `source/<read file>` | Every read file expanded from `readsets` | full, raw |
| `processed/{unit}/counts/{unit}.SlamQuant.out` | One per unit | full, processed |

Declared `additional_files` must sit directly in one of these directories:

| Directory | Scopes |
| --- | --- |
| `processed` | full, processed |
| `processed/{unit}` | full, processed |
| `processed/{unit}/counts` | full, processed |
| `processed/{unit}/qc` | full, processed |
| `processed/{unit}/logs` | full, processed |
| `processed/{unit}/manifests` | full, processed |
| `processed/{unit}/run` | full, processed |
| `metadata` | full, raw |

These supplement trees accept declared files at any depth:

| Tree | Scopes |
| --- | --- |
| `processed/{unit}/run/y_separated` | full, processed |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

Declare intentional empty directories in `additional_dirs`. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Naming and content

- Reuse the recorded stem for the unit directory and the output basename, including the sequencing sample index when present. The example's `TargetA-0h-1_S1` follows the released form.
- Historical releases also use underscores, lowercase stems and `no4su` control names. Preserve them in the plan.
- Declare the companion transition and mismatch tables, QC reports, logs and run records actually supplied. The example declares `<unit>.SlamQuant.out.transitions.tsv` and `qc/<unit>.slam_qc.json`. `qc/<unit>.slam_qc.html` is another observed product.
- Record which quantification and control comparisons the release contains.
- The differential-expression supplement sits in `analysis_DifferentialGeneExpression_DRACC/`, a sibling of `processed/`. Preserve its identity and parent release.

## Raw reads and metadata

- A processed update can refer to existing source metadata through `base_release`. `workbook` and `readsets` are then empty.
- For a raw or full submission, check the actual single or paired layout, and the workbook's raw read filename and library ID for each file. Historical SLAM filenames can omit the lane token.
- Record the labeling or control condition, time value and unit, replicate and library ID in the metadata.
- Older NW SLAM workbooks use a different header. Check the actual data rows before relying on the workbook check.

## Example

```sh
python3 scripts/layout.py templates/slam-seq/plan.json
```

```text
DEMO_SLAMseq01_DRACC_processed_v2/
  processed/
  processed/TargetA-0h-1_S1/
  processed/TargetA-0h-1_S1/counts/
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.transitions.tsv
  processed/TargetA-0h-1_S1/qc/
  processed/TargetA-0h-1_S1/qc/TargetA-0h-1_S1.slam_qc.json
```

## Before handoff

- Every sample, time point and replicate in the design has a unit, controls included, with its recorded stem unchanged.
- The metadata records the labeling or control condition, time value and unit, replicate and library ID of each unit.
- A differential-expression supplement, if included, names its parent release.

## Not covered

- An earlier base release of the reference dataset has a different layout.
- An older NW SLAM workbook header needs its own reviewed mapping before the workbook check can read it.

## Evidence

An NW SLAM-seq processed v2 packet in the May 2026 MorPhiC Internal Releases holds `processed/<unit>/{counts,qc,logs,manifests,run}/` with sample-prefixed `.SlamQuant.out`, a transitions table and QC JSON and HTML. The remote postcheck compared all seven filenames and byte sizes in one counts directory against the local production directory. [Evidence summary](../../docs/evidence.md)
