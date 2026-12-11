"""Run with python3 -m unittest discover -s tests."""
import copy
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from checks import globus_tree, verify_tasks
from layout import TEMPLATES, checklist, checklist_form, inventory, read_json, tree
from postcheck import verify
from precheck import freeze, freeze_batch
from preflight import preflight


def workbook(path, reads):
    wb = Workbook()
    seq = wb.active
    seq.title = "Sequence file"
    seq.append(["FILE NAME (Required)", "INPUT LIBRARY PREPARATION ID (Required)", "READ INDEX (Required)"])
    seq.append(["FILL OUT INFORMATION BELOW THIS ROW"])
    for filename, (library, read) in reads.items():
        seq.append([filename, library, {"R1": "read1", "R2": "read2", "I1": "index1", "I2": "index2"}[read]])
    lib = wb.create_sheet("Library preparation")
    lib.append(["LIBRARY PREPARATION ID (Required)", "INPUT DIFFERENTIATED PRODUCT ID (Required)"])
    lib.append(["FILL OUT INFORMATION BELOW THIS ROW"])
    for name in sorted({lib for lib, _ in reads.values()}):
        lib.append([name, "ProductA"])
        lib.append([name, "ProductB"])
    wb.save(path)


def completed(form):
    """Fill a blank Before handoff form as a reviewer would."""
    return (form.replace("Reviewed by:", "Reviewed by: Reviewer A, 2026-01-01")
            .replace("- [ ] ", "- [x] ").replace("  Evidence:", "  Evidence: synthetic fixture"))


def page_sections():
    """Headings required on every assay page, as listed in the format document."""
    text = (TEMPLATES.parent / "docs" / "assay-pages.md").read_text(encoding="utf-8")
    return re.findall(r"^\| `## ([^`]+)` \|", text, re.M)


