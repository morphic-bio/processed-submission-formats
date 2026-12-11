"""Expand a MorPhiC handoff plan into its exact release-relative inventory."""
import json
import re
from pathlib import Path, PurePosixPath

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
# Job, staging and transfer records that past uploads carried inside packages; they belong in the run record.
RUN_RECORD = re.compile(r"globus|nohup|manifest_row|^(transfer|upload|staged|skipped)_|^complete$|\.(pid|lock|ok|done)$",
                        re.IGNORECASE)
# Y-chromosome products (docs/package.md#y-chromosome-policy). Reads split off the Y chromosome carry a `Y` token
# and the remaining reads a `noY` token. Read files without `noY` hold every read, Y-chromosome reads included.
Y_READS = re.compile(r"(^|[_./-])Y([_./-]|$)")
NO_Y = re.compile(r"(^|[_./-])noY([_./-]|$)")
READ_FILE = re.compile(r"\.(bam|cram|sam|fastq|fq)(\.(gz|bai|crai|csi))?$|\.(bai|crai|csi)$", re.IGNORECASE)
Y_POLICIES = ("removed", "none")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def token(value):
    check(isinstance(value, str) and TOKEN.fullmatch(value), f"invalid name: {value!r}")
    return value


def relative(value):
    check(isinstance(value, str), "path must be text")
    for part in value.split("/"):
        token(part)
    return value


def deliverable(value):
    relative(value)
    check(not any(RUN_RECORD.search(part) for part in value.split("/")),
          f"run or transfer record declared; keep it in the run record, outside the package: {value}")
    return value


def read_json(path):
    def unique(pairs):
        data = {}
        for key, value in pairs:
            check(key not in data, f"duplicate JSON key: {key}")
            data[key] = value
        return data
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def fields(obj, required):
    check(isinstance(obj, dict) and set(obj) == set(required),
          f"expected fields {', '.join(sorted(required))}, found {list(obj) if isinstance(obj, dict) else obj!r}")


def items(value, label):
    check(isinstance(value, list), f"{label} must be a list")
    return value


