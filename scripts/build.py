"""Make every entry of the library from its sources, and the catalog from what was made.

``sources/<source>.json`` says everything about a source: the files with their address, byte count and SHA-256, the
terms read at its own site, what to cite, and the entries made of it (CONTRIBUTING.md, "Add a source"). From these:

    python scripts/build.py fetch      # download what is not there yet, one file at a time, each checked
    python scripts/build.py build      # make the entries, their LICENSE.txt, library.json and the README's table
    python scripts/build.py check      # make them again and compare: nothing is written, exit 1 on a difference
    python scripts/build.py measure URL    # the byte count and SHA-256 to write into a source's file

``--entry ID`` (repeatable) builds or checks some entries only; the others' part of the catalog stays as it is.
Downloads go to ``--source-dir`` (default: ``$CELLUCID_LIBRARY_SOURCES``, else ``.downloads/`` here, which Git
ignores). A source whose address does not keep its bytes is held in ``sources/held/`` and never downloaded.

A published version is never written again: a build that would give one other content stops, and the new content needs
a new version. The content's SHA-256 is its identity, so a file is left as it stands when only its compression would
differ. Only the standard library is used.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import lzma
import os
import struct
import sys
import textwrap
import time
import urllib.request
import zlib
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from recipes import RECIPES, Built

ROOT = Path(__file__).resolve().parent.parent
# The order of the sources is the order of the catalog, and of the lists the app shows.
SOURCES = (
    "msigdb", "progeny", "collectri", "liana", "cellphonedb", "celltypist", "ihbca", "bts", "maer", "gene-names",
    "gene-positions", "hcop",
)
# Each kind of file, in the README's order: its extension, and what the README calls entries of it.
KINDS = {
    "gene-sets": ("gmt", "Gene sets"),
    "network": ("tsv", "Networks"),
    "ligand-receptor": ("tsv", "Ligand and receptor pairs"),
    "celltypist-model": ("json", "Cell type models"),
    "gene-names": ("tsv", "Gene names"),
    "gene-aliases": ("tsv", "Common names of genes"),
    "gene-positions": ("tsv", "Gene positions"),
    "orthologs": ("tsv", "Orthologs"),
}
# A plain client: a request says nothing about who asks.
USER_AGENT = "library-build"
PAUSE_SECONDS = 1.0
README_BEGIN = "<!-- BEGIN entries (written by scripts/build.py) -->"
README_END = "<!-- END entries -->"


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class Library:
    """The sources' files read together: every name (of a file, of terms, of a citation, of an entry) is used once."""

    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        self.files: dict[str, dict] = {}
        self.terms: dict[str, dict] = {}
        self.citations: dict[str, dict] = {}
        self.entries: dict[str, dict] = {}
        for source in SOURCES:
            record = json.loads((root / "sources" / f"{source}.json").read_text(encoding="utf-8"))
            for kind in ("files", "terms", "citations"):
                shared = getattr(self, kind)
                for key, value in record[kind].items():
                    if key in shared:
                        raise ValueError(f"sources/{source}.json names {key} again, of {kind}.")
                    shared[key] = value
            for entry in record["entries"]:
                if entry["id"] in self.entries:
                    raise ValueError(f"sources/{source}.json names the entry {entry['id']} again.")
                self.entries[entry["id"]] = entry

    def path(self, entry: dict) -> str:
        """Where the entry's newest version is, below ``library/``."""
        return f"{entry['id']}/{entry['version']}/{entry['id']}.{KINDS[entry['kind']][0]}.gz"


