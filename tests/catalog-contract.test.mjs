/**
 * The library as published: the tree is what its catalog says, a damaged copy
 * is refused, and nothing once published is gone.
 */

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { gzipSync } from 'node:zlib';

import { KINDS, ROOT, checkCatalog, lostVersions, verifyLibrary } from '../scripts/verify_catalog.mjs';

const packed = (type, values) => ({ type, base64: Buffer.from(new { f32: Float32Array, f64: Float64Array }[type](values).buffer).toString('base64') });

/** A model of two types and two genes, with `changed` in place of what it holds. */
const model = (changed = {}) => `${JSON.stringify({
  description: { details: 'made' }, cells: 9, types: ['B', 'A'], genes: ['CD4', 'CD8A'], weights: packed('f32', [1, 2, 3, 4]),
  intercepts: packed('f32', [0, 1]), means: packed('f64', [0, 0]), scales: packed('f64', [1, 2]), ...changed,
})}\n`;

/** One small file of each kind, with the counts it holds. */
const SMALL = {
  'gene-sets': ['SET_A\thttps://example.org/a\tCD4\tCD8A\nSET_B\thttps://example.org/b\tCD4\n', { sets: 2, genes: 2 }],
  network: ['source\ttarget\tweight\tpadj\nTNFa\tCD4\t-1.5\t0.01\n', { sources: 1, genes: 1, edges: 1 }],
  'ligand-receptor': ['ligand\treceptor\nCD40LG\tCD40\nTGFB1\tTGFBR1_TGFBR2\n', { pairs: 2, genes: 5, members: 5 }],
  'celltypist-model': [model(), { types: 2, genes: 2, cells: 9 }],
  'gene-names': [
    'id\tsymbol\tformer\nENSG1\tCD4\t\nENSG2\tNEW\tOLD|OLDER\n', { genes: 2, former: 2 },
  ],
  // Two genes may have one name.
  'gene-aliases': ['symbol\tname\taliases\nA1\ta gene\tOLD|CD1\nB1\tanother\tCD1\nC1\ta third\t\n', { genes: 3, aliases: 2 }],
  'gene-positions': [
    'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tCD4\t1\t5\t9\t1p\nENSG2\t\t1\t5\t8\t1q\nENSG3\tCD8A\tX\t1\t1\tX\n',
    { genes: 3, chromosomes: 2, arms: 3 },
  ],
  orthologs: [
    'human\thuman_id\tmouse\tmouse_id\tsources\nCD4\tENSG00000010610\tCd4\t\t9\n', { pairs: 1, human: 1, mouse: 1 },
  ],
};

function versionOf(id, kind, content, counts) {
  return {
    version: '1',
    path: `${id}/1/${id}.${KINDS[kind].extension}.gz`,
    bytes: gzipSync(content).length,
    sha256: createHash('sha256').update(content).digest('hex'),
    counts,
  };
}

/** A library of one entry a kind in a folder of its own, removed when the test ends. */
async function smallLibrary(t) {
  const root = await mkdtemp(path.join(tmpdir(), 'cellucid-library-'));
  t.after(() => rm(root, { recursive: true }));
  const entries = Object.entries(SMALL).map(([kind, [content, counts]]) => ({
    id: `a-${kind}`,
    kind,
    title: 'A',
    organism: 'human',
    genes: 'symbol',
    license: { name: 'CC-BY-4.0', url: 'https://example.org/by', parts: [{ name: 'Part', license: 'CC0-1.0', url: 'https://example.org/part' }] },
    citation: { text: 'A et al. https://example.org/paper; B et al. https://example.org/other', url: 'https://example.org/paper' },
    source: 'https://example.org/',
    versions: [versionOf(`a-${kind}`, kind, content, counts)],
    ...(KINDS[kind].facts === undefined ? {} : { facts: Object.fromEntries(KINDS[kind].facts.map(fact => [fact, 'made'])) }),
  }));
  const place = (...parts) => path.join(root, 'library', ...parts);
  for (const entry of entries) {
    const [version] = entry.versions;
    await mkdir(path.dirname(place(version.path)), { recursive: true });
    await writeFile(place(version.path), gzipSync(SMALL[entry.kind][0]));
    await writeFile(place(entry.id, '1', 'LICENSE.txt'), [
      version.path, 'CC-BY-4.0', 'https://example.org/by', 'https://example.org/paper', 'Part', 'CC0-1.0', 'https://example.org/part',
    ].join('\n'));
  }
  const catalog = { schema: 1, entries };
  const save = () => writeFile(place('library.json'), JSON.stringify(catalog));
  await save();
  return { root, catalog, place, save };
}

