"""How each entry's file is made from its sources: one function a recipe, named in ``RECIPES``.

A recipe takes the bytes of an entry's input files (by the role the entry gives each) and returns the file's content,
what it counts, and one sentence for each thing it changed. The sentences go into the entry's ``LICENSE.txt``: the
licences ask a redistributor to say what was changed.

**A set, a network, a pair list and a model keep the gene names of their source.** What today's names are is in the gene-name tables.

A recipe's result depends on its inputs alone: every order is a sort or the source's own, every number is written with
the digits its source has. Only the standard library is used.
"""

from __future__ import annotations

import csv
import gzip
import io
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from celltypist_models import model_text, read_model
from gene_names import (
    name_table,
    read_hgnc,
    read_hgnc_aliases,
    read_mgi,
    read_mgi_aliases,
    read_release_names,
    release_genes,
)
from gene_positions import CHROMOSOMES, position_table, read_long_arms

# decoupler 2.3.1's own rule for carrying a human network to another organism (`decoupler.op.translate`): an ortholog
# counts when at least 3 of HCOP's sources give it, and a gene with more than 5 orthologs is left out.
MIN_SOURCES = 3
MAX_ORTHOLOGS = 5
# PROGENy's genes as decoupler 2.3.1 offers them (`decoupler.op.progeny`).
MAX_PADJ = 0.05


@dataclass
class Built:
    """One entry's file: its content, its counts for the catalog, and what was changed."""

    content: bytes
    counts: dict[str, int]
    changes: list[str]


def table(rows: Iterable[Iterable[str]]) -> bytes:
    """Rows as tab-separated text, each line ended by a line feed."""
    return "".join("\t".join(row) + "\n" for row in rows).encode("utf-8")


def rows_of(content: bytes, delimiter: str) -> Iterable[dict[str, str]]:
    return csv.DictReader(io.StringIO(content.decode("utf-8"), newline=""), delimiter=delimiter)


def gene_sets(inputs: dict[str, bytes], entry: dict) -> Built:
    """A GMT as it is published."""
    sets = [line.split("\t") for line in inputs["sets"].decode("utf-8").splitlines()]
    genes = {gene for _, _, *members in sets for gene in members}
    return Built(
        inputs["sets"], {"sets": len(sets), "genes": len(genes)}, ["Nothing: it is the published file, compressed."]
    )


@dataclass(frozen=True)
class Ortholog:
    human: str
    human_id: str
    mouse: str
    mouse_id: str
    sources: int


def read_orthologs(hcop: bytes) -> tuple[list[Ortholog], int]:
    """HCOP's human and mouse pairs that enough of its sources give, in its order, and how many pairs have fewer.

    HCOP writes ``-`` for what it does not have. A gene without a symbol is called by its accession, as data call it.
    """
    pairs: dict[tuple[str, str, str, str], int] = {}
    left_out = 0

    def gene(row: dict[str, str], organism: str) -> tuple[str, str]:
        accession = row[f"{organism}_ensembl_gene"].replace("-", "")
        symbol = row[f"{organism}_symbol"]
        name = accession if symbol == "-" else symbol
        if not name:
            raise ValueError(f"HCOP gives a {organism} gene neither a symbol nor an accession: {row}")
        return name, accession

    for row in rows_of(gzip.decompress(hcop), "\t"):
        sources = len(row["support"].split(","))
        if sources < MIN_SOURCES:
            left_out += 1
            continue
        pair = (*gene(row, "human"), *gene(row, "mouse"))
        pairs[pair] = max(sources, pairs.get(pair, 0))
    return [Ortholog(*pair, sources) for pair, sources in pairs.items()], left_out


def orthologs(inputs: dict[str, bytes], entry: dict) -> Built:
    """HCOP's human and mouse orthologs, a pair a row, with the number of its sources that give it."""
    pairs, left_out = read_orthologs(inputs["orthologs"])
    rows = sorted((p.human, p.human_id, p.mouse, p.mouse_id, str(p.sources)) for p in pairs)
    return Built(
        table([("human", "human_id", "mouse", "mouse_id", "sources"), *rows]),
        {"pairs": len(rows), "human": len({row[0] for row in rows}), "mouse": len({row[2] for row in rows})},
        [
            (
                "Of HCOP's fifteen columns the two symbols, the two Ensembl genes and the number of sources (of the "
                f"column `support`) are kept, and the pairs at least {MIN_SOURCES} sources give; "
                f"{left_out:,} pairs with fewer are left out."
            ),
            "A gene without a symbol is called by its Ensembl accession.",
        ],
    )


