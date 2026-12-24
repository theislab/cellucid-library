"""The names of a gene: the one in use today, and the ones it had before.

Data and gene sets meet by gene name, and names change: data named by a release of 2019 and a set of this year call some
genes differently. The library's sets and networks keep the names of their source, and the tables ``gene-names-human``
and ``gene-names-mouse`` tell which names are one gene. README.md, "Matching genes", says how a reader uses them.

- The name in use is HGNC's for a human gene and that of Mouse Genome Informatics (MGI) for a mouse gene. A gene they do
  not name has the name one Ensembl release gives it.
- A former name is one HGNC or MGI has withdrawn, or one the Ensembl release still gives. It is in the table only when
  it leads to one gene and no gene has it today: any other would be a guess.

The tables ``gene-aliases-human`` and ``gene-aliases-mouse`` are for a name a person writes: every other name HGNC or
MGI gives a gene (``PD-1``, ``CD20``, ``HER2``), those several genes have among them. README.md, "Common names".

Only the standard library is used.
"""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass, field

# An Ensembl gene accession in the place of a name: the gene has none.
ACCESSION = re.compile(r"^ENS(MUS)?G\d+(\.\d+)?$")
_ATTRIBUTE = re.compile(r'(\w+) "([^"]*)"')


@dataclass
class Authority:
    """What HGNC or MGI says: the names in use, the one name of an Ensembl gene, and what a withdrawn name became."""

    current: set[str] = field(default_factory=set)
    of_gene: dict[str, str] = field(default_factory=dict)
    former: dict[str, set[str]] = field(default_factory=dict)


def one_name_each(names_of: dict[str, set[str]]) -> dict[str, str]:
    """The name of every gene that has one name alone."""
    if not names_of:
        raise ValueError("The naming authority's file names no Ensembl gene.")
    return {gene: next(iter(names)) for gene, names in names_of.items() if len(names) == 1}


def read_hgnc(lines: Iterable[str]) -> Authority:
    """HGNC's complete set."""
    said = Authority()
    names_of: dict[str, set[str]] = {}
    for row in csv.DictReader(lines, delimiter="\t"):
        if row["status"] != "Approved":
            raise ValueError(f"HGNC's set holds {row['symbol']} as {row['status']}, not Approved.")
        said.current.add(row["symbol"])
        if row["ensembl_gene_id"]:
            names_of.setdefault(row["ensembl_gene_id"], set()).add(row["symbol"])
        for name in filter(None, row["prev_symbol"].split("|")):
            said.former.setdefault(name, set()).add(row["symbol"])
    said.of_gene = one_name_each(names_of)
    return said


def read_mgi(markers: Iterable[str], genes: Iterable[str]) -> Authority:
    """MGI's names.

    ``markers`` is its list MRK_List1: every marker, the withdrawn ones with the name they have now. It holds clones,
    traits and other places of the genome too, so only the genes and pseudogenes are read. ``genes`` is its report
    MRK_ENSEMBL, which gives each Ensembl gene its marker and has no header.
    """
    said = Authority()
    withdrawn: list[tuple[str, str]] = []
    # The list writes a quotation mark as itself.
    for row in csv.DictReader(markers, delimiter="\t", quoting=csv.QUOTE_NONE):
        if row["Status"] == "W":
            withdrawn.append((row["Marker Symbol"], row["Current Marker Symbol (if withdrawn)"]))
        elif row["Marker Type"] in ("Gene", "Pseudogene"):
            said.current.add(row["Marker Symbol"])
    names_of: dict[str, set[str]] = {}
    for line in genes:
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 13 or not fields[0].startswith("MGI:") or not ACCESSION.match(fields[5]):
            raise ValueError(f"A line of MGI's report is not a marker with its Ensembl gene: {line[:80]!r}")
        names_of.setdefault(fields[5], set()).add(fields[1])
    said.of_gene = one_name_each(names_of)
    said.current.update(said.of_gene.values())
    for old, now in withdrawn:
        if now in said.current:
            said.former.setdefault(old, set()).add(now)
    return said


@dataclass(frozen=True)
class ReleaseGene:
    """One gene of an Ensembl annotation: its accession without a version, its name or None, and where it lies."""

    accession: str
    name: str | None
    sequence: str
    start: int
    end: int


