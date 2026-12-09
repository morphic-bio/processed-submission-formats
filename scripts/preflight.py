#!/usr/bin/env python3
"""Check the files a staging or transfer script will write against the plan, before it writes anything.

Give the list the script itself will act on: its globus transfer --batch file, or its own dry-run
listing. A list written by hand or from layout.py output only repeats the plan.
"""
import argparse
import hashlib
from pathlib import Path, PurePosixPath

from checks import batch_pairs, package_path, same
from layout import check, inventory, read_json, relative

COLUMNS = ("destination_path", "relative_path")


def planned(listing, root, batch=False):
    """Package-relative files and directories the script will write.

    With batch, the listing is a globus transfer --batch file and the destinations are read from it.
    Otherwise it is a TSV whose header names a destination_path or relative_path column, or one path
    per line, where a path ending in / is a directory. Relative paths are relative to the package root.
    """
    if batch:
        paths = [dest for _, dest in batch_pairs(listing)]
    else:
        lines = [line for line in Path(listing).read_text(encoding="utf-8").splitlines() if line.strip()]
        check(lines, f"no planned paths in {listing}")
        header = lines[0].split("\t")
        column = next((header.index(c) for c in COLUMNS if c in header), None)
        if column is None:
            paths = lines
        else:
            rows = [line.split("\t") for line in lines[1:]]
            check(all(len(row) > column for row in rows), f"short row in {listing}")
            paths = [row[column] for row in rows]
    files, dirs = [], set()
    for path in (package_path(p.strip(), root) for p in paths):
        if path.endswith("/"):
            check(not batch, f"batch destination is a directory: {path}")
            dirs.add(relative(path.rstrip("/")))
        else:
            files.append(relative(path))
    check(len(set(files)) == len(files), "planned list repeats a file")
    return set(files), dirs


def preflight(planfile, listing, root=None, batch=False):
    dataset, expected, expected_dirs, _ = inventory(read_json(planfile))
    if root is not None:
        root = PurePosixPath(root)
        check(root.is_absolute() and root.name == dataset, f"expected an absolute package root named {dataset}")
    files, dirs = planned(listing, root, batch)
    same("planned files", expected, files)
    check(dirs <= expected_dirs, f"unplanned directories: {sorted(dirs - expected_dirs)[:12]}")
    implied = {str(p) for name in files for p in PurePosixPath(name).parents if str(p) != "."}
    digest = hashlib.sha256(Path(listing).read_bytes()).hexdigest()
    return len(files), sorted(expected_dirs - implied - dirs), digest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", type=Path)
    parser.add_argument("listing", type=Path, help="the script's batch file, TSV or path list")
    parser.add_argument("--globus-batch", action="store_true", help="the listing is a globus transfer --batch file")
    parser.add_argument("--root", help="absolute package directory the script writes into; required for absolute paths")
    args = parser.parse_args()
    try:
        n, empty, digest = preflight(args.plan, args.listing, args.root, args.globus_batch)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    print(f"PASS planned writes match the plan ({n} files); listing SHA-256 {digest}")
    if empty:
        print("The plan also has these empty directories, which the script must create: " + ", ".join(empty))


if __name__ == "__main__":
    main()