test('the library is what its catalog says', async () => {
  await verifyLibrary();
});

test('a library with one entry of each kind passes', async t => {
  const { root } = await smallLibrary(t);
  assert.equal((await verifyLibrary(root)).entries.length, Object.keys(KINDS).length);
});

test('a catalog that is not of the format is refused', async t => {
  const { catalog } = await smallLibrary(t);
  const damages = {
    'unknown key "more"': copy => { copy.entries[0].more = 1; },
    'unknown key "note"': copy => { copy.entries[0].versions[0].note = ''; },
    'has no "license"': copy => { delete copy.entries[0].license; },
    'has no "citation"': copy => { delete copy.entries[0].citation; },
    'is not a text': copy => { copy.entries[0].citation.text = ''; },
    'has a text without its address': copy => { copy.entries[0].citation.text = 'A et al. B et al. https://example.org/other'; },
    'is not an https address': copy => { copy.entries[0].source = 'http://example.org/'; },
    'schema is 2': copy => { copy.schema = 2; },
    'kind "other" is unknown': copy => { copy.entries[0].kind = 'other'; },
    'unknown key "about"': copy => { copy.entries[0].facts = { about: 'x' }; },
    'facts: is not an object': copy => { delete copy.entries.find(entry => entry.kind === 'celltypist-model').facts; },
    'its organism is "yeast"': copy => { copy.entries[0].organism = 'yeast'; },
    'kind "constructor" is unknown': copy => { copy.entries[0].kind = 'constructor'; },
    'is there twice': copy => { copy.entries.push(copy.entries[0]); },
    'its path is': copy => { copy.entries[0].versions[0].path = '../elsewhere.gz'; },
    'is not a SHA-256': copy => { copy.entries[0].versions[0].sha256 = 'abc'; },
  };
  for (const [why, damage] of Object.entries(damages)) {
    const copy = structuredClone(catalog);
    damage(copy);
    assert.throws(() => checkCatalog(copy), error => error.message.includes(why), why);
  }
});

test('a tree that is not what its catalog says is refused', async t => {
  const damages = {
    'is not there': ({ place, version }) => rm(place(version.path)),
    'has no LICENSE.txt': ({ place, entry }) => rm(place(entry.id, '1', 'LICENSE.txt')),
    'does not name https://example.org/part': async ({ place, entry }) => {
      const licence = place(entry.id, '1', 'LICENSE.txt');
      await writeFile(licence, (await readFile(licence, 'utf8')).replace('https://example.org/part', ''));
    },
    'the catalog does not name it': ({ place }) => writeFile(place('stray.txt'), 'x'),
    'bytes, not': ({ place, version }) => writeFile(place(version.path), 'x'),
    'holds': async ({ place, version, save }) => {
      const other = gzipSync('SET_A\thttps://example.org/a\tCD8A\n');
      version.bytes = other.length;
      await writeFile(place(version.path), other);
      await save();
    },
    'names a time or a file': async ({ place, version }) => {
      const packed = await readFile(place(version.path));
      packed.writeUInt32LE(1, 4);
      await writeFile(place(version.path), packed);
    },
  };
  for (const [why, damage] of Object.entries(damages)) {
    const small = await smallLibrary(t);
    const [entry] = small.catalog.entries;
    await damage({ ...small, entry, version: entry.versions[0] });
    await assert.rejects(verifyLibrary(small.root), error => error.message.includes(why), why);
  }
});