def gene_names(inputs: dict[str, bytes], entry: dict) -> Built:
    """Every named Ensembl gene with its name in use and its former names."""

    def lines(role: str) -> io.StringIO:
        return io.StringIO(inputs[role].decode("utf-8"))

    authority = read_hgnc(lines("hgnc")) if "hgnc" in inputs else read_mgi(lines("mgi"), lines("mgi-ensembl"))
    # Line by line: unpacked, an annotation is over a gigabyte of text.
    with gzip.open(io.BytesIO(inputs["ensembl"]), "rt", encoding="utf-8", newline="\n") as annotation:
        release = read_release_names(annotation)
    named = name_table(authority, release)
    unnamed = len(release.keys() - {gene for gene, _, _ in named})
    called = "HGNC" if "hgnc" in inputs else "MGI"
    return Built(
        table([("id", "symbol", "former"), *((gene, name, "|".join(former)) for gene, name, former in named)]),
        {"genes": len(named), "former": len({name for _, _, former in named for name in former})},
        [
            (
                f"Three columns are made from the sources: the Ensembl gene; its name, by {called}, else by the Ensembl "
                f"release; and its former names, those {called} has withdrawn and those the Ensembl release still "
                "gives. A former name is left out when it leads to several genes or when a gene has it today."
            ),
            f"{unnamed:,} genes of the Ensembl release that have no name are left out.",
        ],
    )


def gene_aliases(inputs: dict[str, bytes], entry: dict) -> Built:
    """Every name HGNC or MGI gives a gene beside its symbol."""

    def lines(role: str) -> io.StringIO:
        return io.StringIO(inputs[role].decode("utf-8"))

    human = "hgnc" in inputs
    genes = read_hgnc_aliases(lines("hgnc")) if human else read_mgi_aliases(lines("mgi"), lines("mgi-ensembl"))
    genes.sort(key=lambda gene: gene.symbol)
    columns = (
        "its alias symbols, its previous symbols and its alias names" if human else "the synonyms MGI lists for it"
    )
    return Built(
        table([("symbol", "name", "aliases"), *((gene.symbol, gene.name, "|".join(gene.others)) for gene in genes)]),
        {"genes": len(genes), "aliases": len({name for gene in genes for name in gene.others})},
        [
            (
                f"Three columns are made from {'HGNC' if human else 'MGI'}'s: a gene's symbol, its full name, and its "
                f"other names, {columns}, each once. Genes without an Ensembl gene are left out, and so are those that "
                "make no protein and have no other name."
            ),
        ],
    )


def gene_positions(inputs: dict[str, bytes], entry: dict) -> Built:
    """Every gene on a chromosome with its place, in the genome's order."""

    def lines(role: str) -> list[str]:
        return gzip.decompress(inputs[role]).decode("utf-8").splitlines()

    bands = "karyotype" in inputs
    long_arms = read_long_arms(lines("karyotype"), lines("regions")) if bands else None
    # Line by line, as in `gene_names`.
    with gzip.open(io.BytesIO(inputs["ensembl"]), "rt", encoding="utf-8", newline="\n") as annotation:
        rows, elsewhere = position_table(release_genes(annotation), CHROMOSOMES[entry["organism"]], long_arms)
    return Built(
        table([("id", "symbol", "chromosome", "start", "end", "arm"), *rows]),
        {"genes": len(rows), "chromosomes": len({row[2] for row in rows}), "arms": len({row[5] for row in rows})},
        [
            (
                "Six columns are made from the sources: the Ensembl gene; its name by the Ensembl release, empty where "
                "it has none; its chromosome; its first and last base, counted from 1; and its chromosome arm, "
                + ("that of the karyotype band its first base is in." if bands
                   else "which is the chromosome itself: a mouse chromosome has one arm.")
            ),
            (
                f"The {elsewhere:,} genes that are on no chromosome (the mitochondrial genome, patches, alternative "
                "haplotypes and scaffolds without a place) are left out."
                if bands else
                f"The {elsewhere:,} genes that are on no chromosome (the mitochondrial genome and scaffolds without a "
                "place) are left out."
            ),
            "The genes are sorted by chromosome, first base and accession.",
        ],
    )


Edge = tuple[str, str, str, tuple[str, ...]]  # source, target, weight, and the further columns


