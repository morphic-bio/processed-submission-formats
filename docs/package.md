# Naming and package rules

## Select the dataset and scope

Use the assigned, case-sensitive dataset folder name for the root. Copy an existing identifier as recorded, including tokens such as `RNAseq`, `scRNAseq`, `Perturbseq` or `_DRACC_processed_v2`, and historical identifiers that do not follow the common pattern. A monthly `MorPhiC_Release_<Month>_<Year>/` folder belongs to the release collection. Use the negotiated landing parent when preparing a submission. Keep its collection UUID and absolute path in the delivery record.

| Plan scope | Contents checked | Example |
| --- | --- | --- |
| `full` | DPC workbook under `metadata/`, declared raw FASTQs under `source/`, assay outputs under `processed/` | The JAX scRNA-seq and MSK Perturb-seq templates |
| `raw` | DPC workbook and exactly the declared raw reads | A raw-only handoff for a registered dataset |
| `processed` | Assay outputs, optional named supplements and a base dataset/release locator in the plan | The NW ATAC-seq and SLAM-seq templates |

These are local package scopes. DRACC registration uses its own dataset types, parent IDs and upload area. Record the assigned identifiers in study provenance. Keep filtered reads distinct from source reads, identify which files may be delivered, and state the read population used to generate each matrix. Historical releases include analysis-only overlays and differently rooted completion packets. Use their published paths when maintaining those releases. Each included template covers the variant described on its assay page. [Examples and exceptions](evidence.md) · [DRACC upload guide](https://github.com/morphic-bio/morphic-documentation/wiki/How-to-upload-data-through-Globus)

## Fill the plan

| Field | How it maps to the package |
| --- | --- |
| `assay` | Identifies the version-controlled `templates/<assay>/layout.json`. |
| `dataset` | Exact package basename. Avoid spaces in new delivery names. Names in these profiles begin with an ASCII letter or digit and may then include letters, digits, hyphen, underscore or period. Preserve case. |
| `scope`, `base_release` | For a derived packet, record the stable base accession, assigned dataset ID or collection UUID and path. For full and raw packages use an empty base field. |
| `units` | One entry per expected processed folder, including units whose payload is still missing. Use the sample/pool, quantification unit, or assay replicate indicated on the assay page. Record ATAC target and time point separately to generate its parent directories. |
| `units[].y_policy` | `removed` or `none`, from the run's cell-line audit: `removed` for a KOLF-derived line, `none` for any other. It decides which Y-chromosome products the unit may carry. [Y-chromosome policy](#y-chromosome-policy) |
| `units[].libraries` | Exact contributor library preparation IDs. Multiple units may refer to one multiplexed library, and one unit may refer to multiple capture libraries. The complete unit list comes from the study design. |
| `workbook` | Exact received XLSX basename in `metadata/`. The common convention is `<dataset>.xlsx`. An existing name that differs remains valid as received. Leave empty for a processed-only packet. |
| `readsets` | One group per library, run/flowcell, lane and chunk with a common filename stem. Give the library ID, `single` or `paired`, the explicit index reads (e.g. `["I1","I2"]`), and a filename pattern with one `{read}` token. Use an empty list for a processed-only packet. |
| `additional_files` | Exact case-sensitive paths for every agreed file beyond the profile’s core products. Declare real QC, tracks, manifests, auxiliary matrices, reports or features in the allowed parents listed in `layout.json`. The listed `supplement_trees` also accept explicitly named descendants, such as JAX contributor logs or NW ATAC processing metadata. Analysis supplements can be declared under `analysis_DifferentialGeneExpression_DRACC/`. Job, staging and transfer records are refused by name: Globus logs and scripts, upload and staging manifests, transfer task files, PID and lock files, nohup logs and completion or skip markers (`COMPLETE`, `*.ok`, `*.done`, `SKIPPED_*`). Keep them in the run record. |
| `additional_dirs` | Intentional directories with no files, e.g. a release’s empty `filtered/`. Parents of all declared files are included automatically. |

Start with the submitted design and expected manifest. Building the expected file list from the staged directory can make a missing sample appear complete. The printed tree is the union of the core files instantiated for **each** listed unit, shared files, raw/metadata where applicable, and the explicitly declared additions. An unlisted file or an extra directory, even an empty one, fails. Extra files can extend known folder families. To support a different primary layout, add an evidenced profile variant. Keep existing packet plans reproducible at their original git commit.

## Y-chromosome policy

Each unit's `y_policy` records whether Y-chromosome reads were removed from its read files. Take it from the run's cell-line audit, which traces each library to its parental line: `removed` for a KOLF-derived line, `none` for any other. A package never carries Y-positive files.

| `y_policy` | Accepted | Refused |
| --- | --- | --- |
| `removed` | Read files whose names carry a `noY` token, such as `Aligned.sortedByCoord.out_noY.bam` or `<unit>_noY_R1_001.fastq.gz`, and the Y-removal records and trees the assay page lists | Names carrying a `Y` token, such as `_Y.bam` or `_Y_R1_001.fastq.gz`. Any BAM, CRAM, SAM or FASTQ file, or its index, without `noY` in its name: it holds every read, Y-chromosome reads included |
| `none` | Unsplit read files in the folders the assay page lists | Names carrying a `Y` or `noY` token, and the Y-removal records and trees the assay page lists |

The checker reads names only. A token is delimited by `_`, `.`, `-` or a path separator and is case-sensitive. The unit's own field values are skipped, so a target named `Y` is not a token. A file outside every unit folder is checked against every unit's policy: a `noY` file is accepted when any unit is `removed`, and a read file without `noY` is refused when any unit is `removed`. Keep the read files of a package with mixed policies in unit folders.

The policy governs the read files a package derives: alignments and filtered reads. Count matrices, fragments, peaks and tracks keep their names. The cell-line audit records separately whether each was made from all reads or from Y-removed reads, and the dataset README states it. Raw reads under `source/` are the contributor's reads as submitted; the checker does not apply the policy to them.

## Raw reads and metadata

Preserve the provider-assigned biological and library IDs and the complete accepted raw basename. A common form is `<library/run>_S<n>_L<nnn>_{read}_001.fastq.gz`. The documented UCSF correction includes a flowcell token to distinguish lanes with the same number on different flowcells. Historical SLAM filenames can omit the lane token. Retain the supplied single/paired layout, the lane, chunk and flowcell tokens, and the index reads actually supplied. A flowcell folder name by itself can be misleading for guide libraries. Any authorized renaming needs an old-to-new map and checksums. [Evidence](evidence.md)

Use the current DRACC/DPC workbook revision for the study. The included plans are companion inventories. The precheck reads the DPC workbook’s `Sequence file` and `Library preparation` sheets, recognizes the documented data-start row, and matches each filename, read/index role and library preparation ID to the plan. A pooled library may occupy multiple biological-product rows. A missing filename in a populated row is an error. Keep the workbook’s biological metadata, protocol IDs and ontology terms, and run the current provider metadata validator for the full schema. Record the workbook revision and any curator-approved correction. [DPC workbook linked by the contribution guide (July 2024 revision)](https://github.com/user-attachments/files/16679499/DPC_Metadata_template_v2_JULY2024.xlsx) · [Workbook and protocol instructions](https://github.com/morphic-bio/morphic-documentation/wiki/MorPhiC-Data-Contribution-Guide)

## Before handoff

`scripts/layout.py <plan> --checklist` prints a form with these items, then the assay page's own. Fill it in the study records: tick each item, write the evidence on the `Evidence:` line under it and name the reviewer. `scripts/precheck.py` refuses the package, before hashing anything, until every item is ticked with evidence. The receipt keeps the answers. When an item does not apply to the package, tick it and give the reason as its evidence. A changed item text makes an older form invalid; print a new one.

- The units and readsets in the plan come from the contributor design, workbook and approved delivery manifest, not from a listing of the staged directory.
- Each unit is named by its assay page's naming rule, and a unit released before keeps its released name.
- Each entry in `additional_files` and `additional_dirs` is a deliverable that the dataset README describes; none is a job, staging or transfer record.
- Each unit's `y_policy` matches the parental line that the run's cell-line audit records for its libraries: `removed` for a KOLF-derived line, `none` for any other.
- For each unit whose `y_policy` is `removed`, the dataset README states whether each product was made from all reads or from Y-removed reads, as the cell-line audit records.
- This plan covers the whole delivery: no separate transfer carries products that the assay page lists.
- The tree printed by `layout.py` matches the delivery DRACC requested.
- For a full or raw package, the workbook is the current DRACC/DPC revision for the study.
- For a processed packet, `base_release` identifies the base packet it updates.
- The source package will stay unchanged until the transfer and postcheck are complete.

## Delivery record

Retain the approved plan, protocol repository commit, private source manifest/rename map, contributor workbook, dataset/parent IDs, collection UUIDs and absolute paths, checksum receipt, task IDs/status and postcheck output. For a correction, identify the base, list the exact paths replaced and record when and why. Capture the archive or DRACC accession only when issued. For a published FTP release, compare against the designated release snapshot. [MorPhiC archive organization](https://morphic.bio/docs/data)
