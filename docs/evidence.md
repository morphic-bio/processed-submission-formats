# How the five profiles were established

Reviewed 2026-12-09. Each profile follows a dataset in EBI's MorPhiC Internal Releases. Read-only Globus listings of a representative released unit established the release-facing directories, names and file types. The contributor workbooks, upload manifests and update notes of our own submissions established how each dataset reached the processing collection. The public MorPhiC release and download system, the DRACC upload area and the internal release collection have different roots. [MorPhiC archive guide](https://morphic.bio/docs/data) · [DRACC submission workflow](https://github.com/morphic-bio/morphic-documentation/wiki/How-to-upload-data-through-Globus)

The dataset names, collection IDs, release paths and submission records behind each profile are kept in the maintainers' private evidence register with the study records. A dataset's provenance stays private until its data reaches the MorPhiC portal, so this page describes each release by contributor, month and layout only.

## Reference releases

Each profile's core product paths were matched by name and file type in a representative released unit. These checks used listings only.

| Assay | Reference release | What the release showed |
| --- | --- | --- |
| scRNA-seq | JAX, May 2026 | `metadata/<dataset>.xlsx`, `source/` and `processed/<sample>/downstream_genefull_velocyto_cellbender/counts.h5ad`. Every workbook FASTQ name matched the release listing. Each library has R1 and R2 in two lanes. |
| Perturb-seq | MSK, May 2026 | `metadata/<dataset>.xlsx`. The source holds mRNA, POLY and LARRY capture libraries with index reads. `processed/<pool>/` holds `counts.h5ad`, `QC/counts/` and `features/{gene,larry}/`. A June revision of another MSK screen confirms the pool-first feature layout. |
| Bulk RNA-seq | JAX, November 2026 | `metadata/<dataset>.xlsx`, `processed/{Counts,Tables,trimmed}/` and a top-level `filtered/` observed empty. A quantification unit holds `quant.genes.sf` and `quant.sf`. `Tables/` holds separate gene and transcript raw counts, counts and TPM matrices. An MSK bulk RNA-seq release provides a full raw and source counterpart. |
| ATAC-seq | NW, May 2026, processed v3 packet | `processed/<target>/<timepoint>/<replicate>/` holds sample-prefixed fragments, peaks, summits, summary and bigWig. An earlier v2 packet holds the workbook. |
| SLAM-seq | NW, May 2026, processed v2 packet | `processed/<unit>/{counts,qc,logs,manifests,run}/` holds sample-prefixed `.SlamQuant.out`, a transitions table and QC JSON and HTML. The differential-expression supplement is a sibling of `processed/`. A remote postcheck compared all seven filenames and byte sizes in one counts directory against the local production directory. An earlier base release has a different layout. |

Other released variants are not covered: a scRNA-seq completion packet that stores sample folders at its own root, a UCSF Perturb-seq revision that uses `processed/{alignments,counts_h5ad}/`, and packets carrying an explicit `WITHDRAWN_` label. Treat corrections and supplements according to their own scope.

## Y-chromosome products

Two reference releases hold Y-chromosome products, and our bulk RNA-seq submissions held them too. The ATAC-seq release holds a `.y_readnames.txt` in each replicate folder; its processing submission sent the Y-chromosome and Y-removed BAM and FASTQ files in a separate large-file leg. The SLAM-seq release holds the unsplit, `_Y` and `_noY` BAMs in each unit's `run/` folder and `_Y_` and `_noY_` read pairs in `run/y_separated/`. Our bulk RNA-seq submission from a KOLF-derived line held `noY` BAMs and FASTQs, and one from a line without Y removal held the unsplit BAM; neither dataset's release includes BAM or FASTQ files. The scRNA-seq and Perturb-seq releases hold no read files beyond `source/`. New packages follow the policy in [package.md](package.md#y-chromosome-policy), which leaves out the `_Y` and unsplit files that the SLAM-seq release holds.

## Our submissions

Our processing submissions reached the processing collection in layouts that differ from the released ones. The release notes, upload manifests and rename maps that connect them are in the private records. Some manifests inventory only one leg of a delivery or describe the layout before a correction.

For read naming, one UCSF correction added a flowcell token to distinguish lanes with the same number on different flowcells. Its final rename maps distinguish the true flowcell and lane, and the guide and expression libraries. Older NW SLAM-seq and JAX workbooks use different headers, so check the actual data rows.

## Submission inbox

Our Globus identity received HTTP 403 at the root of the DRACC submission inbox. The templates therefore follow the accessible final releases and our delivery records. This establishes neither the contents of that inbox nor archive acceptance. Verify the assigned submission area and the provider's result when preparing a live delivery.
