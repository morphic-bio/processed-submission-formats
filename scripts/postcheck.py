#!/usr/bin/env python3
"""Compare a delivered package with the receipt saved before transfer."""
import argparse
import re
from pathlib import Path

from checks import checksum, endpoint_path, globus_tree, local_tree, same, verify_tasks
from layout import check, read_json, relative, token


def verify(receipt, root=None, remote=None, tasks=()):
    check(receipt["version"] == 1, "unsupported receipt version")
    dataset = token(receipt["dataset"])
    files = receipt["files"]
    check(isinstance(files, dict) and files, "empty or invalid receipt file inventory")
    for name, row in files.items():
        relative(name)
        check(type(row["bytes"]) is int and row["bytes"] >= 0
              and re.fullmatch("[0-9a-f]{64}", row["sha256"]), f"invalid receipt entry: {name}")
    dirs = set(receipt["directories"])
    if root is not None:
        check(not tasks, "--task requires --globus")
        check(root.name == dataset, f"expected destination root named {dataset}")
        sizes, found_dirs = local_tree(root)
    else:
        endpoint, base = endpoint_path(remote)
        check(base.name == dataset, f"expected destination root named {dataset}")
        sizes, found_dirs = globus_tree(endpoint, base)
    same("destination files", files, sizes)
    same("destination directories", dirs, found_dirs)
    for name, size in sorted(sizes.items()):
        check(size == files[name]["bytes"], f"size mismatch: {name}")
        if root is not None:
            check(checksum(root / name, size) == files[name]["sha256"], f"SHA-256 mismatch: {name}")
    if root is not None:
        result = "destination layout, sizes and current SHA-256"
    elif tasks:
        verify_tasks(tasks, endpoint, base, files)
        result = "destination layout and sizes, plus transfer-time SHA-256 for every file"
    else:
        result = "destination layout and sizes only (content integrity unverified)"
    return f"PASS {result} ({len(files)} files)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    dest = parser.add_mutually_exclusive_group(required=True)
    dest.add_argument("--root", type=Path, help="destination mounted on this machine")
    dest.add_argument("--globus", metavar="COLLECTION_UUID:/PACKAGE", help="read-only live destination listing")
    parser.add_argument("--task", action="append", default=[], help="check Globus transfer-time SHA-256 per file (repeatable)")
    args = parser.parse_args()
    try:
        print(verify(read_json(args.receipt), args.root, args.globus, args.task))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
