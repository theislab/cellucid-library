"""The gene-name table and the recipes on small made data, where the right answer can be read off."""

from __future__ import annotations

import base64
import csv
import gzip
import io
import json
import pickle
import struct
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from gene_names import Authority, ReleaseGene, name_table, read_hgnc, read_mgi, read_release_names
from gene_positions import position_table, read_long_arms
from recipes import RECIPES

HGNC_HEADER = "symbol\tstatus\tprev_symbol\tensembl_gene_id"
LIST_HEADER = "Marker Symbol\tStatus\tMarker Type\tCurrent Marker Symbol (if withdrawn)"


def hcop(*rows: tuple[str, str, str, str, int]) -> bytes:
    """HCOP's columns that are read, for (human symbol, human gene, mouse symbol, mouse gene, how many sources)."""
    header = "human_symbol\thuman_ensembl_gene\tmouse_symbol\tmouse_ensembl_gene\tsupport"
    lines = ["\t".join([*row[:4], ",".join("abcdefghijkl"[: row[4]])]) for row in rows]
    return gzip.compress("\n".join([header, *lines, ""]).encode())


def lines(content: bytes) -> list[list[str]]:
    return [line.split("\t") for line in content.decode().splitlines()]


def annotation(*genes: tuple[str, str]) -> list[str]:
    """An Ensembl annotation of (accession, name) genes; an empty name is none."""
    said = [f'gene_id "{gene}";' + (f' gene_name "{name}";' if name else "") for gene, name in genes]
    return ["#!x\n", *(f"1\tx\tgene\t1\t2\t.\t+\t.\t{attributes}\n" for attributes in said)]


def marker(symbol: str, accession: str) -> str:
    """A line of MGI's report MRK_ENSEMBL."""
    return f"MGI:1\t{symbol}\tname\t1.0\t1\t{accession}\t\t\tgene\t1\t2\t+\tx\n"


def archive(**tables: list[tuple]) -> bytes:
    """A zip of CSV files, each by its path (``/`` as ``__``), its rows the header first."""
    held = io.BytesIO()
    with zipfile.ZipFile(held, "w") as folder:
        for name, rows in tables.items():
            text = io.StringIO()
            csv.writer(text).writerows(rows)
            folder.writestr(f"{name.replace('__', '/')}.csv", text.getvalue())
    return held.getvalue()


def pickled(value: object) -> bytes:
    """What builds a plain value inside a pickle."""
    return pickle.dumps(value, 3)[2:-1]


def named(module: str, name: str) -> bytes:
    return f"c{module}\n{name}\n".encode()


def array(code: str, shape: tuple[int, ...], held: bytes | list) -> bytes:
    """A numpy array inside a pickle, as numpy writes one."""
    kind = named("numpy", "dtype") + pickled((code, False, True)) + b"R" + pickled((3, "<", None, None, None, -1, -1, 0)) + b"b"
    made = named("numpy.core.multiarray", "_reconstruct") + b"(" + named("numpy", "ndarray") + pickled((0,)) + pickled(b"b") + b"tR"
    return made + b"(" + pickled(1) + pickled(shape) + kind + pickled(False) + pickled(held) + b"tb"


def model_file(estimator: tuple[str, str] = ("sklearn.linear_model._logistic", "LogisticRegression"),
               **changed: bytes) -> bytes:
    """A CellTypist model of two types and three genes as its ``.pkl``, with ``changed`` in place of what it holds."""
    kind = named("numpy", "dtype") + pickled(("i8", False, True)) + b"R" + pickled((3, "<", None, None, None, -1, -1, 0)) + b"b"
    held = {
        "coef_": array("f4", (2, 3), struct.pack("<6f", 0.1, 2, -3, 4, 5, 6)),
        "intercept_": array("f4", (2,), struct.pack("<2f", -1, 0.5)),
        "classes_": array("O8", (2,), ["T cells", "B cells"]),
        "features": array("O8", (3,), ["CD3E", "MS4A1", "GENE3"]),
        "mean_": array("f8", (3,), struct.pack("<3d", 0.1, 0.2, 0.3)),
        "scale_": array("f8", (3,), struct.pack("<3d", 1, 2, 3)),
        "with_mean": pickled(True), "with_std": pickled(True),
        "n_samples_seen_": named("numpy.core.multiarray", "scalar") + b"(" + kind + pickled(struct.pack("<q", 70)) + b"tR",
        **changed,
    }
    record = b"}(" + b"".join(pickled(key) + value for key, value in held.items()) + b"u"
    said = {"details": "a made model", "version": "v1", "number_celltypes": 2}
    return b"".join([
        b"\x80\x03}(", pickled("Model"), named(*estimator), b")\x81", record, b"b",
        pickled("Scaler_"), named("sklearn.preprocessing._data", "StandardScaler"), b")\x81", record, b"b",
        pickled("description"), pickled(said), b"u.",
    ])