@dataclass
class Sources:
    """The bytes of the sources' files, each checked against its record before anything reads it."""

    library: Library
    directory: Path

    def place(self, name: str) -> Path:
        held = self.library.files[name].get("held")
        return self.library.root / held if held else self.directory / name

    def read(self, name: str) -> bytes:
        record = self.library.files[name]
        path = self.place(name)
        if not path.is_file():
            raise FileNotFoundError(f"{path} is not there: run `python scripts/build.py fetch`.")
        content = path.read_bytes()
        if path.suffix == ".xz" and not name.endswith(".xz"):
            content = lzma.decompress(content)
        if (len(content), sha256(content)) != (record["bytes"], record["sha256"]):
            raise ValueError(f"{path} holds other bytes than its record in sources/ says.")
        return content

    def make(self, entry: dict) -> Built:
        inputs = {role: self.read(name) for role, name in entry["inputs"].items()}
        return RECIPES[entry["recipe"]](inputs, entry)


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=120) as answer:
        return answer.read()


def compress(content: bytes) -> bytes:
    """``content`` as a gzip file that names no time, no file and no system."""
    packer = zlib.compressobj(9, zlib.DEFLATED, -zlib.MAX_WBITS)
    body = packer.compress(content) + packer.flush()
    return b"\x1f\x8b\x08\0\0\0\0\0\x02\xff" + body + struct.pack("<II", zlib.crc32(content), len(content) & 0xFFFFFFFF)


def licence_of(library: Library, entry: dict) -> dict:
    """The entry's licence for the catalog, with what a composed resource is made of."""
    terms = library.terms[entry["license"]]
    licence = {"name": terms["license"], "url": terms["url"]}
    if "holder" in terms:
        licence["holder"] = terms["holder"]
    if "parts" in entry:
        licence["parts"] = [
            {"name": part["name"], "license": part["license"], "url": part["page"]}
            for part in (library.terms[key] for key in entry["parts"])
        ]
    return licence


def citation_of(library: Library, entry: dict) -> dict:
    """What to cite, in one text, each work with its own address; the entry's address is the first one's."""
    cited = [library.citations[key] for key in entry["cite"]]
    return {"text": "; ".join(f"{work['text']} {work['url']}" for work in cited), "url": cited[0]["url"]}


def licence_file(library: Library, terms: dict) -> Path:
    """The text of the licence some terms name, by its SPDX name; terms that are no known licence have none."""
    return library.root / "licenses" / f"{terms['license']}.txt"


def licence_text(library: Library, entry: dict, built: Built) -> str:
    """The entry's LICENSE.txt: whose work it is and on what terms, what was changed, and the licence itself."""

    def said(text: str, indent: str = "") -> str:
        return textwrap.fill(
            text, 100, initial_indent=indent, subsequent_indent=" " * len(indent), break_long_words=False,
            break_on_hyphens=False,
        )

    terms = library.terms[entry["license"]]
    lines = [
        f"{entry['title']}, {entry['organism']}, version {entry['version']}",
        library.path(entry),
        "",
        "These terms hold for this folder only. Every folder of the library has its own.",
        "",
        f"LICENCE: {terms['license']} ({terms['url']})",
        "",
        said(terms["notice"]),
    ]
    named = [library.terms[key] for key in
             dict.fromkeys([entry["license"], *entry.get("parts", ()), *entry.get("uses", ())])]
    if asks := [part["commercial"] for part in named if "commercial" in part]:
        lines += ["", "COMMERCIAL USE", ""]
        lines += [said(f"{ask[0].upper()}{ask[1:]}", "- ") for ask in asks]
    lines += ["", "WHAT THE TERMS SAY"]
    for part in named:
        lines += [
            "",
            said(f"{part['name']}: {part['license']} ({part['url']})", "- "),
            said(f"{part['record'] + ': ' if 'record' in part else ''}\"{part['sentence']}\"", "  "),
            said(f"{part['page']}, read on {part['read']}", "  "),
            said(f"Allows: {part['allows']}", "  "),
        ]
        if part["license"] != terms["license"] and licence_file(library, part).is_file():
            lines.append(f"  Its text: licenses/{part['license']}.txt of this repository")
        if "note" in part:
            lines.append(said(part["note"], "  "))
    lines += ["", "PLEASE CITE", ""]
    lines += [said(f"{work['text']} {work['url']}", "- ") for work in (library.citations[key] for key in entry["cite"])]
    if "citeParts" in entry:
        lines += ["", "Its sources ask to be cited too:", ""]
        lines += [said(f"{work['text']} {work['url']}", "- ")
                  for work in (library.citations[key] for key in entry["citeParts"])]
    lines += ["", "MADE FROM", ""]
    for name in entry["inputs"].values():
        record = library.files[name]
        lines += [
            said(f"{name}: {record['what']}", "- "),
            f"  {record['url']}",
            f"  {record['bytes']} bytes, SHA-256 {record['sha256']}",
        ]
    lines += ["", "WHAT WAS CHANGED", ""]
    lines += [said(change, "- ") for change in built.changes]
    lines += [
        "",
        said(
            "The file is given as it is, without warranty of any kind. Its authors have not reviewed it and do not "
            "endorse this library or Cellucid."
        ),
        "",
    ]
    if licence_file(library, terms).is_file():
        lines += ["=" * 100, "", licence_file(library, terms).read_text(encoding="utf-8").strip("\n"), ""]
    return "\n".join(lines)


