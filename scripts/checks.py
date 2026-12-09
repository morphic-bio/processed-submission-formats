"""Filesystem, workbook and Globus checks shared by the two commands."""
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
from pathlib import Path, PurePosixPath
from uuid import UUID

from layout import check, relative


def same(label, expected, actual):
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    if missing or extra:
        raise ValueError(f"{label}: missing {len(missing)} {missing[:12]}, unexpected {len(extra)} {extra[:12]}")


def identity(s):
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def local_tree(root, *, signatures=None):
    check(root.is_dir() and not root.is_symlink(), f"expected a real package directory: {root}")
    files, dirs = {}, set()
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            name = path.relative_to(root).as_posix()
            relative(name)
            attrs = path.lstat()
            if stat.S_ISDIR(attrs.st_mode):
                dirs.add(name)
                pending.append(path)
            elif stat.S_ISREG(attrs.st_mode):
                files[name] = attrs.st_size
                if signatures is not None:
                    signatures[name] = identity(attrs)
            else:
                raise ValueError(f"symlink or special file: {name}")
    return files, dirs


def checksum(path, size):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        for chunk in iter(lambda: stream.read(4 << 20), b""):
            digest.update(chunk)
        after = path.lstat()
    check(identity(before) == identity(after) and after.st_size == size, f"file changed during check: {path}")
    return digest.hexdigest()


def data_rows(sheet, keys):
    rows = iter(sheet.values)
    headers = [str(x or "").split(" (")[0].strip().upper() for x in next(rows, ())]
    check(all(headers.count(key) == 1 for key in keys), f"{sheet.title}: expected columns {keys}")
    indexes = [headers.index(key) for key in keys]
    for row in rows:
        if str(row[0]).strip().upper() == "FILL OUT INFORMATION BELOW THIS ROW":
            break
    else:
        raise ValueError(f"{sheet.title}: missing DPC data-start row")
    for row in rows:
        if any(x is not None and x != "" for x in row):
            yield tuple(str(row[i] if row[i] is not None else "").strip() for i in indexes)


def workbook_check(path, reads):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        check({"Sequence file", "Library preparation"} <= set(wb.sheetnames),
              "expected DPC Sequence file and Library preparation tabs")
        libraries = set()
        for lib, in data_rows(wb["Library preparation"], ["LIBRARY PREPARATION ID"]):
            check(lib, "missing workbook library ID")
            # Multiplexed libraries have one row per contributing biological product.
            libraries.add(lib)
        names = {}
        tokens = {"read1": "R1", "read2": "R2", "index1": "I1", "index2": "I2",
                  "r1": "R1", "r2": "R2", "i1": "I1", "i2": "I2"}
        for name, lib, read in data_rows(wb["Sequence file"], [
                "FILE NAME", "INPUT LIBRARY PREPARATION ID", "READ INDEX"]):
            check(name and name not in names, f"missing or duplicate workbook sequence file: {name!r}")
            check(lib in libraries, f"{name}: undefined workbook library {lib!r}")
            names[name] = lib, tokens.get(read.lower(), read)
        same("workbook Sequence file", reads, names)
        for name in reads:
            check(reads[name] == names[name], f"{name}: workbook library/read {names[name]} differs from plan {reads[name]}")
    finally:
        wb.close()


CHECKLIST_ITEM = re.compile(r"- \[([ xX])\] (.+)")


def confirmations(path, expected):
    """Read a completed Before handoff form: every expected item ticked, with evidence and a reviewer."""
    check(Path(path).is_file(), f"checklist form not found: {path} (print one with layout.py <plan> --checklist)")
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    reviewers = [line.partition(":")[2].strip() for line in lines if line.startswith("Reviewed by:")]
    rows = []
    for line, below in zip(lines, lines[1:] + [""]):
        match = CHECKLIST_ITEM.fullmatch(line.rstrip())
        if match:
            label, _, evidence = below.strip().partition(":")
            rows.append((match[2].strip(), match[1] != " ", evidence.strip() if label == "Evidence" else ""))
    check([item for item, _, _ in rows] == expected,
          "checklist items differ from the current pages; print a new form with layout.py <plan> --checklist")
    for item, ticked, evidence in rows:
        check(ticked and evidence, f"checklist item not ticked with evidence: {item}")
    check(len(reviewers) == 1 and reviewers[0], "checklist: name the reviewer on one Reviewed by: line")
    return {"reviewed_by": reviewers[0], "items": [{"item": item, "evidence": e} for item, _, e in rows]}