class Names(unittest.TestCase):
    def test_a_gene_has_the_authoritys_name_else_the_releases(self) -> None:
        authority = Authority({"NEW1", "GENE2"}, {"ENSG1": "NEW1", "ENSG2": "GENE2"})
        self.assertEqual(
            name_table(authority, {"ENSG1": "NEW1", "ENSG2": "GENE2", "ENSG3": "ONLY3", "ENSG4": None}),
            [("ENSG1", "NEW1", []), ("ENSG2", "GENE2", []), ("ENSG3", "ONLY3", [])],
        )

    def test_a_former_name_is_a_withdrawn_one_or_one_the_release_still_gives(self) -> None:
        authority = Authority({"NEW1"}, {"ENSG1": "NEW1"}, {"OLD1": {"NEW1"}, "OLDEST1": {"NEW1"}})
        self.assertEqual(name_table(authority, {"ENSG1": "C1orf1"}), [("ENSG1", "NEW1", ["C1orf1", "OLD1", "OLDEST1"])])

    def test_a_gene_only_the_release_has_is_not_called_by_a_withdrawn_name(self) -> None:
        authority = Authority({"NEW1"}, {"ENSG1": "NEW1"}, {"OLD1": {"NEW1"}})
        self.assertEqual(
            name_table(authority, {"ENSG9": "OLD1"}), [("ENSG1", "NEW1", ["OLD1"]), ("ENSG9", "NEW1", ["OLD1"])]
        )

    def test_a_former_name_of_two_genes_or_in_use_today_is_left_out(self) -> None:
        authority = Authority(
            {"A", "B"}, {"ENSG1": "A", "ENSG2": "B"}, {"SPLIT": {"A", "B"}, "B": {"A"}, "OURS": {"A"}}
        )
        # `OURS` is the name the release gives another gene, which the authority does not name.
        self.assertEqual(
            name_table(authority, {"ENSG1": "A", "ENSG2": "B", "ENSG3": "SHARED", "ENSG4": "SHARED"}),
            [("ENSG1", "A", ["OURS"]), ("ENSG2", "B", []), ("ENSG3", "SHARED", []), ("ENSG4", "SHARED", [])],
        )
        self.assertEqual(name_table(authority, {"ENSG1": "MOVED", "ENSG2": "MOVED"}),
                         [("ENSG1", "A", ["OURS"]), ("ENSG2", "B", [])])

    def test_hgncs_set_is_read(self) -> None:
        said = read_hgnc([HGNC_HEADER, "A\tApproved\tA1|A2\tENSG1", "B\tApproved\t\tENSG2", "C\tApproved\t\tENSG2",
                          "D\tApproved\tA2\t"])
        self.assertEqual(said, Authority({"A", "B", "C", "D"}, {"ENSG1": "A"}, {"A1": {"A"}, "A2": {"A", "D"}}))
        with self.assertRaises(ValueError):
            read_hgnc([HGNC_HEADER, "A\tEntry Withdrawn\t\tENSG1"])

    def test_mgis_reports_are_read(self) -> None:
        listed = [LIST_HEADER, "A\tO\tGene\t", 'N"\tO\tPseudogene\t', "Q\tO\tQTL\t", "Old\tW\tGene\tA", "Oldq\tW\tQTL\tQ"]
        said = read_mgi(listed, [marker("A", "ENSMUSG1"), marker("B", "ENSMUSG2"), marker("C", "ENSMUSG2")])
        self.assertEqual(said, Authority({"A", 'N"'}, {"ENSMUSG1": "A"}, {"Old": {"A"}}))
        with self.assertRaises(ValueError):
            read_mgi(listed, ["MGI:1\tA\tname\n"])

    def test_a_release_is_read(self) -> None:
        names = read_release_names(annotation(("ENSG1", "A"), ("ENSG2", ""), ("ENSG3", "ENSG3")))
        self.assertEqual(names, {"ENSG1": "A", "ENSG2": None, "ENSG3": None})


