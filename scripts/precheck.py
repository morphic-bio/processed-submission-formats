#!/usr/bin/env python3
"""Verify a package and its Before handoff checklist, then freeze its exact inventory outside the package.

Give either the staged package directory, or the transfer's own globus transfer --batch file when files
go directly from several sources. In batch mode each source file is hashed through --source-root.
"""
import argparse
import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import BadZipFile

from checks import batch_pairs, checksum, confirmations, identity, local_tree, package_path, same, workbook_check
from layout import TEMPLATES, check, checklist, inventory, read_json, relative


def start(planfile, output, form):
    """Load the plan, and refuse an unconfirmed checklist before reading or hashing the payload."""
    plan = read_json(planfile)
    dataset, expected, dirs, reads = inventory(plan)
    check(not output.exists(), f"receipt already exists: {output}")
    answers = confirmations(form, [i for items in checklist(plan["assay"]).values() for i in items])
    return plan, dataset, expected, dirs, reads, answers


def publish(output, plan, dataset, answers, dirs, files, **extra):
    receipt = {"version": 1, "dataset": dataset, "assay": plan["assay"], "scope": plan["scope"],
               "plan_sha256": hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
               "layout_sha256": hashlib.sha256((TEMPLATES / plan["assay"] / "layout.json").read_bytes()).hexdigest(),
               **extra, "checklist": answers, "directories": sorted(dirs), "files": files}
    with tempfile.NamedTemporaryFile(mode="w", dir=output.parent, delete=False, encoding="utf-8") as out:
        temp = Path(out.name)
        try:
            json.dump(receipt, out, indent=2)
            out.write("\n")
            out.flush()
            os.link(temp, output)  # Publish complete receipt, with exclusive creation.
        finally:
            temp.unlink()
    return len(files)


def freeze(planfile, root, output, form):
    """Receipt for a staged package directory."""
    check(root.resolve() not in output.resolve().parents, "write receipt outside package")
    plan, dataset, expected, dirs, reads, answers = start(planfile, output, form)
    check(root.name == dataset, f"expected package root named {dataset}")
    before = {}
    sizes, found_dirs = local_tree(root, signatures=before)
    same("files", expected, sizes)
    same("directories", dirs, found_dirs)
    if reads:
        workbook_check(root / "metadata" / plan["workbook"], reads)
    files = {p: {"bytes": size, "sha256": checksum(root / p, size)} for p, size in sorted(sizes.items())}
    # Confirm that a partial copy or a file added while hashing did not change the inventory.
    after = {}
    _, final_dirs = local_tree(root, signatures=after)
    check((before, dirs) == (after, final_dirs), "package changed during precheck")
    return publish(output, plan, dataset, answers, dirs, files)


def freeze_batch(planfile, batch, source_root, output, form, dest_root=None):
    """Receipt for files a globus transfer --batch file sends directly from several sources."""
    plan, dataset, expected, dirs, reads, answers = start(planfile, output, form)
    if dest_root is not None:
        dest_root = PurePosixPath(dest_root)
        check(dest_root.is_absolute() and dest_root.name == dataset,
              f"expected an absolute destination package root named {dataset}")
    sources = {}
    for source, dest in batch_pairs(batch):
        name = package_path(dest, dest_root)
        check(not name.endswith("/"), f"batch destination is a directory: {dest}")
        check(relative(name) not in sources, f"batch repeats destination {name}")
        sources[name] = source_root / source.lstrip("/")
    same("batch destinations", expected, sources)
    before = {name: path.lstat() for name, path in sources.items()}
    for name, attrs in before.items():
        check(stat.S_ISREG(attrs.st_mode), f"batch source is not a regular file: {sources[name]}")
    if reads:
        workbook_check(sources["metadata/" + plan["workbook"]], reads)
    files = {name: {"bytes": before[name].st_size, "sha256": checksum(sources[name], before[name].st_size)}
             for name in sorted(sources)}
    check(all(identity(before[name]) == identity(sources[name].lstat()) for name in sources),
          "a batch source changed during precheck")
    return publish(output, plan, dataset, answers, dirs, files,
                   batch_sha256=hashlib.sha256(Path(batch).read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("root", type=Path, nargs="?", help="staged source package directory")
    parser.add_argument("--globus-batch", type=Path, help="the transfer's batch file, instead of a staged package")
    parser.add_argument("--source-root", type=Path, help="local directory the batch's SOURCE_PATHs are relative to")
    parser.add_argument("--dest-root", help="absolute destination package path; required for absolute DEST_PATHs")
    parser.add_argument("--checklist", required=True, type=Path, help="completed form from layout.py <plan> --checklist")
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args()
    if (args.root is None) == (args.globus_batch is None):
        parser.error("give either a staged package ROOT or --globus-batch")
    if args.globus_batch is None and (args.source_root or args.dest_root):
        parser.error("--source-root and --dest-root apply only with --globus-batch")
    if args.globus_batch is not None and args.source_root is None:
        parser.error("--globus-batch needs --source-root")
    try:
        if args.root is not None:
            n = freeze(args.plan, args.root, args.receipt, args.checklist)
            print(f"PASS checklist, source layout and SHA-256 inventory ({n} files): {args.receipt}")
        else:
            n = freeze_batch(args.plan, args.globus_batch, args.source_root, args.receipt, args.checklist,
                             args.dest_root)
            print(f"PASS checklist, batch destinations and source SHA-256 inventory ({n} files): {args.receipt}")
    except (OSError, ValueError, KeyError, TypeError, ImportError, BadZipFile) as exc:
        parser.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