def read_progeny(content: bytes) -> list[Edge]:
    """PROGENy's responsive genes from OmniPath's long table: pathway, gene, weight, p-value, the smallest p first."""
    records: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows_of(content, "\t"):
        records.setdefault((row["genesymbol"], row["record_id"]), {})[row["label"]] = row["value"]
    edges = [
        (record["pathway"], gene, record["weight"], (record["p_value"],))
        for (gene, _), record in records.items()
        if float(record["p_value"]) < MAX_PADJ
    ]
    return sorted(edges, key=lambda edge: float(edge[3][0]))


def read_collectri(content: bytes) -> list[Edge]:
    """CollecTRI's signed regulons, in their own order, without the pairs that name no publication."""
    return [
        (row["source"], row["target"], row["weight"], ())
        for row in rows_of(content, ",")
        if row["references"]
    ]


@dataclass(frozen=True)
class NetworkSource:
    read: Callable[[bytes], list[Edge]]
    columns: tuple[str, ...]
    # Whether the regulators are genes: a pathway is not, and has no ortholog.
    genes_regulate: bool
    chosen: str


NETWORKS = {
    "progeny": NetworkSource(
        read_progeny,
        ("source", "target", "weight", "padj"),
        genes_regulate=False,
        chosen=(
            f"The genes with a p-value under {MAX_PADJ} are kept, as decoupler 2.3.1 offers them; `padj` is that "
            "p-value, under the name decoupler gives it. The names, weights and p-values are as published."
        ),
    ),
    "collectri": NetworkSource(
        read_collectri,
        ("source", "target", "weight"),
        genes_regulate=True,
        chosen=(
            "The columns source, target and weight are kept, and the pairs that name a publication, as decoupler "
            "2.3.1 offers them. The names and weights (1 activates, -1 represses) are as published."
        ),
    ),
}


def network(inputs: dict[str, bytes], entry: dict) -> Built:
    """A signed or weighted network, in its own organism or carried to mouse by HCOP's orthologs, as in decoupler.

    When two rows become one pair (two human genes with one mouse ortholog) the first stays: the smallest p-value for
    PROGENy, the source's first for CollecTRI.
    """
    source = NETWORKS[entry["network"]]
    edges = source.read(inputs["network"])
    changes = [source.chosen]

    if entry["organism"] == "mouse":
        carried: dict[str, list[str]] = {}
        for pair in read_orthologs(inputs["orthologs"])[0]:
            mice = carried.setdefault(pair.human, [])
            if pair.mouse not in mice:
                mice.append(pair.mouse)

        def mice_of(gene: str) -> list[str]:
            mice = carried.get(gene, [])
            return mice if len(mice) <= MAX_ORTHOLOGS else []

        targets = {target for _, target, _, _ in edges}
        lost = f"{sum(not mice_of(target) for target in targets):,} of its {len(targets):,} target genes"
        if source.genes_regulate:
            starts = {start for start, _, _, _ in edges}
            lost += f" and {sum(not mice_of(start) for start in starts):,} of its {len(starts):,} regulators"
        edges = [
            (mouse_start, mouse_target, weight, more)
            for start, target, weight, more in edges
            for mouse_start in (mice_of(start) if source.genes_regulate else [start])
            for mouse_target in mice_of(target)
        ]
        changes.append(
            "The human network is carried to mouse by HCOP's orthologs with decoupler 2.3.1's rule: an ortholog that "
            f"at least {MIN_SOURCES} of HCOP's sources give, and no gene with more than {MAX_ORTHOLOGS} of them. "
            f"The mouse names are HCOP's. {lost} have no such ortholog under the name they have here and are left out."
        )

    kept: dict[tuple[str, str], tuple[str, tuple[str, ...]]] = {}
    for start, target, weight, more in edges:
        kept.setdefault((start, target), (weight, more))
    if len(kept) < len(edges):
        changes.append(f"{len(edges) - len(kept):,} rows repeat a pair and are left out: the first stays.")
    rows = sorted(
        ((*pair, weight, *more) for pair, (weight, more) in kept.items()),
        key=lambda row: (row[0], *(float(value) for value in row[3:]), row[1]),
    )
    return Built(
        table([source.columns, *rows]),
        {"sources": len({row[0] for row in rows}), "genes": len({row[1] for row in rows}), "edges": len(rows)},
        changes,
    )