def inventory(plan):
    fields(plan, ("assay", "dataset", "scope", "base_release", "units", "workbook",
                  "readsets", "additional_files", "additional_dirs"))
    assay = token(plan["assay"])
    profile = read_json(TEMPLATES / assay / "layout.json")
    dataset = token(plan["dataset"])
    scope = plan["scope"]
    check(scope in ("full", "raw", "processed"), "scope must be full, raw or processed")
    check(isinstance(plan["base_release"], str) and
          (bool(plan["base_release"].strip()) if scope == "processed" else plan["base_release"] == ""),
          "give the base release locator for a processed packet only")
    files, dirs, reads, libraries = set(), set(), {}, set()
    permitted = set()
    trees = set()
    if scope != "raw":
        trees.add(PurePosixPath("analysis_DifferentialGeneExpression_DRACC"))

    def add(path):
        relative(path)
        check(path not in files, f"duplicate file: {path}")
        files.add(path)

    def add_outputs(values, paths):
        for name in paths:
            add(name.format(**values))

    units = items(plan["units"], "units")
    check(units, "declare at least one unit")
    seen_units = set()
    owners = []
    for unit in units:
        fields(unit, [*profile["fields"], "libraries", "y_policy"])
        values = {key: token(unit[key]) for key in profile["fields"]}
        check(values["unit"] not in seen_units, f"duplicate unit: {values['unit']}")
        seen_units.add(values["unit"])
        check(unit["y_policy"] in Y_POLICIES, f"y_policy of unit {values['unit']} must be removed or none")
        owner = {"policy": unit["y_policy"], "values": values, "dirs": set(), "records": set(), "trees": set()}
        owners.append(owner)
        member_ids = [token(v) for v in items(unit["libraries"], "libraries")]
        check(member_ids and len(set(member_ids)) == len(member_ids), "supply distinct library IDs per unit")
        libraries.update(member_ids)
        for tree in profile.get("supplement_trees", []):
            raw_tree = tree.startswith("source/")
            if (raw_tree and scope != "processed") or (not raw_tree and scope != "raw"):
                trees.add(PurePosixPath(tree.format(**values)))
        if scope != "raw":
            add_outputs(values, profile["unit_files"])
            permitted.update(p.format(**values) for p in profile["unit_dirs"])
            owner["records"] = {p.format(**values) for p in profile.get("y_removed_files", [])}
            owner["trees"] = {PurePosixPath(p.format(**values)) for p in profile.get("y_removed_trees", [])}
            trees.update(owner["trees"])
            owner["dirs"] = owner["trees"] | {PurePosixPath(p.format(**values)) for p in profile["unit_dirs"] +
                                              [t for t in profile.get("supplement_trees", []) if "{" in t]}
    if scope != "raw":
        add_outputs({}, profile["shared_files"])
        permitted.update(profile["shared_dirs"])
    readsets = items(plan["readsets"], "readsets")
    if scope != "processed":
        workbook = token(plan["workbook"])
        check(workbook.endswith(".xlsx"), "workbook must end in .xlsx")
        add("metadata/" + workbook)
        permitted.add("metadata")
        check(readsets, "declare raw readsets")
        raw_libraries = set()
        for group in readsets:
            fields(group, ("library", "layout", "indexes", "pattern"))
            library = token(group["library"])
            raw_libraries.add(library)
            layout = group["layout"]
            check(layout in ("single", "paired"), "read layout must be single or paired")
            indexes = items(group["indexes"], "indexes")
            check(all(i in ("I1", "I2") for i in indexes) and len(set(indexes)) == len(indexes),
                  "indexes must be distinct I1/I2 tokens")
            pattern = group["pattern"]
            check(isinstance(pattern, str) and pattern.count("{read}") == 1 and
                  re.search(r"(^|[_.-])\{read\}(_[0-9]{3})?\.(?:fastq|fq)\.gz$", pattern),
                  f"expected delimited {{read}} token and compressed FASTQ suffix: {pattern}")
            for read in (["R1", "R2"] if layout == "paired" else ["R1"]) + indexes:
                name = token(pattern.replace("{read}", read))
                add("source/" + name)
                reads[name] = (library, read)
        check(raw_libraries == libraries, f"library IDs differ between units and readsets: {sorted(raw_libraries ^ libraries)}")
    else:
        check(plan["workbook"] == "" and not readsets, "processed packets reference their base metadata and reads")

    def allowed_parent(directory):
        return str(directory) in permitted or directory in trees or bool(trees.intersection(directory.parents))

    def y_rule(name):
        """Apply the Y policy of the unit whose folder holds the path; outside unit folders, every unit's."""
        path = PurePosixPath(name)
        mine = [o for o in owners if o["dirs"].intersection({path, *path.parents})]
        found = mine or owners
        policies = {o["policy"] for o in found}
        masked = name  # a unit's own names, such as a target, are not product tokens
        for value in sorted({v for o in found for v in o["values"].values()}, key=len, reverse=True):
            masked = re.sub(rf"(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])", "U", masked)
        check(not Y_READS.search(masked), f"Y-chromosome reads declared: {name}; packages carry no Y-positive files")
        no_y = bool(NO_Y.search(masked))
        record = (name in set().union(*(o["records"] for o in found)) or
                  any(o["trees"].intersection({path, *path.parents}) for o in found))
        check(not (no_y or record) or "removed" in policies, "Y-removal product declared " +
              ("in a unit whose y_policy is none" if mine else "where no unit has y_policy removed") + f": {name}")
        check(no_y or not READ_FILE.search(path.name) or "removed" not in policies, "read file without noY declared " +
              ("in a unit whose y_policy is removed" if mine else "outside unit folders in a package with a Y-removed unit") +
              f": {name}; read files without noY include Y-chromosome reads")

    for name in items(plan["additional_files"], "additional_files"):
        path = PurePosixPath(deliverable(name))
        check(allowed_parent(path.parent), f"unsupported additional file directory: {path.parent}")
        if name.endswith((".fastq.gz", ".fq.gz")):
            check(path.parts[0] not in ("metadata", "source"), "declare raw FASTQs in readsets")
        y_rule(name)
        add(name)
    for name in items(plan["additional_dirs"], "additional_dirs"):
        deliverable(name)
        check(allowed_parent(PurePosixPath(name)) or (name == "filtered" and scope != "raw"),
              f"unsupported explicit directory: {name}")
        y_rule(name)
        check(name not in dirs, f"duplicate explicit directory: {name}")
        dirs.add(name)
    for name in files | dirs:
        dirs.update(str(p) for p in PurePosixPath(name).parents if str(p) != ".")
    check(not files & dirs, "same path used as file and directory")
    check(len({p.casefold() for p in files | dirs}) == len(files | dirs), "case-folding path collision")
    return dataset, files, dirs, reads


def before_handoff(path):
    """Bullet items of a document's Before handoff section, one per line."""
    _, found, section = Path(path).read_text(encoding="utf-8").partition("\n## Before handoff\n")
    check(found, f"{path}: no Before handoff section")
    items = [line[2:].strip() for line in section.partition("\n## ")[0].splitlines() if line.startswith("- ")]
    check(items, f"{path}: Before handoff lists no items")
    return items


def checklist(assay):
    """Items for every package, from docs/package.md, then the assay page's own."""
    return {"All packages": before_handoff(TEMPLATES.parent / "docs" / "package.md"),
            assay: before_handoff(TEMPLATES / token(assay) / "README.md")}


def checklist_form(dataset, assay):
    """Blank Before handoff form for one package; precheck.py reads the completed copy."""
    lines = [f"# Before handoff: {dataset}", "",
             "Tick each item, write its evidence on the Evidence: line under it and name the reviewer.", "",
             "Reviewed by:"]
    for heading, items in checklist(assay).items():
        lines += ["", f"## {heading}", ""]
        for item in items:
            lines += [f"- [ ] {item}", "  Evidence:"]
    return "\n".join(lines) + "\n"


def tree(dataset, files, dirs):
    """Lines of the printed inventory: the root, then every path with directories marked."""
    return [dataset + "/"] + ["  " + p + ("/" if p in dirs else "") for p in sorted(files | dirs)]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--checklist", action="store_true", help="print the blank Before handoff form instead of the tree")
    args = parser.parse_args()
    try:
        plan = read_json(args.plan)
        dataset, files, dirs, _ = inventory(plan)
        if args.checklist:
            print(checklist_form(dataset, plan["assay"]), end="")
        else:
            print("\n".join(tree(dataset, files, dirs)))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