def catalog_entry(library: Library, entry: dict, versions: list[dict]) -> dict:
    described = {key: entry[key] for key in ("id", "kind", "title", "organism", "genes")}
    described |= {
        "license": licence_of(library, entry),
        "citation": citation_of(library, entry),
        "source": entry["source"],
    }
    described |= {key: entry[key] for key in ("madeFrom", "facts") if key in entry}
    return described | {"versions": versions}


def as_json(document: object) -> str:
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def size(count: int) -> str:
    return f"{count / 1e6:.1f} MB" if count >= 999_500 else f"{max(1, round(count / 1e3))} kB"


def readme_table(catalog: dict) -> str:
    """The README's tables of the entries, one a kind, from the catalog."""
    lines = [README_BEGIN]
    for kind, (_, heading) in KINDS.items():
        lines += [
            "",
            f"### {heading}",
            "",
            "| Entry | What it is | Version | Holds | Download | Licence |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for entry in catalog["entries"]:
            if entry["kind"] != kind:
                continue
            newest = entry["versions"][0]
            about = f": {entry['facts']['about']}" if "facts" in entry else ""
            holds = ", ".join(f"{count:,} {what}" for what, count in newest["counts"].items())
            parts = entry["license"].get("parts")
            licence = f"[{entry['license']['name']}](library/{newest['path'].rsplit('/', 1)[0]}/LICENSE.txt)"
            lines.append(
                f"| `{entry['id']}` | {entry['title']}, {entry['organism']}{about} | {newest['version']} | {holds} | "
                f"{size(newest['bytes'])} | {licence}{f', {len(parts)} parts' if parts else ''} |"
            )
    return "\n".join([*lines, "", README_END])


def with_table(readme: str, catalog: dict) -> str:
    before, rest = readme.split(README_BEGIN)
    return before + readme_table(catalog) + rest.split(README_END)[1]


def read_catalog(root: Path) -> dict:
    path = root / "library" / "library.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema": 1, "entries": []}