class Positions(unittest.TestCase):
    def test_the_long_arm_begins_where_the_first_of_its_bands_does(self) -> None:
        regions = ["7\t1\t4\t900\n", "8\tX\t4\t500\n", "9\tHSCHR1\t4\t10\n"]
        bands = ["3\t7\t301\t900\tq11\tgneg\n", "1\t7\t1\t200\tp12\tgneg\n", "2\t7\t201\t300\tp11\tacen\n",
                 "4\t8\t1\t50\tp1\tgneg\n", "5\t8\t51\t500\tq1\tgneg\n"]
        self.assertEqual(read_long_arms(bands, regions), {"1": 301, "X": 51})
        with self.assertRaisesRegex(ValueError, "chromosome 1 are not"):
            read_long_arms(["1\t7\t1\t200\tq1\tgneg\n", "2\t7\t201\t300\tp1\tgneg\n"], regions)

    def test_genes_are_in_the_genomes_order_with_the_arm_they_begin_on(self) -> None:
        genes = [ReleaseGene("G4", "D", "10", 5, 9), ReleaseGene("G3", None, "2", 100, 120),
                 ReleaseGene("G2", "B", "2", 99, 130), ReleaseGene("G1", "A", "2", 99, 140),
                 ReleaseGene("G5", "E", "MT", 1, 2)]
        self.assertEqual(position_table(genes, ("2", "10"), {"2": 100, "10": 50}), ([
            ("G1", "A", "2", "99", "140", "2p"), ("G2", "B", "2", "99", "130", "2p"),
            ("G3", "", "2", "100", "120", "2q"), ("G4", "D", "10", "5", "9", "10p"),
        ], 1))
        self.assertEqual([row[5] for row in position_table(genes, ("2", "10"), None)[0]], ["2", "2", "2", "10"])
        with self.assertRaisesRegex(ValueError, "no gene on chromosome X"):
            position_table(genes, ("2", "10", "X"), None)
        with self.assertRaisesRegex(ValueError, "G4 two places"):
            position_table([genes[0], ReleaseGene("G4", "D", "2", 5, 9)], ("2", "10"), None)


