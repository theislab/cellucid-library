"""Where each gene lies: its chromosome, its first and last base, and the arm of the chromosome it is on.

Methods that read expression along the genome (copy number, for one) need the order of the genes, which a dataset
seldom holds. The tables ``gene-positions-human`` and ``gene-positions-mouse`` give it, from one Ensembl release.
README.md, "The format", says how they are written.

- Only the chromosomes proper are in the table: the autosomes, X and Y. The mitochondrial genome is not a chromosome
  that is gained or lost, and a patch, an alternative haplotype or a loose scaffold has no place along one.
- The arm of a human gene is that of the band its first base is in (``1p``, ``1q``), by Ensembl's karyotype bands. A
  mouse chromosome has its centromere at one end, so its one arm is the chromosome itself.

Only the standard library is used.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from gene_names import ReleaseGene

# The chromosomes in the order every table and drawing has them.
CHROMOSOMES = {
    "human": (*(str(number) for number in range(1, 23)), "X", "Y"),
    "mouse": (*(str(number) for number in range(1, 20)), "X", "Y"),
}


def read_long_arms(karyotype: Iterable[str], regions: Iterable[str]) -> dict[str, int]:
    """By chromosome, the first base of its long arm.

    Both are tables of Ensembl's database as it publishes them, without a header: ``karyotype`` has a band a line (its
    own number, the number of its sequence, first base, last base, name, stain) and ``regions`` names each sequence.
    """
    name_of = {fields[0]: fields[1] for fields in (line.rstrip("\n").split("\t") for line in regions)}
    bands: dict[str, list[tuple[int, int, str]]] = {}
    for line in karyotype:
        _, region, first, last, band, _ = line.rstrip("\n").split("\t")
        bands.setdefault(name_of[region], []).append((int(first), int(last), band))
    long_arms = {}
    for chromosome, listed in bands.items():
        listed.sort()
        arms = [band[0] for _, _, band in listed]
        if arms != sorted(arms) or set(arms) != {"p", "q"}:
            raise ValueError(f"The bands of chromosome {chromosome} are not a short arm and then a long one.")
        long_arms[chromosome] = listed[arms.index("q")][0]
    return long_arms


def position_table(
    genes: Iterable[ReleaseGene], chromosomes: tuple[str, ...], long_arms: Mapping[str, int] | None
) -> tuple[list[tuple[str, str, str, str, str, str]], int]:
    """Every gene on ``chromosomes`` in the genome's order, and how many genes lie elsewhere.

    A row is the accession, the name (empty: none), the chromosome, the first and the last base, and the arm. Genes
    that begin at one base are in the order of their accessions. ``long_arms`` is None where a chromosome is one arm.
    """
    place = {chromosome: at for at, chromosome in enumerate(chromosomes)}
    here: dict[str, ReleaseGene] = {}
    elsewhere = 0
    for gene in genes:
        if gene.sequence not in place:
            elsewhere += 1
        elif here.setdefault(gene.accession, gene) != gene:
            raise ValueError(f"The annotation gives {gene.accession} two places.")
    if missing := place.keys() - {gene.sequence for gene in here.values()}:
        raise ValueError(f"The annotation has no gene on chromosome {', '.join(sorted(missing))}.")

    def arm(gene: ReleaseGene) -> str:
        if long_arms is None:
            return gene.sequence
        return f"{gene.sequence}{'q' if gene.start >= long_arms[gene.sequence] else 'p'}"

    ordered = sorted(here.values(), key=lambda gene: (place[gene.sequence], gene.start, gene.accession))
    return [
        (gene.accession, gene.name or "", gene.sequence, str(gene.start), str(gene.end), arm(gene)) for gene in ordered
    ], elsewhere