test('a file that is not of its kind, or holds other than its counts, is refused', () => {
  const refused = {
    'gene-sets': ['SET_A\thttps://example.org/a\n', 'SET_A\thttps://example.org/a\tCD4\tCD4\n', 'SET_A\thttps://example.org/a\tCD4'],
    network: ['source\ttarget\nA\tB\n', 'source\ttarget\tweight\nA\tB\tx\n', 'source\ttarget\tweight\nA\tB\t1\nA\tB\t-1\n'],
    'ligand-receptor': ['ligand\treceptor\nA\t\n', 'ligand\treceptor\nA\tB__C\n', 'ligand\treceptor\nA\tB\nA\tB\n'],
    'celltypist-model': [
      model().trimEnd(), model({ more: 1 }), model({ cells: -1 }), model({ types: ['A', 'A'] }), model({ genes: ['CD4', ''] }),
      model({ genes: ['CD4'] }), model({ weights: packed('f32', [1, 2, 3, NaN]) }), model({ weights: { type: 'i8', base64: '' } }),
      model({ intercepts: packed('f32', [0]) }), model({ scales: packed('f64', [1, 0]) }),
    ],
    'gene-positions': [
      'id\tsymbol\tchromosome\tstart\tend\nENSG1\tA\t1\t5\t9\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\n\tA\t1\t5\t9\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t0\t9\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t4\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t9\t2p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t9\t1p\nENSG2\tB\t1\t4\t9\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t9\t1p\nENSG1\tB\t1\t6\t9\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t9\t1p\nENSG2\tB\t2\t5\t9\t2p\nENSG3\tC\t1\t6\t9\t1p\n',
      'id\tsymbol\tchromosome\tstart\tend\tarm\nENSG1\tA\t1\t5\t9\t1p\nENSG2\tB\t1\t6\t9\t1q\nENSG3\tC\t1\t7\t9\t1p\n',
    ],
    'gene-names': [
      'id\tsymbol\nENSG1\tA\n',
      'id\tsymbol\tformer\nENSG1\t\t\n',
      'id\tsymbol\tformer\nENSG1\tA\t\nENSG1\tB\t\n',
      'id\tsymbol\tformer\nENSG1\tA\tOLD||OLDER\n',
      'id\tsymbol\tformer\nENSG1\tA\tB\nENSG2\tB\t\n',
      'id\tsymbol\tformer\nENSG1\tA\tOLD\nENSG2\tB\tOLD\n',
    ],
    'gene-aliases': [
      'symbol\taliases\nA1\tOLD\n',
      'symbol\tname\taliases\nA1\t\tOLD\n',
      'symbol\tname\taliases\nA1\ta gene\tOLD||CD1\n',
      'symbol\tname\taliases\nA1\ta gene\tA1\n',
      'symbol\tname\taliases\nA1\ta gene\ta gene\n',
      'symbol\tname\taliases\nA1\ta gene\t\nA1\tanother\t\n',
    ],
    orthologs: ['human\thuman_id\tmouse\tmouse_id\tsources\nCD4\t\tCd4\t\t0\n'],
  };
  for (const [kind, contents] of Object.entries(refused)) {
    assert.deepEqual(KINDS[kind].read(kind, SMALL[kind][0]), SMALL[kind][1]);
    for (const content of contents) assert.throws(() => KINDS[kind].read(kind, content), undefined, content);
  }
});

test('every version ever published is still there', async t => {
  const now = JSON.parse(await readFile(path.join(ROOT, 'library', 'library.json'), 'utf8'));
  const without = structuredClone(now);
  const [gone] = without.entries.shift().versions;
  assert.equal(lostVersions([now], now).length, 0);
  assert.ok(lostVersions([now], without).some(version => version.includes(gone.sha256)));

  if (!existsSync(path.join(ROOT, '.git'))) return t.skip('not a Git checkout');
  const git = (...words) => execFileSync('git', ['-C', ROOT, ...words], { encoding: 'utf8', maxBuffer: 2 ** 30 });
  assert.equal(git('rev-parse', '--is-shallow-repository').trim(), 'false', 'the whole history is needed');
  const commits = git('log', '--format=%H', '--diff-filter=AM', '--', 'library/library.json').split('\n').filter(Boolean);
  const earlier = commits.map(commit => JSON.parse(git('show', `${commit}:library/library.json`)));
  assert.deepEqual(lostVersions(earlier, now), []);
});
