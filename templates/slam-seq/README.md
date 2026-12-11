# SLAM-seq · NW sample and time-course layout

An NW-style processed SLAM-seq revision. Each sample, time point and replicate has one folder holding sample-prefixed quantification, QC, logs and run records.

## At a glance

| Item | Value |
| --- | --- |
| Plan `assay` | `slam-seq` |
| One unit is | One sample, time point and replicate |
| Unit fields | `unit` |
| Libraries per unit | The unit's library preparation ID |
| Example plan | `processed`: one unit with a base release locator and every product of the reference unit folder that this template accepts. `y_policy` is `removed` |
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
| `processed/{unit}/run/y_separated` | full, processed; units whose `y_policy` is `removed` |
| `analysis_DifferentialGeneExpression_DRACC` | full, processed |

Declare intentional empty directories in `additional_dirs`. Any other file or directory fails the check. [Plan fields](../../docs/package.md#fill-the-plan)

## Products

Paths are relative to `processed/{unit}/`. The reference release's unit folder holds every product listed, with the exceptions noted under Not covered.

| Product | Format | Contents | Present |
| --- | --- | --- | --- |
| `counts/{unit}.SlamQuant.out` | Text table | SLAM quantification | Required |
| `counts/{unit}.SlamQuant.out.transitions.tsv`, `{unit}.SlamQuant.out.mismatches.tsv`, `{unit}.SlamQuant.out.mismatchdetails.tsv` | TSV | Transition and mismatch tables | Optional |
| `counts/{unit}.SlamQuant.out.top_mismatches`, `{unit}.SlamQuant.out.diagnostics` | Text | Mismatch summary and diagnostics | Optional |
| `counts/{unit}.SlamQuant.cB.tsv` | TSV | Quantification table in `cB` form | Optional |
| `qc/{unit}.slam_qc.json`, `qc/{unit}.slam_qc.html` | JSON, HTML | QC report | Optional |
| `logs/star.stdout.log`, `star.stderr.log`, `star.time.log` | Text | Aligner output, errors and timing | Optional |
| `RUN_COMMAND.sh` | Shell script | Command that produced the unit | Optional |
| `run/star_Log.final.out`, `star_Log.out`, `star_Log.progress.out` | Text | Aligner logs | Optional |
| `run/star_SJ.out.tab` | TSV | Splice junctions | Optional |
| `run/star_quant.sf`, `star_quant.genes.sf`, `star_quant.genes.tximport.sf` | TSV | Transcript and gene quantification | Optional |
| `run/star_SlamQuant.grandslam.tsv` | TSV | SLAM quantification in GRAND-SLAM form | Optional |
| `run/star_slam_qc.json`, `star_slam_qc.html` | JSON, HTML | QC report from the run | Optional |
| `run/star_Aligned.sortedByCoord.out_noY.bam` | BAM | Coordinate-sorted alignments without Y-chromosome reads | `y_policy` `removed` only |
| `run/y_separated/{unit}_noY_R1_001.fastq.gz`, `{unit}_noY_R2_001.fastq.gz` | Gzipped FASTQ | Reads without Y-chromosome reads | `y_policy` `removed` only |
| `run/star_Aligned.sortedByCoord.out.bam` | BAM | Coordinate-sorted alignments of all reads | `y_policy` `none` only |
| `manifests/<file>` | Text | Unit manifests that the dataset README describes. Transfer batch files are refused | Optional |

Under the [Y-chromosome policy](../../docs/package.md#y-chromosome-policy), the tree `processed/{unit}/run/y_separated` accepts declared files only for a unit whose `y_policy` is `removed`, and only `noY` reads. The example uses `removed`.

## Naming and content

- Reuse the recorded stem for the unit directory and the output basename, including the sequencing sample index when present. The example's `TargetA-0h-1_S1` follows the released form.
- Historical releases also use underscores, lowercase stems and `no4su` control names. Preserve them in the plan.
- Declare the companion transition and mismatch tables, QC reports, logs and run outputs actually supplied. The example declares each product listed under Products for a unit whose `y_policy` is `removed`.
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
  processed/TargetA-0h-1_S1/RUN_COMMAND.sh
  processed/TargetA-0h-1_S1/counts/
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.cB.tsv
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.diagnostics
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.mismatchdetails.tsv
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.mismatches.tsv
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.top_mismatches
  processed/TargetA-0h-1_S1/counts/TargetA-0h-1_S1.SlamQuant.out.transitions.tsv
  processed/TargetA-0h-1_S1/logs/
  processed/TargetA-0h-1_S1/logs/star.stderr.log
  processed/TargetA-0h-1_S1/logs/star.stdout.log
  processed/TargetA-0h-1_S1/logs/star.time.log
  processed/TargetA-0h-1_S1/qc/
  processed/TargetA-0h-1_S1/qc/TargetA-0h-1_S1.slam_qc.html
  processed/TargetA-0h-1_S1/qc/TargetA-0h-1_S1.slam_qc.json
  processed/TargetA-0h-1_S1/run/
  processed/TargetA-0h-1_S1/run/star_Aligned.sortedByCoord.out_noY.bam
  processed/TargetA-0h-1_S1/run/star_Log.final.out
  processed/TargetA-0h-1_S1/run/star_Log.out
  processed/TargetA-0h-1_S1/run/star_Log.progress.out
  processed/TargetA-0h-1_S1/run/star_SJ.out.tab
  processed/TargetA-0h-1_S1/run/star_SlamQuant.grandslam.tsv
  processed/TargetA-0h-1_S1/run/star_quant.genes.sf
  processed/TargetA-0h-1_S1/run/star_quant.genes.tximport.sf
  processed/TargetA-0h-1_S1/run/star_quant.sf
  processed/TargetA-0h-1_S1/run/star_slam_qc.html
  processed/TargetA-0h-1_S1/run/star_slam_qc.json
  processed/TargetA-0h-1_S1/run/y_separated/
  processed/TargetA-0h-1_S1/run/y_separated/TargetA-0h-1_S1_noY_R1_001.fastq.gz
  processed/TargetA-0h-1_S1/run/y_separated/TargetA-0h-1_S1_noY_R2_001.fastq.gz
```

## Before handoff

- Every sample, time point and replicate in the design has a unit, controls included, with its recorded stem unchanged.
- The metadata records the labeling or control condition, time value and unit, replicate and library ID of each unit.
- A differential-expression supplement, if included, names its parent release.

## Not covered

- An earlier base release of the reference dataset has a different layout.
- An older NW SLAM workbook header needs its own reviewed mapping before the workbook check can read it.
- Each unit folder of the reference release also holds the unsplit `run/star_Aligned.sortedByCoord.out.bam` beside the `noY` BAM, `run/star_Aligned.sortedByCoord.out_Y.bam`, `run/y_separated/{unit}_Y_R1_001.fastq.gz` and `_Y_R2_001.fastq.gz`, and `manifests/globus_batch.tsv`. New packages follow the [Y-chromosome policy](../../docs/package.md#y-chromosome-policy) and keep transfer records in the run record, and the checker refuses these files under either `y_policy`.

## Evidence

An NW SLAM-seq processed v2 packet in the May 2026 MorPhiC Internal Releases holds `processed/<unit>/{counts,qc,logs,manifests,run}/` with sample-prefixed `.SlamQuant.out`, transition and mismatch tables and QC JSON and HTML. `run/` holds the aligner logs and quantification, the unsplit, `_Y` and `_noY` BAMs, and `y_separated/` with `_Y_` and `_noY_` read pairs. The remote postcheck compared all seven filenames and byte sizes in one counts directory against the local production directory. [Evidence summary](../../docs/evidence.md)
