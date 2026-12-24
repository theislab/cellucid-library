# Contributing to the Cellucid library

Contributions are welcome: a new source, a newer version of one, a correction to
an entry's terms or citation.

By participating, you agree to follow `CODE_OF_CONDUCT.md`. For a security issue,
follow `SECURITY.md`.

## Which repo should I contribute to?

| Repo | What it is | Contribute here when you… |
|---|---|---|
| `cellucid` | Web app (UI + state + WebGL rendering) | are fixing how a method uses an entry, or how the app downloads and keeps it |
| `cellucid-python` | Python package + CLI + Sphinx docs | are fixing `prepare`/`serve`, or any documentation page for any repository |
| `cellucid-r` | R package | are changing `cellucid_prepare()` |
| `cellucid-datasets` | The published demo catalog | are correcting a sample dataset |
| `cellucid-library` (this repo) | Gene sets, networks, ligand and receptor pairs, cell type models, gene names and positions, orthologs | are adding or correcting reference data |
| `cellucid-annotation` | Reference layout for annotation repositories | are changing the annotation schema, validation, or workflows |
| `cellucid-demo-custom-datasets` | Worked example of publishing your own datasets | are changing that tutorial or its synthetic examples |

## May it be here?

Read the source's terms **at its own site** first. It may be here when they allow
non-commercial academic sharing: share-alike, GPL, non-commercial and
no-derivatives terms included. Under no-derivatives terms nothing of the content is
changed, cut or joined; only the file format may be another, and the entry's
`LICENSE.txt` says so. A source whose terms forbid sharing, or that says nothing, is left out
until its authors say yes.

`tests/test_sources.py` holds the list of licences that may be here. A new one is
added there after reading its text, and its full text goes into `licenses/`.

## Add a source

Nothing under `library/` is written by hand: `scripts/build.py` makes it from
`sources/`.

1. **Pin the file.** `python scripts/build.py measure <address>` prints its byte
   count and SHA-256. When the address does not keep its file (a live service, a
   file replaced each month), put the file into `sources/held/` as well and name
   it in `held`.
2. **Write `sources/<source>.json`** and name it in `SOURCES` of
   `scripts/build.py`. Copy the nearest one: `hcop.json` is the smallest.

   | Key | What it holds |
   | --- | --- |
   | `name`, `site`, `about` | What the source is, in a sentence or two |
   | `files` | Each file by name: `what`, `url`, `bytes`, `sha256`, and `held` |
   | `terms` | Each licence that applies: `license` (its SPDX name), `url`, the `page` it was read at, the date (`read`), the `sentence` that allows it word for word, and what it `allows`. `record` says whose record the sentence is from when the source's own site has none. `notice` is the attribution its authors ask for, and `holder` whom the terms say to attribute the work to, where they name one. `commercial` says what a commercial user must ask, where that is so |
   | `citations` | What to cite, by a short name |
   | `entries` | The entries made of it, below |

3. **Name its entries**, one for each organism:

   | Key | What it holds |
   | --- | --- |
   | `id`, `kind`, `title`, `organism`, `genes`, `source` | As in the catalog (README, "The format") |
   | `version` | The source's own version, or the date it was read |
   | `recipe`, `inputs` | The function of `scripts/recipes.py`, and its files by role |
   | `license`, `parts` | The names, in `terms`, of the entry's licence and of what it is made of |
   | `uses` | Terms of what the build used on the way, such as orthologs |
   | `cite`, `citeParts` | What to cite, the first one first |
   | `madeFrom` | Only when the entry is computed from others |
   | `facts` | What the kind says beside, as the catalog has it (README, "The format") |

4. **Build, look, test:**

   ```bash
   python scripts/build.py fetch --entry <id>
   python scripts/build.py build --entry <id>
   node scripts/verify_catalog.mjs
   ```

   Read the entry's `LICENSE.txt`: it must say everything that was changed.

An entry keeps the gene names of its source (README, "Gene names"): a recipe
renames nothing.

**A new kind** is a function in `scripts/recipes.py`, a line in `KINDS` of
`scripts/build.py` and one in `KINDS` of `scripts/verify_catalog.mjs`, a row in
the README's table, and a parser in the web app
(`assets/js/data/library/kinds.js` in `cellucid`).

**A new version of a CellTypist model** is its line in
`sources/celltypist.json`: the new file beside the old one's, and the entry's
`version` and input. CellTypist's list is at
https://celltypist.cog.sanger.ac.uk/models/models.json.

## Versions

A published version is never changed or removed: a person's saved analysis names
it. A newer source is a new `version`, and so is the same source built another
way (`2026.2-2`). The build refuses to write other content under a published
version. The newest is first in the catalog, and is what the app offers.

A correction to a licence, a citation or a title needs no new version: change it
in `sources/` and build.

## Testing

Node.js 26 and Python 3.11 or newer, with nothing to install:

```bash
node --test tests/catalog-contract.test.mjs
python -m unittest discover -s tests -v
```

The rebuild is skipped until the sources are downloaded
(`python scripts/build.py fetch`); `CELLUCID_REQUIRE_SOURCES=1` makes that a
failure, and CI sets it.

## Style

- A comment says what the code does and why, in the present tense: no run
  numbers, no dates of our own work, no story of what was tried.
- Keep a change small: one source, or one rule. Say what changed, why, and how it
  was checked.
