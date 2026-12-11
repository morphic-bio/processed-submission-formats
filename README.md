# Processed submission formats for MorPhiC handoffs to EMBL-EBI

Use these templates to plan a MorPhiC dataset package, check its names and directory structure on the source filesystem, and verify the delivered copy. They apply to future submissions of processed data, giving them a consistent naming convention and organization derived from layouts observed in EBI’s MorPhiC Internal Releases and reconciled with our processing submissions. They do not revise earlier releases. Scope and filenames belong to the particular release. A package check and a DRACC ingestion receipt answer separate questions. [How the layouts were established](docs/evidence.md) · [MorPhiC contribution guide](https://github.com/morphic-bio/morphic-documentation/wiki/MorPhiC-Data-Contribution-Guide)

| Assay | Starting template | Released layout represented |
| --- | --- | --- |
| scRNA-seq | [JAX sample and multiplexed library](templates/scrna-seq/) | Downstream counts and QC under each sample |
| Perturb-seq | [MSK expression and captured features](templates/perturb-seq/) | Counts, feature matrices and QC under each pool |
| Bulk RNA-seq | [JAX per-library quantification](templates/bulk-rna-seq/) | Case-sensitive `Counts/` and study-wide `Tables/` |
| ATAC-seq | [NW per-replicate outputs](templates/atac-seq/) | Target, time point and sample directories |
| SLAM-seq | [NW sample and time-course outputs](templates/slam-seq/) | Sample-prefixed quantification and QC files |

Each template's page gives its required paths, its products with their formats, where optional files may go, naming rules, a checklist and the variants it does not cover. All pages share one [format](docs/assay-pages.md). Agents follow [AGENTS.md](AGENTS.md).

## Run the checks

Use Python 3.9+ and install the workbook reader with `python3 -m pip install -r requirements.txt` in your environment. The remote postcheck also uses an authenticated Globus CLI with listing access. Run the source check on the system that holds the files. All four commands are read-only on the payload.

1. Copy the assay’s `plan.json` into the study’s private working records. Replace the synthetic values with the assigned dataset ID, biological units and library IDs, and set each unit's `y_policy` from the run's cell-line audit. Enumerate every lane, read and agreed product using the contributor workbook and delivery manifest. Keep the approved plan outside the payload. [Naming and package rules](docs/package.md)
2. Print the expected tree and compare it with the delivery requested by DRACC. Print the Before handoff form into the study records, tick each item, write its evidence and name the reviewer. [Checklist rules](docs/package.md#before-handoff)

   ```sh
   python3 scripts/layout.py /records/plan.json
   python3 scripts/layout.py /records/plan.json --checklist > /records/DEMO_scRNAseq01.checklist.md
   ```

3. Freeze the package with the precheck by one of two routes. Both refuse an unfinished form before reading the payload. The receipt records the checklist answers and every path, size, directory and SHA-256. Place it in a separate existing directory and retain it with the plan.

   - **Staged package (preferred).** When the source system can hold it, assemble the package in one directory there. Run the precheck once it is stable, then transfer that directory whole.

     ```sh
     python3 scripts/precheck.py /records/plan.json /source/DEMO_scRNAseq01 \
       --checklist /records/DEMO_scRNAseq01.checklist.md \
       --receipt /records/DEMO_scRNAseq01.pre.json
     ```

   - **Direct from several sources.** Have the transfer script write its `globus transfer --batch` file before submitting anything, with one `SOURCE_PATH DEST_PATH` line per file and no `--recursive` lines. The preflight checks the file's destinations against the plan without hashing; use it while writing the script. The precheck then hashes each source through `--source-root`, the local directory the source paths are relative to (`/` for absolute paths). Absolute destinations must lie under `--dest-root`, the destination package path. Relative ones are read from the package root, so submit them with the package root as the destination path. Submit the same file unchanged; the receipt records its SHA-256. Create any empty directory the plan lists separately.

     ```sh
     python3 scripts/preflight.py /records/plan.json /records/DEMO_scRNAseq01.batch \
       --globus-batch --root /deliveries/DEMO_scRNAseq01
     python3 scripts/precheck.py /records/plan.json --globus-batch /records/DEMO_scRNAseq01.batch \
       --source-root / --dest-root /deliveries/DEMO_scRNAseq01 \
       --checklist /records/DEMO_scRNAseq01.checklist.md \
       --receipt /records/DEMO_scRNAseq01.pre.json
     ```

   Check only a list that the script will act on. A list written by hand or from `layout.py` output only repeats the plan. The preflight also reads a staging script's dry-run listing: a TSV with a `destination_path` or `relative_path` column, or one path per line.

4. After the authorized transfer, verify the receiving directory. Supply the original receipt. A mounted destination gives current byte-for-byte verification. For a Globus collection, supply one or more transfer task IDs to check every file against its transfer-time SHA-256 as well as the live path and size.

   ```sh
   python3 scripts/postcheck.py /records/DEMO_scRNAseq01.pre.json \
     --root /destination/DEMO_scRNAseq01

   python3 scripts/postcheck.py /records/DEMO_scRNAseq01.pre.json \
     --globus "${DEST_COLLECTION}:${DEST_DATASET_PATH}" --task "$TASK_ID"
   ```

   A Globus listing without `--task` checks names, directories and sizes only. Missing successful-transfer records, inaccessible tasks or an unavailable SHA-256 prevent the task-backed check from passing. Use destination-side hashing for current integrity or for a checksum-skipped file. Each script exits nonzero and identifies mismatches on failure.

5. Retain the destination report, actual source and destination locators, task IDs, and the subsequent DRACC submission result in the study’s private provenance. DRACC’s dataset registration, metadata validation and any archival accessions have their own records. For a public functional-genomics deposition, follow the archive route agreed for that study. [MorPhiC Globus workflow and testing status](https://github.com/morphic-bio/morphic-documentation/wiki/How-to-upload-data-through-Globus) · [ArrayExpress submission](https://www.ebi.ac.uk/biostudies/arrayexpress)

Run the offline regression suite with `python3 -m unittest discover -s tests -v`. A new maintainer should start with the [agent handoff](HANDOFF.md).