def pair_list(pairs: set[tuple[str, str]], changes: list[str]) -> Built:
    """Ligand and receptor pairs, sorted, a complex as the genes of its parts with ``_`` between them."""
    rows = sorted(pairs)
    members = [gene for pair in rows for side in pair for gene in side.split("_")]
    counts = {"pairs": len(rows), "genes": len(set(members)), "members": len(members)}
    return Built(table([("ligand", "receptor"), *rows]), counts, changes)


def liana_pairs(inputs: dict[str, bytes], entry: dict) -> Built:
    """One of the resources in LIANA's package, by the name LIANA gives it (``resource``)."""
    package = zipfile.ZipFile(io.BytesIO(inputs["package"]))
    listed = [row for row in rows_of(package.read("liana/resource/omni_resource.csv"), ",")
              if row["resource"] == entry["resource"]]
    return pair_list(
        {(row["source_genesymbol"], row["target_genesymbol"]) for row in listed},
        [
            (
                f"Of LIANA's table of resources the rows of `{entry['resource']}` are kept, and of their columns the "
                "two gene names, as `ligand` and `receptor`, the names LIANA gives them. The pairs are sorted; every "
                "one is as published."
            ),
        ],
    )


def cellphonedb_pairs(inputs: dict[str, bytes], entry: dict) -> Built:
    """CellPhoneDB's interactions of a ligand and a receptor, by gene name: a protein by its gene, a complex by the
    genes of its parts."""
    database = zipfile.ZipFile(io.BytesIO(inputs["database"]))

    def rows(name: str) -> list[dict[str, str]]:
        return list(rows_of(database.read(f"{name}_table.csv"), ","))

    # The database's keys: a gene names the protein it makes, a protein its row among everything that can interact.
    protein = {row["id_protein"]: row["protein_multidata_id"] for row in rows("protein")}
    gene_of = {protein[row["protein_id"]]: row["gene_name"] for row in rows("gene")}
    parts: dict[str, set[str]] = {}
    for row in rows("complex_composition"):
        parts.setdefault(row["complex_multidata_id"], set()).add(gene_of[row["protein_multidata_id"]])

    def named(partner: str) -> str:
        return "_".join(sorted(parts[partner])) if partner in parts else gene_of[partner]

    interactions = rows("interaction")
    chosen = [row for row in interactions if row["directionality"] == "Ligand-Receptor"]
    pairs = {(named(row["multidata_1_id"]), named(row["multidata_2_id"])) for row in chosen}
    return pair_list(
        pairs,
        [
            (
                f"The {len(chosen):,} interactions whose direction is `Ligand-Receptor` are kept; the other "
                f"{len(interactions) - len(chosen):,}, such as those of two adhesion proteins, are left out."
            ),
            (
                "Each partner is written by the names of its genes, a complex as its genes sorted with `_` between "
                "them. A ligand that is no protein is written by the genes that make it, as CellPhoneDB itself reads "
                f"it. {len(chosen) - len(pairs):,} interactions of the same genes as another are written once."
            ),
        ],
    )


def celltypist_model(inputs: dict[str, bytes], entry: dict) -> Built:
    """A CellTypist model, every number and name as published, as text in place of a Python pickle."""
    model = read_model(inputs["model"])
    said = model.description
    if said["number_celltypes"] != len(model.types):
        raise ValueError(f"{entry['id']} says it has {said['number_celltypes']} types and has {len(model.types)}.")
    if said["version"] and (said["version"], said["details"]) != (entry["version"], entry["facts"]["about"]):
        raise ValueError(f"{entry['id']} calls itself {said['version']}, \"{said['details']}\".")
    return Built(
        model_text(model),
        {"types": len(model.types), "genes": len(model.genes), "cells": model.cells},
        [
            (
                "The file format alone. The published file is a Python pickle; this one is JSON and holds the model: "
                "every weight, intercept, mean and scale, each byte of them as published, and every gene name and cell "
                "type name, in their order. What a pickle holds beside the model (the settings and the variances "
                "scikit-learn records of the training) is not repeated here: the published file, named above, has it."
            ),
        ],
    )


RECIPES: dict[str, Callable[[dict[str, bytes], dict], Built]] = {
    "gene-sets": gene_sets,
    "network": network,
    "gene-names": gene_names,
    "gene-aliases": gene_aliases,
    "gene-positions": gene_positions,
    "orthologs": orthologs,
    "liana-pairs": liana_pairs,
    "cellphonedb-pairs": cellphonedb_pairs,
    "celltypist-model": celltypist_model,
}