class Contract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def plan(self, assay):
        return read_json(TEMPLATES / assay / "plan.json")

    def materialize(self, plan):
        dataset, files, dirs, reads = inventory(plan)
        root = self.work / dataset
        root.mkdir()
        for p in dirs:
            (root / p).mkdir(parents=True, exist_ok=True)
        for p in files:
            (root / p).write_text("fixture\n")
        if reads:
            workbook(root / "metadata" / plan["workbook"], reads)
        planfile = self.work / (dataset + ".json")
        planfile.write_text(json.dumps(plan))
        form = self.work / (dataset + ".checklist.md")
        form.write_text(completed(checklist_form(dataset, plan["assay"])))
        return planfile, root, self.work / (dataset + ".receipt"), form

    def test_five_templates_round_trip(self):
        paths = sorted(TEMPLATES.glob("*/plan.json"))
        self.assertEqual(len(paths), 5)
        for p in paths:
            with self.subTest(assay=p.parent.name):
                planfile, root, output, form = self.materialize(read_json(p))
                freeze(planfile, root, output, form)
                dest = self.work / "destination" / root.name
                shutil.copytree(root, dest)
                self.assertIn("current SHA-256", verify(read_json(output), root=dest))
                with self.assertRaisesRegex(ValueError, "already exists"):
                    freeze(planfile, root, output, form)

    def test_wrong_case_and_empty_directory(self):
        planfile, root, output, form = self.materialize(self.plan("bulk-rna-seq"))
        (root / "processed/Counts").rename(root / "processed/counts")
        with self.assertRaisesRegex(ValueError, "missing"):
            freeze(planfile, root, output, form)
        (root / "processed/counts").rename(root / "processed/Counts")
        (root / "stale").mkdir()
        with self.assertRaisesRegex(ValueError, "stale"):
            freeze(planfile, root, output, form)
        self.assertFalse(output.exists())

    def test_index_mate_and_workbook(self):
        plan = self.plan("scrna-seq")
        plan["readsets"][0]["indexes"] = ["I1", "I2"]
        planfile, root, output, form = self.materialize(plan)
        raw = root / "source"
        index = next(raw.glob("*_I2_*"))
        index.unlink()
        with self.assertRaisesRegex(ValueError, "I2"):
            freeze(planfile, root, output, form)
        index.write_bytes(b"index")
        book = root / "metadata" / plan["workbook"]
        wb = load_workbook(book)
        wb["Sequence file"]["B3"] = "wrong-library"
        wb.save(book)
        with self.assertRaisesRegex(ValueError, "undefined workbook library"):
            freeze(planfile, root, output, form)
        self.assertFalse(output.exists())

    def test_missing_mate_and_extra_sample(self):
        plan = self.plan("perturb-seq")
        p, root, output, form = self.materialize(plan)
        r2 = next((root / "source").glob("*R2*"))
        r2.unlink()
        with self.assertRaisesRegex(ValueError, "R2"):
            freeze(p, root, output, form)
        r2.write_bytes(b"mate")
        plan["units"].append(dict(plan["units"][0], unit="Another"))
        p.write_text(json.dumps(plan))
        with self.assertRaisesRegex(ValueError, "Another"):
            freeze(p, root, output, form)

    def test_raw_single_and_pooled_units(self):
        plan = self.plan("scrna-seq")
        plan.update(scope="raw", additional_files=[])
        plan["readsets"][0]["layout"] = "single"
        plan["units"].append(dict(plan["units"][0], unit="Second"))
        p, root, output, form = self.materialize(plan)
        freeze(p, root, output, form)
        self.assertFalse((root / "processed").exists())
        self.assertEqual(len(list((root / "source").iterdir())), 1)

    def test_invalid_names_links_and_receipt_location(self):
        plan = self.plan("slam-seq")
        for name in ("../secret", "/absolute", "processed//a", "processed/bad name", "Processed/wrong.tsv"):
            bad = copy.deepcopy(plan)
            bad["additional_files"].append(name)
            with self.subTest(name=name), self.assertRaises(ValueError):
                inventory(bad)
        p, root, output, form = self.materialize(plan)
        with self.assertRaisesRegex(ValueError, "outside package"):
            freeze(p, root, root / "receipt.json", form)
        (root / "link").symlink_to(p)
        with self.assertRaisesRegex(ValueError, "symlink"):
            freeze(p, root, output, form)

    def test_run_and_transfer_records_refused(self):
        plan = self.plan("slam-seq")
        qc = "processed/TargetA-0h-1_S1/qc/"
        records = ("TRANSFER_TASK.txt", "TRANSFER_SUBMITTED.ok", "submit_globus.sh", "upload_manifest.tsv",
                   "UPLOAD_NOTES.tsv", "STAGED_MANIFEST.tsv", "runner.pid", "runner.nohup.log", "queue.lock",
                   "COMPLETE", "TargetA.done", "SKIPPED_REUSED_EXISTING_RESULT.txt", "TargetA.manifest_row.tsv")
        for field, name in [("additional_files", qc + n) for n in records] + [("additional_dirs", qc + "globus_logs")]:
            bad = copy.deepcopy(plan)
            bad[field].append(name)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "run or transfer record"):
                inventory(bad)
        good = copy.deepcopy(plan)
        good["additional_files"] += [qc + n for n in ("star.stdout.log", "release_manifest.tsv", "label_transfer.tsv")]
        inventory(good)

    def test_y_policy(self):
        slam = self.plan("slam-seq")
        run = "processed/TargetA-0h-1_S1/run/"

        def refused(plan, field, name, error):
            bad = copy.deepcopy(plan)
            bad[field].append(name)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, error):
                inventory(bad)

        # removed: only Y-removed reads; Y-positive and unsplit read files are refused
        for name, error in (("star_Aligned.sortedByCoord.out_Y.bam", "Y-chromosome reads"),
                            ("y_separated/TargetA-0h-1_S1_Y_R1_001.fastq.gz", "Y-chromosome reads"),
                            ("star_Aligned.sortedByCoord.out.bam", "without noY"),
                            ("star_Aligned.sortedByCoord.out.bam.bai", "without noY"),
                            ("y_separated/TargetA-0h-1_S1_R1_001.fastq.gz", "without noY")):
            refused(slam, "additional_files", run + name, error)
        # none: no Y split, so every Y-removal product is refused and the full BAM is allowed
        none = copy.deepcopy(slam)
        none["units"][0]["y_policy"] = "none"
        with self.assertRaisesRegex(ValueError, "y_policy is none"):
            inventory(none)
        none["additional_files"] = [n for n in none["additional_files"] if "noY" not in n]
        none["additional_files"].append(run + "star_Aligned.sortedByCoord.out.bam")
        inventory(none)
        refused(none, "additional_dirs", run + "y_separated", "y_policy is none")
        refused(none, "additional_files", run + "star_Aligned.sortedByCoord.out_Y.bam", "Y-chromosome reads")
        atac = self.plan("atac-seq")
        atac["units"][0]["y_policy"] = "none"
        with self.assertRaisesRegex(ValueError, "y_policy is none"):
            inventory(atac)
        for policy, error in (("separated", "must be removed or none"), (None, "expected fields")):
            bad = copy.deepcopy(slam)
            if policy:
                bad["units"][0]["y_policy"] = policy
            else:
                del bad["units"][0]["y_policy"]
            with self.subTest(policy=policy), self.assertRaisesRegex(ValueError, error):
                inventory(bad)
        # a unit's own names are not product tokens
        named = self.plan("atac-seq")
        named["units"][0].update(target="Y", unit="ATAC-Y-6h-1")
        named["additional_files"] = [f"processed/Y/6h/ATAC-Y-6h-1/ATAC-Y-6h-1{s}" for s in ("_unstranded.bw", ".y_readnames.txt")]
        inventory(named)
        refused(named, "additional_files", "processed/Y/6h/ATAC-Y-6h-1/ATAC-Y-6h-1_Y.bam", "Y-chromosome reads")
        # outside unit folders, every unit's policy applies
        mixed = self.plan("bulk-rna-seq")
        mixed["units"].append({"unit": "LibB_val", "libraries": ["LibB"], "y_policy": "none"})
        mixed["readsets"].append(dict(mixed["readsets"][0], library="LibB", pattern="LibB_S2_L001_{read}_001.fastq.gz"))
        kept = "processed/filtered/LibA_S1_L001_R1_001_val/LibA_S1_L001_R1_001_val_noY_mate1.fastq.gz"
        mixed["additional_files"] += [kept, "processed/alignedfiles/LibB_val/Aligned.sortedByCoord.out.bam",
                                      "processed/trimmed/LibA_noY_R1.fq.gz"]
        inventory(mixed)
        refused(mixed, "additional_files", "processed/trimmed/LibB_R1.fq.gz", "outside unit folders")
        refused(mixed, "additional_files", "processed/filtered/LibB_val/LibB_val_noY_mate1.fastq.gz", "y_policy is none")

    def test_destination_drift(self):
        p, root, output, form = self.materialize(self.plan("atac-seq"))
        freeze(p, root, output, form)
        receipt = read_json(output)
        path = next(root.rglob("*.bed"))
        path.write_bytes(b"changed\n")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            verify(receipt, root=root)
        path.write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "size mismatch"):
            verify(receipt, root=root)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            verify(receipt, root=root)

    def test_globus_receipt_coverage(self):
        endpoint = "00000000-0000-0000-0000-000000000001"
        task = "00000000-0000-0000-0000-000000000002"
        base = Path("/releases/Demo")
        files = {"sample.tsv": {"sha256": "a" * 64, "bytes": 8}}
        info = {"type": "TRANSFER", "status": "SUCCEEDED", "destination_endpoint_id": endpoint,
                "verify_checksum": True, "subtasks_skipped_errors": 0}
        row = {"destination_path": str(base / "sample.tsv"), "size": 8,
               "checksum_algorithm": "SHA256", "checksum": "a" * 64}
        with patch("checks.globus", side_effect=[info, {"DATA": [row]}]):
            verify_tasks([task], endpoint, base, files)
        for change in ({"checksum": "b" * 64}, {"destination_path": "/wrong/sample.tsv"}):
            with patch("checks.globus", side_effect=[info, {"DATA": [dict(row, **change)]}]), self.assertRaises(ValueError):
                verify_tasks([task], endpoint, base, files)
        with patch("checks.globus", return_value=dict(info, status="FAILED")), self.assertRaises(ValueError):
            verify_tasks([task], endpoint, base, files)

    def test_live_listing_contract(self):
        root = Path("/dataset")
        entries = [{"DATA": [{"name": "sub", "type": "dir"}]},
                   {"DATA": [{"name": "f.tsv", "type": "file", "size": 7}]}]
        with patch("checks.globus", side_effect=entries):
            self.assertEqual(globus_tree("collection", root), ({"sub/f.tsv": 7}, {"sub"}))
        with patch("checks.globus", return_value={"DATA": [{"name": "link", "type": "link"}]}):
            with self.assertRaisesRegex(ValueError, "special Globus"):
                globus_tree("collection", root)

    def test_assay_pages_match_layouts(self):
        sections = page_sections()
        self.assertIn("Package layout", sections)
        for profile in sorted(TEMPLATES.glob("*/layout.json")):
            folder = profile.parent
            page = (folder / "README.md").read_text(encoding="utf-8")
            with self.subTest(assay=folder.name):
                self.assertEqual(re.findall(r"^## (.+)$", page, re.M), sections)
                self.assertTrue(f"`{folder.name}`" in page, "the plan's assay value is missing from the page")
                layout = read_json(profile)
                for key in ("fields", "unit_files", "unit_dirs", "shared_files", "shared_dirs", "supplement_trees",
                            "y_removed_files", "y_removed_trees"):
                    for pattern in layout.get(key, []):
                        self.assertTrue(f"`{pattern}`" in page, f"{key} entry `{pattern}` missing from the assay page")
                self.assertIn(f"python3 scripts/layout.py templates/{folder.name}/plan.json", page)
                dataset, files, dirs, _ = inventory(read_json(folder / "plan.json"))
                example = "```text\n" + "\n".join(tree(dataset, files, dirs)) + "\n```"
                self.assertTrue(example in page, "example tree differs from layout.py output for plan.json")
                self.assertTrue(checklist(folder.name)[folder.name])

    def test_checklist_confirmation(self):
        plan = self.plan("slam-seq")
        p, root, output, form = self.materialize(plan)
        filled = form.read_text()
        first = checklist("slam-seq")["All packages"][0]
        for text, error in ((checklist_form(plan["dataset"], plan["assay"]), "not ticked"),
                            (filled.replace("- [x] ", "- [ ] ", 1), "not ticked"),
                            (filled.replace("  Evidence: synthetic fixture", "  Evidence:", 1), "not ticked"),
                            (filled.replace(first, first + " Edited."), "differ from the current pages"),
                            (filled.replace("Reviewed by: Reviewer A, 2026-01-01", "Reviewed by:"), "reviewer")):
            form.write_text(text)
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                freeze(p, root, output, form)
            self.assertFalse(output.exists())
        form.unlink()
        with self.assertRaisesRegex(ValueError, "--checklist"):
            freeze(p, root, output, form)
        form.write_text(filled)
        freeze(p, root, output, form)
        answers = read_json(output)["checklist"]
        self.assertEqual(answers["reviewed_by"], "Reviewer A, 2026-01-01")
        self.assertEqual([row["item"] for row in answers["items"]],
                         [item for items in checklist("slam-seq").values() for item in items])

    def test_preflight_planned_writes(self):
        plan = self.plan("bulk-rna-seq")
        plan["additional_dirs"] = ["filtered"]
        planfile = self.work / "plan.json"
        planfile.write_text(json.dumps(plan))
        dataset, files, _, _ = inventory(plan)
        listing = self.work / "planned.tsv"
        root = "/collection/deliveries/" + dataset

        def run(lines, root=None):
            listing.write_text("\n".join(lines) + "\n")
            return preflight(planfile, listing, root)

        names = sorted(files)
        self.assertEqual(run(names)[:2], (len(names), ["filtered"]))
        self.assertEqual(run(["./" + n for n in names] + ["filtered/"])[:2], (len(names), []))
        rows = ["destination_path\tbytes"] + [f"{root}/{n}\t1" for n in names]
        self.assertEqual(run(rows, root)[0], len(names))
        for lines, where, error in ((names[1:], None, "missing"),
                                    (names + ["processed/Tables/extra.csv"], None, "unexpected"),
                                    (names + [names[0]], None, "repeats"),
                                    ([n.replace("Counts", "counts") for n in names], None, "missing"),
                                    (names + ["processed/stale/"], None, "unplanned directories"),
                                    (rows, None, "needs the package root"),
                                    (rows, "/collection/deliveries/Other", "root named"),
                                    ([f"/elsewhere/{dataset}/{n}" for n in names], root, "outside")):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                run(lines, where)

    def test_globus_batch_preflight_and_precheck(self):
        plan = self.plan("scrna-seq")
        p, staged, output, form = self.materialize(plan)
        dataset, files, _, _ = inventory(plan)
        dest = "/collection/deliveries/" + dataset
        batch = self.work / "transfer.batch"
        lines = ["# one line per file", ""] + [
            f"--external-checksum x '{staged}/{n}' {dest}/{n}" if i == 0 else f"{staged}/{n} {dest}/{n}"
            for i, n in enumerate(sorted(files))]
        batch.write_text("\n".join(lines) + "\n")
        self.assertEqual(preflight(p, batch, dest, batch=True)[0], len(files))
        for bad, error in ((lines + [f"--recursive {staged}/processed {dest}/processed"], "recursive"),
                           (lines + [f"{staged}/x"], "SOURCE_PATH DEST_PATH"),
                           (lines + [f"--sync-level checksum {staged}/x {dest}/y"], "unsupported option"),
                           (lines[:-1], "missing")):
            batch.write_text("\n".join(bad) + "\n")
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                preflight(p, batch, dest, batch=True)
        batch.write_text("\n".join(lines) + "\n")
        freeze_batch(p, batch, Path("/"), output, form, dest)
        receipt = read_json(output)
        self.assertEqual(set(receipt["files"]), files)
        self.assertEqual(len(receipt["batch_sha256"]), 64)
        copy = self.work / "destination" / dataset
        shutil.copytree(staged, copy)
        self.assertIn("current SHA-256", verify(receipt, root=copy))
        output.unlink()
        next(staged.rglob("*.h5ad")).unlink()
        with self.assertRaises(FileNotFoundError):
            freeze_batch(p, batch, Path("/"), output, form, dest)
        self.assertFalse(output.exists())