def batch_pairs(path):
    """(SOURCE_PATH, DEST_PATH) pairs of a globus transfer --batch file, one file per line."""
    pairs = []
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        words = shlex.split(line, comments=True)
        if not words:
            continue
        positional = []
        while words:
            word = words.pop(0)
            check(word not in ("--recursive", "-r"),
                  f"batch line {number}: --recursive sends a folder; list each file on its own line")
            if word == "--external-checksum":
                check(words, f"batch line {number}: --external-checksum needs a value")
                words.pop(0)
            elif not word.startswith("--external-checksum="):
                check(not word.startswith("-"), f"batch line {number}: unsupported option {word}")
                positional.append(word)
        check(len(positional) == 2, f"batch line {number}: expected SOURCE_PATH DEST_PATH")
        pairs.append(tuple(positional))
    check(pairs, f"no transfers in {path}")
    return pairs


def package_path(path, root):
    """Package-relative form of a planned destination; absolute paths must lie under root."""
    if path.startswith("/"):
        check(root is not None, f"absolute destination needs the package root: {path}")
        check(root in PurePosixPath(path).parents, f"destination outside {root}: {path}")
        path = str(PurePosixPath(path).relative_to(root)) + ("/" if path.endswith("/") else "")
    return path.removeprefix("./")


def globus(*args):
    proc = subprocess.run(["globus", *args, "--format", "json"], capture_output=True, text=True)
    check(proc.returncode == 0, proc.stderr.strip() or f"globus {args[0]} failed")
    return json.loads(proc.stdout)


def endpoint_path(spec):
    endpoint, sep, path = spec.partition(":")
    check(sep and path.startswith("/"), "expected COLLECTION_UUID:/absolute/path/to/dataset")
    path = path.rstrip("/")
    check(path and "//" not in path and not {"..", "."}.intersection(path.split("/")), "invalid collection path")
    return str(UUID(endpoint)), PurePosixPath(path)


def globus_tree(endpoint, base):
    files, dirs = {}, set()
    pending = [base]
    while pending:
        directory = pending.pop()
        for entry in globus("ls", "--all", f"{endpoint}:{directory}")["DATA"]:
            component = entry["name"]
            check("/" not in component, "invalid Globus filename")
            relative(component)
            path = directory / component
            name = str(path.relative_to(base))
            if entry["type"] == "dir":
                dirs.add(name)
                pending.append(path)
            elif entry["type"] == "file":
                files[name] = entry["size"]
            else:
                raise ValueError(f"symlink or special Globus entry: {path}")
    return files, dirs


def verify_tasks(tasks, endpoint, base, files):
    covered = set()
    for task in tasks:
        task = str(UUID(task))
        info = globus("task", "show", task)
        check(info["type"] == "TRANSFER" and info["status"] == "SUCCEEDED"
              and info["destination_endpoint_id"] == endpoint and info["verify_checksum"] is True
              and info["subtasks_skipped_errors"] == 0, f"task {task}: destination, status or checksum setting mismatch")
        for record in globus("task", "show", "--successful-transfers", task)["DATA"]:
            path = PurePosixPath(record["destination_path"])
            if base not in path.parents:
                continue
            name = str(path.relative_to(base))
            check(name in files, f"task {task}: unplanned destination file {name}")
            expected = files[name]
            check(record["size"] == expected["bytes"] and record["checksum_algorithm"] == "SHA256"
                  and record["checksum"] == expected["sha256"], f"task {task}: size or SHA-256 mismatch for {name}")
            covered.add(name)
    same("files with successful transfer-time SHA-256 evidence", files, covered)
