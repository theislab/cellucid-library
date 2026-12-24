"""The sources' files, the terms they carry, and that a rebuild from them gives the same bytes."""

from __future__ import annotations

import base64
import datetime
import gzip
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build

DOWNLOADS = Path(os.environ.get("CELLUCID_LIBRARY_SOURCES", ROOT / ".downloads"))
# What may be offered here: each lets an academic project give the work on. A new one is added after reading its text.
ALLOWED = {
    "Apache-2.0", "AFL-3.0", "CC-BY-4.0", "CC-BY-NC-ND-4.0", "CC-BY-SA-4.0", "CC0-1.0", "GPL-3.0", "LGPL-3.0", "MIT",
}
# Terms that are no known licence, each with the reason it is allowed.
ALLOWED_AS_SAID = {
    "ensembl": "Ensembl sets no restriction on its data",
    "dorothea-a": "OmniPath records that it may be shared for any purpose with credit",
}


class SourceFiles(unittest.TestCase):
    def setUp(self) -> None:
        self.library = build.Library()

    def test_every_licence_is_one_that_may_be_offered_with_its_terms_written_down(self) -> None:
        for key, terms in self.library.terms.items():
            with self.subTest(terms=key):
                self.assertTrue(terms["license"] in ALLOWED or key in ALLOWED_AS_SAID, terms["license"])
                for needed in ("name", "sentence", "allows"):
                    self.assertTrue(terms[needed].strip())
                for address in ("url", "page"):
                    self.assertTrue(terms[address].startswith("https://"))
                self.assertLessEqual(datetime.date.fromisoformat(terms["read"]), datetime.datetime.now(tz=datetime.timezone.utc).date())
                if terms["license"] in ALLOWED:
                    self.assertTrue(build.licence_file(self.library, terms).is_file())

    def test_nothing_is_named_that_is_not_used_and_nothing_used_is_missing(self) -> None:
        used: dict[str, set[str]] = {"files": set(), "terms": set(), "citations": set()}
        for entry in self.library.entries.values():
            used["files"].update(entry["inputs"].values())
            used["terms"].update([entry["license"], *entry.get("parts", ()), *entry.get("uses", ())])
            used["citations"].update([*entry["cite"], *entry.get("citeParts", ())])
            self.assertIn("notice", self.library.terms[entry["license"]], entry["id"])
        for kind, names in used.items():
            self.assertEqual(names, set(getattr(self.library, kind)), kind)

    def test_the_catalog_and_the_readme_say_what_the_sources_say(self) -> None:
        catalog = build.read_catalog(ROOT)
        self.assertEqual([entry["id"] for entry in catalog["entries"]], list(self.library.entries))
        for entry in catalog["entries"]:
            source = self.library.entries[entry["id"]]
            self.assertEqual(entry["versions"][0]["version"], source["version"])
            self.assertEqual(entry, build.catalog_entry(self.library, source, entry["versions"]))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme, build.with_table(readme, catalog))

    def test_a_licence_file_says_what_a_commercial_user_must_ask(self) -> None:
        asking = 0
        for entry in self.library.entries.values():
            text = (ROOT / "library" / self.library.path(entry)).with_name("LICENSE.txt").read_text(encoding="utf-8")
            for key in [entry["license"], *entry.get("parts", ()), *entry.get("uses", ())]:
                if ask := self.library.terms[key].get("commercial"):
                    asking += 1
                    self.assertIn(" ".join(ask.split())[1:], " ".join(text.split()), entry["id"])
        self.assertGreater(asking, 0)

    def test_a_model_cites_the_data_its_authors_name(self) -> None:
        """A model says itself where its data are from; what is cited beside its paper is that."""
        checked = 0
        for entry in self.library.entries.values():
            if entry["kind"] != "celltypist-model":
                continue
            packed = (ROOT / "library" / self.library.path(entry)).read_bytes()
            source = json.loads(gzip.decompress(packed))["description"]["source"]
            if source not in ("", "TBD"):
                cited = [self.library.citations[key]["url"].removeprefix("https://") for key in entry["cite"]]
                self.assertIn(source.removeprefix("https://"), cited, entry["id"])
                checked += 1
        self.assertGreater(checked, 0)

    def test_a_file_held_here_has_the_recorded_bytes(self) -> None:
        sources = build.Sources(self.library, DOWNLOADS)
        held = {record["held"]: name for name, record in self.library.files.items() if "held" in record}
        self.assertEqual({path.relative_to(ROOT).as_posix() for path in (ROOT / "sources/held").iterdir()}, set(held))
        for name in held.values():
            sources.read(name)

    def test_a_compressed_file_names_no_time_and_holds_its_content(self) -> None:
        content = b"a gene\n" * 1000
        self.assertEqual(gzip.decompress(build.compress(content)), content)
        self.assertEqual(build.compress(content)[3:8], bytes(5))


class Rebuild(unittest.TestCase):
    def setUp(self) -> None:
        self.library = build.Library()
        self.sources = build.Sources(self.library, DOWNLOADS)
        if missing := [name for name in self.library.files if not self.sources.place(name).is_file()]:
            if os.environ.get("CELLUCID_REQUIRE_SOURCES") == "1":
                self.fail(f"not downloaded: {', '.join(missing)}")
            self.skipTest("the sources are not downloaded: python scripts/build.py fetch")

    def test_a_rebuild_gives_the_same_bytes(self) -> None:
        self.assertEqual(
            build.differing(ROOT, build.make_all(self.library, self.sources, list(self.library.entries))), []
        )

    def test_a_models_numbers_and_names_stand_in_the_published_file_byte_for_byte(self) -> None:
        """No reader of pickles takes part: the bytes are looked for in the file itself."""
        for entry in self.library.entries.values():
            if entry["kind"] != "celltypist-model":
                continue
            published = self.sources.read(entry["inputs"]["model"])
            packed = (ROOT / "library" / self.library.path(entry)).read_bytes()
            model = json.loads(gzip.decompress(packed))
            for numbers in ("weights", "intercepts", "means", "scales"):
                self.assertIn(base64.b64decode(model[numbers]["base64"]), published, f"{entry['id']} {numbers}")
            for names in ("types", "genes"):
                at = 0
                for name in model[names]:
                    at = published.find(name.encode(), at)
                    self.assertGreaterEqual(at, 0, f"{entry['id']} {name}")


if __name__ == "__main__":
    unittest.main()
