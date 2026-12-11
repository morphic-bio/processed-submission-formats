# Assay page format

Each `templates/<assay>/` directory holds three files that change together. `layout.json` is what the checker enforces. `plan.json` is a synthetic example plan. `README.md` is the assay page: what a person or an agent reads before filling a plan for that submission type.

Every assay page has the sections below, in this order, with these exact headings. `tests/test_protocols.py` reads this table and fails if a page's `##` headings differ. It also fails if a page omits the template's `assay` value, a unit field or a path pattern from `layout.json`, if its example tree differs from the `scripts/layout.py` output for `plan.json`, or if its Before handoff section has no items.

| Heading | Contents |
| --- | --- |
| `# <Assay> · <variant>` | The title, then one or two sentences: whose layout this is and what one package holds. |
| `## At a glance` | A table giving the plan's `assay` value, what one unit is, the unit fields, the libraries listed for each unit, the example plan's scope and `y_policy`, and the reference release: contributor, month and packet, without the dataset name. |
| `## Package layout` | The core paths required for each unit and once per package, with their scopes. Then the directories that accept declared files directly, the supplement trees that accept them at any depth, and any empty directory seen in releases. Copy patterns from `layout.json` verbatim, in backticks. |
| `## Products` | A table of what one unit and one package hold: path, format, contents and when each is present: required, optional, or only for a unit whose `y_policy` is `removed` or `none`. Mark products seen only in a submission. Then a short paragraph on what the [Y-chromosome policy](package.md#y-chromosome-policy) changes for this assay, giving any `y_removed_files` and `y_removed_trees` patterns from `layout.json` verbatim. |
| `## Naming and content` | How units and products are named, which optional products exist, and what must be recorded about each product (read or cell population, reference, software and version). |
| `## Raw reads and metadata` | Read naming, index reads, the unit-to-library mapping and workbook points for this assay. For a processed-only example, say which base the packet relies on. |
| `## Example` | The `layout.py` command for the template's `plan.json` and its exact output in a `text` block. |
| `## Before handoff` | Assay-specific points a person must confirm that the scripts cannot check, one bullet line each, written as statements that are true when the package is ready. `layout.py --checklist` puts them after the items for every package in [package.md](package.md#before-handoff), and `precheck.py` requires each to be ticked with evidence. |
| `## Not covered` | Observed variants and records that this template does not validate. Each needs its own reviewed mapping or its own published paths. |
| `## Evidence` | What the reference release showed, without dataset, unit or collection names, linked to the [evidence summary](evidence.md). The exact paths and submission records stay in the private evidence register. |

## Writing rules

- Describe what the checker enforces and what the release shows. Link to the [naming and package rules](package.md) for rules that apply to every assay instead of restating them.
- This repository is public. Use synthetic identifiers in plans and example trees, and describe releases by contributor, month and layout. Keep dataset, unit and gene names, collection IDs, local paths and submission records in the private evidence register.
- Keep claims to what a live release, a submission record or the checker establishes. Where neither settles a point, say it is not established.
- Changing a Before handoff item invalidates forms already filled for that assay; precheck then asks for a new form.
- When a layout changes, update `layout.json`, `plan.json`, the assay page, the evidence summary and the tests in one commit, and the private evidence register with them. Keep earlier names and plans reproducible.

## Adding a submission type

Copy the closest template directory, rename it, and replace every section of the copied page. Run `python3 -m unittest discover -s tests -v` and `git diff --check`. The round-trip test counts the templates, so update its count in the same change.