def release_genes(lines: Iterable[str]) -> Iterable[ReleaseGene]:
    """The genes of an Ensembl annotation (GTF), in its order."""
    for line in lines:
        if line.startswith("#"):
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 9:
            raise ValueError(f"A line of the annotation has {len(fields)} fields, not 9: {line[:80]!r}")
        if fields[2] != "gene":
            continue
        attributes = dict(_ATTRIBUTE.findall(fields[8]))
        name = attributes.get("gene_name") or None
        if name is not None and ACCESSION.match(name):
            name = None
        yield ReleaseGene(attributes["gene_id"], name, fields[0], int(fields[3]), int(fields[4]))


def read_release_names(lines: Iterable[str]) -> dict[str, str | None]:
    """Every gene of an Ensembl annotation (GTF), by accession without its version, with its name or None."""
    names: dict[str, str | None] = {}
    for gene in release_genes(lines):
        if names.setdefault(gene.accession, gene.name) != gene.name:
            raise ValueError(f"The annotation names {gene.accession} twice: {names[gene.accession]!r} and {gene.name!r}.")
    if not names:
        raise ValueError("The annotation holds no gene.")
    return names


@dataclass
class Called:
    """What HGNC or MGI calls one gene: its name in use, what that stands for, and every other name, each once."""

    symbol: str
    name: str
    others: list[str]


def called(symbol: str, name: str, *others: str) -> Called:
    """``others``: lists with ``|`` between their names, the nearest to a symbol first."""
    names = dict.fromkeys(each.strip() for some in others for each in some.split("|"))
    return Called(symbol, name.strip(), [each for each in names if each not in ("", symbol, name.strip())])


def is_worth_a_row(makes_protein: bool, gene: Called) -> bool:
    """A gene nobody names but by its symbol is left out, unless it makes a protein: that one is named by its product."""
    return makes_protein or len(gene.others) > 0


def read_hgnc_aliases(lines: Iterable[str]) -> list[Called]:
    """The genes of HGNC's complete set that have an Ensembl gene, with every name it gives them."""
    genes = []
    for row in csv.DictReader(lines, delimiter="\t"):
        gene = called(row["symbol"], row["name"], row["alias_symbol"], row["prev_symbol"], row["alias_name"])
        if row["ensembl_gene_id"] and is_worth_a_row(row["locus_group"] == "protein-coding gene", gene):
            genes.append(gene)
    return genes


def read_mgi_aliases(markers: Iterable[str], genes: Iterable[str]) -> list[Called]:
    """The genes of MGI's list ``markers`` that have an Ensembl gene (its report ``genes``), with every name it gives them."""
    with_ensembl = {line.split("\t")[0] for line in genes}
    named = []
    for row in csv.DictReader(markers, delimiter="\t", quoting=csv.QUOTE_NONE):
        if row["Status"] == "W" or row["MGI Accession ID"] not in with_ensembl:
            continue
        gene = called(row["Marker Symbol"], row["Marker Name"], row["Marker Synonyms (pipe-separated)"])
        if is_worth_a_row(row["Feature Type"] == "protein coding gene", gene):
            named.append(gene)
    return named


def name_table(authority: Authority, release: dict[str, str | None]) -> list[tuple[str, str, list[str]]]:
    """Every named Ensembl gene, in the accessions' order: its accession, its name, and its former names."""
    name_of = dict(authority.of_gene)
    for gene, name in release.items():
        if name is not None and gene not in name_of:
            # The release may still give a gene the authority does not list a name that has been replaced.
            became = authority.former.get(name, set())
            name_of[gene] = next(iter(became)) if name not in authority.current and len(became) == 1 else name

    leads_to = {name: set(genes) for name, genes in authority.former.items()}
    for gene, name in release.items():
        if name is not None and name != name_of[gene]:
            leads_to.setdefault(name, set()).add(name_of[gene])
    in_use = authority.current.union(name_of.values())
    former: dict[str, list[str]] = {}
    for name in sorted(leads_to):
        if len(leads_to[name]) == 1 and name not in in_use:
            former.setdefault(next(iter(leads_to[name])), []).append(name)
    return [(gene, name_of[gene], former.get(name_of[gene], [])) for gene in sorted(name_of)]