class Recipes(unittest.TestCase):
    def test_gene_sets_are_the_published_file(self) -> None:
        sets = b"B_SET\thttps://b\tOLD1\tGENE2\nA_SET\thttps://a\tOLD1\n"
        built = RECIPES["gene-sets"]({"sets": sets}, {"organism": "human"})
        self.assertEqual(built.content, sets)
        self.assertEqual(built.counts, {"sets": 2, "genes": 2})

    def test_gene_names_are_a_table_of_ids_names_and_former_names(self) -> None:
        release = gzip.compress("".join(annotation(("ENSG1", "C1orf1"), ("ENSG2", ""), ("ENSG3", "ONLY3"))).encode())
        human = RECIPES["gene-names"](
            {"hgnc": f"{HGNC_HEADER}\nNEW1\tApproved\tOLD1\tENSG1\n".encode(), "ensembl": release}, {}
        )
        self.assertEqual(lines(human.content), [
            ["id", "symbol", "former"], ["ENSG1", "NEW1", "C1orf1|OLD1"], ["ENSG3", "ONLY3", ""],
        ])
        self.assertEqual(human.counts, {"genes": 2, "former": 2})
        mouse = RECIPES["gene-names"]({
            "mgi": f"{LIST_HEADER}\nNew1\tO\tGene\t\nOld1\tW\tGene\tNew1\n".encode(),
            "mgi-ensembl": marker("New1", "ENSMUSG1").encode(),
            "ensembl": gzip.compress("".join(annotation(("ENSMUSG1", "New1"))).encode()),
        }, {})
        self.assertEqual(lines(mouse.content)[1:], [["ENSMUSG1", "New1", "Old1"]])

    def test_common_names_are_every_name_of_a_gene_those_of_several_genes_among_them(self) -> None:
        header = "symbol\tname\tlocus_group\talias_symbol\tprev_symbol\talias_name\tensembl_gene_id"
        human = RECIPES["gene-aliases"]({"hgnc": "\n".join([
            header,
            'GENE2\tsecond\tprotein-coding gene\t"PD1|PD-1"\tOLD2\t"PD1|a word"\tENSG2',
            "GENE1\tfirst\tprotein-coding gene\tPD1\t\tfirst\tENSG1",
            "PLAIN\tits product\tprotein-coding gene\t\t\t\tENSG3",
            "PSEUDO1\ta pseudogene\tpseudogene\t\t\t\tENSG4",
            "PSEUDO2\tanother\tpseudogene\tKNOWN\t\t\tENSG5",
            "NOWHERE\tno Ensembl gene\tprotein-coding gene\tX1\t\t\t", "",
        ]).encode()}, {})
        self.assertEqual(lines(human.content), [
            ["symbol", "name", "aliases"], ["GENE1", "first", "PD1"], ["GENE2", "second", "PD1|PD-1|OLD2|a word"],
            ["PLAIN", "its product", ""], ["PSEUDO2", "another", "KNOWN"],
        ])
        self.assertEqual(human.counts, {"genes": 4, "aliases": 5})

        header = "MGI Accession ID\tMarker Symbol\tStatus\tMarker Name\tFeature Type\tMarker Synonyms (pipe-separated)"
        mouse = RECIPES["gene-aliases"]({"mgi": "\n".join([
            header, "MGI:1\tGene1\tO\tfirst\tprotein coding gene\tPD-1|Gene1", "MGI:1\tOld1\tW\twithdrawn\t\t",
            "MGI:2\tQtl1\tO\ta trait\tQTL\tQ", "",
        ]).encode(), "mgi-ensembl": marker("Gene1", "ENSMUSG1").encode()}, {})
        self.assertEqual(lines(mouse.content)[1:], [["Gene1", "first", "PD-1"]])

    def test_gene_positions_are_a_table_of_every_gene_on_a_chromosome(self) -> None:
        def release(*places: tuple[str, int]) -> bytes:
            said = [f'{chromosome}\tx\tgene\t{start}\t{start + 9}\t.\t+\t.\tgene_id "G{at}"; gene_name "N{at}";\n'
                    for at, (chromosome, start) in enumerate(places)]
            return gzip.compress("".join(["#!x\n", *said]).encode())

        human = [*(str(at) for at in range(1, 23)), "X", "Y"]
        built = RECIPES["gene-positions"]({
            "ensembl": release(*((chromosome, 60) for chromosome in human), ("1", 3), ("MT", 5)),
            "karyotype": gzip.compress("".join(
                f"0\t{at}\t{first}\t{last}\t{arm}1\tgneg\n" for at in range(24)
                for arm, first, last in (("p", 1, 49), ("q", 50, 99))).encode()),
            "regions": gzip.compress("".join(f"{at}\t{name}\t4\t99\n" for at, name in enumerate(human)).encode()),
        }, {"organism": "human"})
        self.assertEqual(lines(built.content)[:4], [
            ["id", "symbol", "chromosome", "start", "end", "arm"], ["G24", "N24", "1", "3", "12", "1p"],
            ["G0", "N0", "1", "60", "69", "1q"], ["G1", "N1", "2", "60", "69", "2q"],
        ])
        self.assertEqual(built.counts, {"genes": 25, "chromosomes": 24, "arms": 25})
        self.assertIn("The 1 genes that are on no chromosome", " ".join(built.changes))
        mouse = [*(str(at) for at in range(1, 20)), "X", "Y"]
        built = RECIPES["gene-positions"]({"ensembl": release(*((name, 7) for name in mouse))}, {"organism": "mouse"})
        self.assertEqual(lines(built.content)[-1], ["G20", "N20", "Y", "7", "16", "Y"])

    def test_orthologs_keep_the_pairs_enough_sources_give(self) -> None:
        built = RECIPES["orthologs"](
            {"orthologs": hcop(("GENE1", "ENSG1", "-", "ENSMUSG1", 3), ("GENE2", "ENSG2", "Gene2", "ENSMUSG2", 2),
                               ("GENE2", "ENSG2", "Gene2", "-", 5))}, {},
        )
        self.assertEqual(lines(built.content), [
            ["human", "human_id", "mouse", "mouse_id", "sources"],
            ["GENE1", "ENSG1", "ENSMUSG1", "ENSMUSG1", "3"], ["GENE2", "ENSG2", "Gene2", "", "5"],
        ])
        self.assertEqual(built.counts, {"pairs": 2, "human": 2, "mouse": 2})

    def test_a_pathway_network_keeps_the_genes_under_the_threshold_and_their_numbers_as_written(self) -> None:
        header = "genesymbol\trecord_id\tlabel\tvalue"
        records = [("GENE1", "TNFa", "-1.50", "0.02"), ("GENE1", "TNFa", "2.0", "0.01"),
                   ("GENE2", "TNFa", "3.10", "1e-08"), ("GENE2", "WNT", "1.0", "0.05")]
        rows = [f"{gene}\t{at}\t{label}\t{value}" for at, (gene, *values) in enumerate(records)
                for label, value in zip(("pathway", "weight", "p_value"), values, strict=True)]
        built = RECIPES["network"]({"network": "\n".join([header, *rows, ""]).encode()},
                                   {"organism": "human", "network": "progeny"})
        self.assertEqual(lines(built.content), [
            ["source", "target", "weight", "padj"],
            ["TNFa", "GENE2", "3.10", "1e-08"], ["TNFa", "GENE1", "2.0", "0.01"],
        ])
        self.assertEqual(built.counts, {"sources": 1, "genes": 2, "edges": 2})

    def test_a_regulon_network_drops_the_pairs_without_a_publication(self) -> None:
        table = (b"source,target,weight,resources,references\nGENE1,GENE2,1,X,PMID1\nAP1,GENE2,-1,X,PMID2\n"
                 b"GENE2,GENE3,1,X,\n")
        built = RECIPES["network"]({"network": table}, {"organism": "human", "network": "collectri"})
        self.assertEqual(lines(built.content)[1:], [["AP1", "GENE2", "-1"], ["GENE1", "GENE2", "1"]])

    def test_a_network_is_carried_to_mouse_by_the_orthologs_of_the_names_it_has(self) -> None:
        table = (b"source,target,weight,resources,references\nGENE1,GENE2,1,X,P\nGENE1,MANY,-1,X,P\nAP1,GENE2,1,X,P\n"
                 b"GENE1,OLD3,1,X,P\n")
        many = [("MANY", "ENSG6", f"M{at}", f"ENSMUSG9{at}", 9) for at in range(6)]
        orthologs = hcop(("GENE1", "ENSG1", "Gene1", "ENSMUSG1", 9), ("GENE2", "ENSG2", "Gene2", "ENSMUSG2", 9),
                         ("GENE2", "ENSG2", "Gene2b", "ENSMUSG3", 3), ("GENE2", "ENSG2", "Gene2c", "ENSMUSG4", 2),
                         ("NEW3", "ENSG3", "Gene3", "ENSMUSG5", 9), *many)
        built = RECIPES["network"]({"network": table, "orthologs": orthologs},
                                   {"organism": "mouse", "network": "collectri"})
        self.assertEqual(lines(built.content)[1:], [["Gene1", "Gene2", "1"], ["Gene1", "Gene2b", "1"]])
        self.assertIn("2 of its 3 target genes and 1 of its 2 regulators", " ".join(built.changes))

    def test_a_liana_resource_is_its_pairs_sorted(self) -> None:
        package = archive(liana__resource__omni_resource=[
            ("", "source", "target", "source_genesymbol", "target_genesymbol", "resource"),
            (1, "P2", "P1", "TGFB1", "TGFBR1_TGFBR2", "consensus"), (2, "P1", "P2", "CD40LG", "CD40", "consensus"),
            (3, "P1", "P2", "Cd40lg", "Cd40", "mouseconsensus"),
        ])
        built = RECIPES["liana-pairs"]({"package": package}, {"resource": "consensus"})
        self.assertEqual(lines(built.content),
                         [["ligand", "receptor"], ["CD40LG", "CD40"], ["TGFB1", "TGFBR1_TGFBR2"]])
        self.assertEqual(built.counts, {"pairs": 2, "genes": 5, "members": 5})

    def test_cellphonedbs_pairs_are_its_interactions_of_a_ligand_and_a_receptor_by_gene_name(self) -> None:
        interaction = ("id_interaction", "multidata_1_id", "multidata_2_id", "directionality")
        database = archive(
            protein_table=[("id_protein", "protein_multidata_id"), (0, 10), (1, 11), (2, 12), (3, 13)],
            gene_table=[("protein_id", "gene_name"), (0, "LIG"), (1, "RECB"), (2, "RECA"), (3, "ENZYME")],
            complex_composition_table=[("complex_multidata_id", "protein_multidata_id"), (20, 11), (20, 12), (21, 13)],
            interaction_table=[interaction, (0, 10, 20, "Ligand-Receptor"), (1, 21, 11, "Ligand-Receptor"),
                               (2, 13, 11, "Ligand-Receptor"), (3, 11, 12, "Adhesion-Adhesion")],
        )
        built = RECIPES["cellphonedb-pairs"]({"database": database}, {})
        self.assertEqual(lines(built.content), [["ligand", "receptor"], ["ENZYME", "RECB"], ["LIG", "RECA_RECB"]])
        self.assertIn("1 interactions of the same genes", " ".join(built.changes))

    def test_a_celltypist_model_keeps_every_number_and_name(self) -> None:
        entry = {"id": "made", "version": "v1", "facts": {"about": "a made model"}}
        built = RECIPES["celltypist-model"]({"model": model_file()}, entry)
        self.assertEqual(built.counts, {"types": 2, "genes": 3, "cells": 70})
        model = json.loads(built.content)
        self.assertEqual((model["types"], model["genes"]), (["T cells", "B cells"], ["CD3E", "MS4A1", "GENE3"]))
        self.assertEqual(model["description"], {"details": "a made model", "version": "v1", "number_celltypes": 2})
        self.assertEqual(model["weights"]["type"], "f32")
        self.assertEqual(base64.b64decode(model["weights"]["base64"]), struct.pack("<6f", 0.1, 2, -3, 4, 5, 6))
        self.assertEqual(base64.b64decode(model["means"]["base64"]), struct.pack("<3d", 0.1, 0.2, 0.3))
        with self.assertRaisesRegex(ValueError, "calls itself v1"):
            RECIPES["celltypist-model"]({"model": model_file()}, entry | {"version": "v2"})

    def test_a_model_that_is_not_whole_or_asks_for_anything_else_is_refused_and_nothing_runs(self) -> None:
        ran = ROOT / "tests" / "ran"
        call = named("os", "system") + pickled((f"touch {ran}",)) + b"R"
        refused = {
            "asks for os.system": model_file(coef_=call),
            "asks for os.getcwd": model_file(("os", "getcwd")),
            "numbers are not of 2 types": model_file(coef_=array("f4", (3, 2), bytes(24))),
            "numbers are not of": model_file(mean_=array("f8", (3,), struct.pack("<3d", 1, float("nan"), 1))),
            "no scale": model_file(scale_=array("f8", (3,), bytes(24))),
            "is there twice": model_file(features=array("O8", (3,), ["A", "B", "A"])),
            "are no names": model_file(classes_=array("O8", (2,), ["A", 1])),
            "does not scale": model_file(with_mean=pickled(False)),
        }
        for why, content in refused.items():
            with self.subTest(why), self.assertRaisesRegex((ValueError, pickle.UnpicklingError), why):
                RECIPES["celltypist-model"]({"model": content}, {"id": "made", "version": "v1"})
        self.assertFalse(ran.exists())


if __name__ == "__main__":
    unittest.main()
