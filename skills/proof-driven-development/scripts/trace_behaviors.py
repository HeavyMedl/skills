#!/usr/bin/env python3
"""Trace a behavior catalog to tests and code, in both directions.

Reads a Markdown catalog (see references/behavior-catalog.md), the tests that
cite it, from JUnit XML reports or source files, and the @behavior annotations
in code. Standard library only.

Exit codes: 0 when the trace holds, 1 on findings, 2 on bad usage.
"""

import argparse
import glob
import re
import sys
from xml.etree import ElementTree
from dataclasses import dataclass, field
from pathlib import Path

ID = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)*-\d+"
HEADING = re.compile(rf"^### +({ID})\b *(.*)$")
LIKELY_HEADING = re.compile(
    r"^#{2,6} +[A-Za-z][A-Za-z0-9]*(?:[-_][A-Za-z0-9]+)*[-_]\d+\b"
)
# "@behavior CTX-02 CTX-03@2", in any language's comment.
ANNOTATION = re.compile(
    rf"@behavior((?:[ \t,]+{ID}(?:@\d+)?(?![\w-]))+)", re.IGNORECASE
)
ANNOTATED_ID = re.compile(rf"({ID})(?:@(\d+))?", re.IGNORECASE)
CODE = None  # The place of an annotation, where a test has a layer.
FIELD = re.compile(r"^- \*\*([A-Za-z]+):\*\* *(.*)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
STATUSES = ("proposed", "active", "retired")
REQUIRED = ("behavior", "proof", "source")
LONG_BEHAVIOR = 300


@dataclass
class Entry:
    id: str
    line: int
    fields: dict = field(default_factory=dict)

    @property
    def status(self):
        words = self.fields.get("status", "active").split()
        return words[0].strip(".,:;()").lower() if words else ""

    @property
    def revision(self):
        text = self.fields.get("revision", "1")
        return int(text) if re.fullmatch(r"[1-9]\d*", text) else None

    def modules(self):
        names = [n.strip(" `") for n in self.fields.get("module", "").split(",")]
        return [name for name in names if name]

    def proofs(self):
        """Return the declared test layers, and the other kinds of evidence."""
        parts = []
        for raw in self.fields.get("proof", "").split(","):
            part = raw.strip()
            if " " in part and ":" not in part and parts and ":" in parts[-1]:
                parts[-1] += f", {part}"  # A comma inside the evidence's detail.
            elif part.strip(" `"):
                parts.append(part)
        parts = [part.strip(" `") for part in parts]
        return (
            [part for part in parts if ":" not in part],
            [part for part in parts if ":" in part],
        )


def next_fence(fence, marker):
    """Return the open code fence after a line, or None outside one."""
    if marker is None:
        return fence
    if fence is None:
        return marker[1]
    return None if marker[1].startswith(fence) else fence


def read_catalog(text):
    """Parse entries. Return them by ID, with any format findings."""
    entries, findings = {}, []
    current, last_field, fence = None, None, None
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if marker or fence:
            fence = next_fence(fence, marker)
            continue
        heading = HEADING.match(line)
        if heading:
            current, last_field = Entry(heading[1], number), None
            if current.id in entries:
                findings.append(f"line {number}: {current.id} is defined twice")
            else:
                entries[current.id] = current
        elif line.startswith("#"):
            current = None
            if LIKELY_HEADING.match(line):
                findings.append(
                    f"line {number}: write an entry heading as '### ABC-12 Title'"
                )
        elif current and FIELD.match(line):
            name, value = FIELD.match(line).groups()
            last_field = name.lower()
            current.fields[last_field] = value.strip()
        elif current and last_field and line.startswith("  ") and line.strip():
            joined = f"{current.fields[last_field]} {line.strip()}"
            current.fields[last_field] = joined.strip()
        else:
            last_field = None
    return entries, findings


def check_entries(entries):
    findings = []
    for entry in entries.values():
        where = f"line {entry.line}: {entry.id}"
        for name in REQUIRED:
            if not entry.fields.get(name):
                findings.append(f"{where} needs a {name.capitalize()} field")
        if entry.status not in STATUSES:
            findings.append(f"{where} needs a status of {', '.join(STATUSES)}")
        if entry.revision is None:
            findings.append(f"{where} needs a whole-number revision from 1")
        for other in entry.proofs()[1]:
            kind, detail = other.split(":", 1)
            if not kind.strip() or not detail.strip():
                findings.append(f"{where} has incomplete evidence: '{other}'")
    return findings


def citation_pattern(entries):
    """Match CTX-02, CTX-02@2, ctx_02 and ctx_02_r2, for known prefixes only."""
    prefixes = sorted({id_.rsplit("-", 1)[0] for id_ in entries}, key=len, reverse=True)
    names = "|".join(prefix.replace("-", "[-_]") for prefix in prefixes)
    return re.compile(
        # Not inside another word or ID; a test_ or Test prefix is allowed.
        rf"(?:(?<![A-Za-z0-9_-])|(?<=(?<![A-Za-z0-9])(?-i:test_|Test_))"
        rf"|(?<=(?<![A-Za-z0-9])(?-i:test|Test)))({names})([-_])(\d+)"
        r"(?:(?-i:@|_r)(\d+))?(?![0-9])",
        re.IGNORECASE,
    )


def catalog_id(prefix, number, ids):
    """Return the ID, spelled as the catalog spells it. Digits must match."""
    return f"{prefix.upper().replace('_', '-')}-{number}"


def find_citations(text, pattern, ids):
    """Return the (ID, revision) pairs a test cites.

    An uppercase hyphenated form, such as CTX-02, always counts, so a typo in
    its number is reported. A snake form, such as ctx_02, counts only when it
    names a catalog entry, so test_cart_10_items is not read as a citation.
    """
    found = []
    for match in pattern.finditer(text):
        prefix, separator, number, revision = match.groups()
        id_ = catalog_id(prefix, number, ids)
        explicit = re.fullmatch(r"[A-Z0-9-]+-\d+", match.group(0).split("@")[0])
        if separator == "-" and not explicit:
            continue  # A hyphen form must be uppercase.
        if explicit or id_ in ids:
            found.append((id_, int(revision or 1)))
    return found


def find_annotations(text, ids):
    """Return the (ID, revision) pairs that @behavior comments name."""
    return [
        (catalog_id(*id_.rsplit("-", 1), ids), int(revision or 1))
        for names in ANNOTATION.findall(text)
        for id_, revision in ANNOTATED_ID.findall(names)
    ]


def read_junit(path):
    """Return the names of the tests that ran and passed."""
    names = []
    for case in ElementTree.parse(path).getroot().iter("testcase"):
        if not any(
            case.find(tag) is not None for tag in ("failure", "error", "skipped")
        ):
            names.append(case.get("name", ""))
    return names


def trace(entries, citations, require_code=False):
    """Compare entries with (layer, place, ID, revision) citations.

    Return the findings, and the proof missing for each active entry.
    """
    findings, proven = [], set()
    for layer, place, id_, revision in citations:
        entry = entries.get(id_)
        if entry is None:
            findings.append(f"{place}: {id_} is not in the catalog")
        elif entry.status == "retired":
            findings.append(f"{place}: {id_} is retired")
        elif entry.revision is not None and revision != entry.revision:
            findings.append(
                f"{place}: cites {id_} revision {revision}, "
                f"but the catalog has revision {entry.revision}"
            )
        else:
            proven.add((id_, layer))
    unproven = {}
    for entry in entries.values():
        if entry.status == "active":
            missing = [x for x in entry.proofs()[0] if (entry.id, x) not in proven]
            if missing:
                unproven[entry.id] = missing
            if require_code and (entry.id, CODE) not in proven:
                findings.append(f"{entry.id} has no @behavior annotation in code")
    return sorted(set(findings)), unproven


def check_modules(entries, citations, modules):
    """Check that each active entry has a known module, and its code is there.

    modules maps a module's name to the set of its files.
    """
    findings = []
    for entry in entries.values():
        if entry.status != "active":
            continue
        where = f"line {entry.line}: {entry.id}"
        if not entry.modules():
            findings.append(f"{where} needs a Module field")
        for name in entry.modules():
            if name not in modules:
                findings.append(f"{where} names an unknown module: {name}")
    for layer, place, id_, _ in citations:
        names = entries[id_].modules() if id_ in entries else []
        known = [name for name in names if name in modules]
        if (
            layer is CODE
            and known
            and not any(Path(place).resolve() in modules[name] for name in known)
        ):
            findings.append(
                f"{place}: {id_} belongs to {', '.join(known)}, not this file"
            )
    return sorted(set(findings))


def parse_source(value):
    name, separator, path = value.partition("=")
    if not (separator and name.strip() and path.strip()):
        raise argparse.ArgumentTypeError(f"expected NAME=GLOB, got '{value}'")
    return name.strip(), path.strip()


def collect(sources, reader, find, parser):
    """Return the (layer, place, ID, revision) citations in the sources."""
    citations = []
    reports = {}
    for layer, path in sources:
        files = [
            f for f in sorted(glob.glob(path, recursive=True)) if Path(f).is_file()
        ]
        if not files:
            parser.error(f"no files match {path}")
        for name in files:
            try:
                if reader is read_junit:
                    previous = reports.setdefault(Path(name).resolve(), layer)
                    if previous != layer:
                        parser.error(
                            f"{name} assigned to {previous} and {layer}. "
                            "Generate separate JUnit reports per layer."
                        )
                texts = reader(name)
            except (OSError, UnicodeDecodeError, ElementTree.ParseError) as error:
                parser.error(f"cannot read {name}: {error}")
            for text in texts:
                citations += [(layer, name, *found) for found in find(text)]
    return citations


def read_source(path):
    return [Path(path).read_text(encoding="utf-8")]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("catalog", type=Path)
    parser.add_argument(
        "--junit",
        action="append",
        default=[],
        type=parse_source,
        metavar="LAYER=GLOB",
        help="JUnit XML reports; counts passed tests only",
    )
    parser.add_argument(
        "--tests",
        action="append",
        default=[],
        type=parse_source,
        metavar="LAYER=GLOB",
        help="test source files; counts any mention, even in a comment",
    )
    parser.add_argument(
        "--code",
        action="append",
        default=[],
        metavar="GLOB",
        help="source files; checks the IDs that @behavior annotations name",
    )
    parser.add_argument(
        "--require-code",
        action="store_true",
        help="fail on an active entry that no @behavior annotation names",
    )
    parser.add_argument(
        "--module",
        action="append",
        default=[],
        type=parse_source,
        metavar="NAME=GLOB",
        help="a module's files; checks each entry's Module field, and that "
        "its annotated code is in that module",
    )
    parser.add_argument(
        "--max-unproven",
        type=int,
        default=0,
        metavar="N",
        help="allow N active entries without full proof, while adopting",
    )
    args = parser.parse_args(argv)
    if not (args.junit or args.tests):
        parser.error("give at least one --junit or --tests source")
    if args.require_code and not args.code:
        parser.error("--require-code needs a --code source")
    try:
        entries, findings = read_catalog(args.catalog.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"cannot read the catalog: {error}")
    if not entries:
        parser.error(f"{args.catalog} has no entries such as '### ABC-12 Title'")

    findings += check_entries(entries)
    pattern = citation_pattern(entries)

    def cited(text):
        return find_citations(text, pattern, entries)

    def annotated(text):
        return find_annotations(text, entries)

    citations = collect(args.junit, read_junit, cited, parser)
    citations += collect(args.tests, read_source, cited, parser)
    citations += collect(
        [(CODE, path) for path in args.code], read_source, annotated, parser
    )
    trace_findings, unproven = trace(entries, citations, args.require_code)
    findings += trace_findings
    if args.module:
        findings += check_modules(entries, citations, read_modules(args, parser))
    return report(entries, findings, unproven, args)


def read_modules(args, parser):
    """Map each module's name to the set of its files."""
    modules = {}
    for name, path in args.module:
        files = {Path(f).resolve() for f in glob.glob(path, recursive=True)}
        if not files:
            parser.error(f"no files match {path}")
        modules.setdefault(name, set()).update(files)
    return modules


def report(entries, findings, unproven, args):
    """Print the results. Return the exit code."""
    active = [entry for entry in entries.values() if entry.status == "active"]
    for finding in findings:
        print(f"error: {finding}")
    allowed = len(unproven) <= args.max_unproven
    for id_, layers in unproven.items():
        label = "gap" if allowed else "error"
        print(f"{label}: {id_} has no valid citation in: {', '.join(layers)}")
    for entry in active:
        for other in entry.proofs()[1]:
            print(
                f"note: {entry.id} relies on evidence this script cannot check: {other}"
            )
        if len(entry.fields.get("behavior", "")) > LONG_BEHAVIOR:
            print(f"note: {entry.id} is long; check that it holds one behavior")
    if args.tests:
        print(
            "note: --tests counts any mention of an ID, even in a comment or a "
            "skipped test; use --junit to count passed tests"
        )
    if len(unproven) < args.max_unproven:
        print(f"note: lower --max-unproven to {len(unproven)}")
    print(
        f"{len(active)} active entries, {len(unproven)} without full test proof, "
        f"{len(findings)} other findings"
    )
    return 1 if findings or not allowed else 0


if __name__ == "__main__":
    sys.exit(main())