def make_all(library: Library, sources: Sources, chosen: list[str]) -> dict[str, bytes]:
    """What the library's files must hold, by path: the chosen entries made now, the others as the catalog has them."""
    published = {entry["id"]: entry for entry in read_catalog(library.root)["entries"]}
    if gone := published.keys() - library.entries.keys():
        raise ValueError(f"The catalog has entries no source names: {', '.join(sorted(gone))}.")
    files: dict[str, bytes] = {}
    entries = []
    for key, entry in library.entries.items():
        before = published.get(key, {"versions": []})["versions"]
        if key not in chosen:
            if before:
                entries.append(published[key])
            continue
        built = sources.make(entry)
        path = library.path(entry)
        packed = compress(built.content)
        place = library.root / "library" / path
        if place.is_file():
            if gzip.decompress(place.read_bytes()) != built.content:
                raise ValueError(
                    f"{path} is published with other content, and a published version is never changed: give the "
                    f"entry a new version in sources/ (CONTRIBUTING.md, \"Versions\")."
                )
            packed = place.read_bytes()
        version = {
            "version": entry["version"],
            "path": path,
            "bytes": len(packed),
            "sha256": sha256(built.content),
            "counts": built.counts,
        }
        entries.append(catalog_entry(
            library, entry, [version, *(old for old in before if old["version"] != entry["version"])]
        ))
        files[f"library/{path}"] = packed
        files[f"library/{Path(path).parent.as_posix()}/LICENSE.txt"] = licence_text(library, entry, built).encode()
        print(f"{key} {entry['version']}: {built.counts}", flush=True)
    catalog = {"schema": 1, "entries": entries}
    files["library/library.json"] = as_json(catalog).encode()
    files["README.md"] = with_table((library.root / "README.md").read_text(encoding="utf-8"), catalog).encode()
    return files


def differing(root: Path, files: dict[str, bytes]) -> list[str]:
    return [path for path, content in files.items()
            if not (root / path).is_file() or (root / path).read_bytes() != content]


def command_fetch(library: Library, sources: Sources, chosen: list[str]) -> int:
    sources.directory.mkdir(parents=True, exist_ok=True)
    needed = dict.fromkeys(name for key in chosen for name in library.entries[key]["inputs"].values())
    for name in needed:
        path = sources.place(name)
        if not path.is_file():
            content = download(library.files[name]["url"])
            partial = path.with_name(f".{path.name}.partial")
            partial.write_bytes(content)
            record = library.files[name]
            if (len(content), sha256(content)) != (record["bytes"], record["sha256"]):
                raise ValueError(
                    f"{record['url']} gave {len(content)} bytes with SHA-256 {sha256(content)}, not the recorded "
                    f"ones; they are in {partial}."
                )
            os.replace(partial, path)
            time.sleep(PAUSE_SECONDS)
        sources.read(name)
        print(f"{name}: the recorded bytes", flush=True)
    return 0


def command_build(library: Library, sources: Sources, chosen: list[str]) -> int:
    files = make_all(library, sources, chosen)
    for path in differing(library.root, files):
        place = library.root / path
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes(files[path])
        print(f"written: {path}")
    return 0


def command_check(library: Library, sources: Sources, chosen: list[str]) -> int:
    files = make_all(library, sources, chosen)
    stale = differing(library.root, files)
    for path in stale:
        print(f"differs from its sources: {path}", file=sys.stderr)
    print(f"{len(files) - len(stale)} of {len(files)} files are what their sources give")
    return 1 if stale else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("fetch", "build", "check"):
        command = commands.add_parser(name)
        command.add_argument("--entry", action="append", help="An entry's id; every entry when none is named.")
        command.add_argument(
            "--source-dir",
            type=Path,
            default=Path(os.environ.get("CELLUCID_LIBRARY_SOURCES", ROOT / ".downloads")),
            help="Where the downloads are (default: $CELLUCID_LIBRARY_SOURCES, else .downloads/ here).",
        )
    commands.add_parser("measure").add_argument("url")
    options = parser.parse_args(argv)
    if options.command == "measure":
        content = download(options.url)
        print(as_json({"url": options.url, "bytes": len(content), "sha256": sha256(content)}), end="")
        return 0
    library = Library()
    chosen = options.entry or list(library.entries)
    if unknown := [key for key in chosen if key not in library.entries]:
        parser.error(f"no source names the entry {', '.join(unknown)}")
    run = {"fetch": command_fetch, "build": command_build, "check": command_check}[options.command]
    return run(library, Sources(library, options.source_dir), chosen)


if __name__ == "__main__":
    sys.exit(main())
