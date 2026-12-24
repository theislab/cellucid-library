/**
 * Holds the tree to the catalog: every file `library/library.json` names is
 * there with the bytes, the digest and the counts it says, every folder has
 * its LICENSE.txt, and nothing else is there.
 *
 *     node scripts/verify_catalog.mjs
 *
 * It reads a file as the app does: gunzip, SHA-256 of what was inside, then the
 * parser of the entry's kind. README.md, "The format", says the same in words.
 * A new kind is one line of `KINDS`.
 */

import { createHash } from 'node:crypto';
import { existsSync, realpathSync } from 'node:fs';
import { readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

const ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const VERSION = /^[A-Za-z0-9][A-Za-z0-9._-]*$/;
/** Whose genes an entry names; `macaque` is a cynomolgus or a rhesus monkey. */
const ORGANISMS = ['human', 'mouse', 'human-mouse', 'macaque', 'pig'];
/** What GitHub takes in one file. */
const LARGEST_FILE = 100 * 1000 * 1000;

function refuse(where, why) {
  throw new Error(`${where}: ${why}`);
}

/** Refuses a key `value` may not have and a needed one it lacks. */
function keys(where, value, needed, optional = []) {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) refuse(where, 'is not an object');
  for (const key of Object.keys(value)) {
    if (!needed.includes(key) && !optional.includes(key)) refuse(where, `has the unknown key "${key}"`);
  }
  for (const key of needed) if (!(key in value)) refuse(where, `has no "${key}"`);
}

function text(where, value) {
  if (typeof value !== 'string' || value.trim() === '' || value !== value.trim()) refuse(where, 'is not a text');
}

function address(where, value) {
  text(where, value);
  if (new URL(value).protocol !== 'https:') refuse(where, `${value} is not an https address`);
}

function count(where, value) {
  if (!Number.isSafeInteger(value) || value < 0) refuse(where, `${value} is not a count`);
}

/** The rows of a table whose first line is exactly `header` (any of several), each with a value in every column but the `open` ones. */
function table(where, content, headers, open = []) {
  const lines = content.split('\n');
  if (lines.pop() !== '') refuse(where, 'does not end with a line feed');
  const header = headers.find(columns => columns.join('\t') === lines[0]);
  if (header === undefined) refuse(where, `begins with "${lines[0]}"`);
  return lines.slice(1).map((line, index) => {
    const cells = line.split('\t');
    if (cells.length !== header.length) refuse(where, `line ${index + 2} has ${cells.length} columns`);
    cells.forEach((cell, column) => {
      if (cell === '' && !open.includes(header[column])) refuse(where, `line ${index + 2} has no ${header[column]}`);
    });
    return cells;
  });
}

function once(where, values, what) {
  const seen = new Set();
  for (const value of values) {
    if (seen.has(value)) refuse(where, `${what} "${value.replaceAll('\t', ' > ')}" is there twice`);
    seen.add(value);
  }
  return seen.size;
}

/** GMT: a set a line, its name, an address, then its genes. */
function geneSets(where, content) {
  const lines = content.split('\n');
  if (lines.pop() !== '') refuse(where, 'does not end with a line feed');
  const genes = new Set();
  const names = lines.map(line => {
    const [name, about, ...members] = line.split('\t');
    if (!name || !about || members.length === 0 || members.includes('')) refuse(where, `the set "${name}" is not whole`);
    once(where, members, `in ${name} the gene`);
    for (const gene of members) genes.add(gene);
    return name;
  });
  return { sets: once(where, names, 'the set'), genes: genes.size };
}

function network(where, content) {
  const rows = table(where, content, [['source', 'target', 'weight'], ['source', 'target', 'weight', 'padj']]);
  for (const [source, target, weight, padj] of rows) {
    if (!Number.isFinite(Number(weight)) || Number(weight) === 0) refuse(where, `${source} > ${target} has the weight ${weight}`);
    if (padj !== undefined && !(Number(padj) >= 0 && Number(padj) <= 1)) refuse(where, `${source} > ${target} has the padj ${padj}`);
  }
  return {
    sources: new Set(rows.map(row => row[0])).size,
    genes: new Set(rows.map(row => row[1])).size,
    edges: once(where, rows.map(row => `${row[0]}\t${row[1]}`), 'the pair'),
  };
}

function geneNames(where, content) {
  const rows = table(where, content, [['id', 'symbol', 'former']], ['former']);
  const symbols = new Set(rows.map(row => row[1]));
  // The accessions of one gene repeat its former names, so a name may be there again, but with one symbol alone.
  const leadsTo = new Map();
  for (const [, symbol, former] of rows) {
    for (const name of former === '' ? [] : former.split('|')) {
      if (name === '') refuse(where, `${symbol} has an empty former name`);
      if (symbols.has(name)) refuse(where, `"${name}" is a former name of ${symbol} and a name in use`);
      if ((leadsTo.get(name) ?? symbol) !== symbol) refuse(where, `"${name}" is a former name of ${leadsTo.get(name)} and of ${symbol}`);
      leadsTo.set(name, symbol);
    }
  }
  return { genes: once(where, rows.map(row => row[0]), 'the gene'), former: leadsTo.size };
}

/** Several genes may have one name: a reader is told all of them (README, "Common names"). */
function geneAliases(where, content) {
  const rows = table(where, content, [['symbol', 'name', 'aliases']], ['aliases']);
  const aliases = new Set();
  for (const [symbol, name, others] of rows) {
    const own = others === '' ? [] : others.split('|');
    once(where, [symbol, ...own], `of the names of ${symbol}`);
    if (own.some(other => other === '' || other === name)) refuse(where, `${symbol} has an empty other name, or its full name again`);
    for (const other of own) aliases.add(other);
  }
  return { genes: once(where, rows.map(row => row[0]), 'the gene'), aliases: aliases.size };
}

/** Where each gene lies: the genes of a chromosome together and in the order of their first bases, each arm once along it. */
function genePositions(where, content) {
  const rows = table(where, content, [['id', 'symbol', 'chromosome', 'start', 'end', 'arm']], ['symbol']);
  const runs = { chromosome: [], arm: [] };
  let before = 0;
  for (const [id, , chromosome, start, end, arm] of rows) {
    if (!/^[1-9]\d*$/.test(start) || !/^[1-9]\d*$/.test(end) || Number(end) < Number(start)) refuse(where, `${id} lies from ${start} to ${end}`);
    if (![chromosome, `${chromosome}p`, `${chromosome}q`].includes(arm)) refuse(where, `${id} on chromosome ${chromosome} has the arm ${arm}`);
    if (chromosome !== runs.chromosome.at(-1)) before = 0;
    if (Number(start) < before) refuse(where, `${id} begins before the gene above it`);
    before = Number(start);
    if (chromosome !== runs.chromosome.at(-1)) runs.chromosome.push(chromosome);
    if (arm !== runs.arm.at(-1)) runs.arm.push(arm);
  }
  return {
    genes: once(where, rows.map(row => row[0]), 'the gene'),
    chromosomes: once(where, runs.chromosome, 'the chromosome'),
    arms: once(where, runs.arm, 'the arm'),
  };
}

function orthologs(where, content) {
  const rows = table(where, content, [['human', 'human_id', 'mouse', 'mouse_id', 'sources']], ['human_id', 'mouse_id']);
  for (const [human, , mouse, , sources] of rows) {
    if (!/^[1-9]\d*$/.test(sources)) refuse(where, `${human} > ${mouse} has the number of sources "${sources}"`);
  }
  return {
    pairs: once(where, rows.map(row => row.slice(0, 4).join('\t')), 'the pair'),
    human: new Set(rows.map(row => row[0])).size,
    mouse: new Set(rows.map(row => row[2])).size,
  };
}

/** Pairs of a ligand and a receptor, each a gene, or the genes of a complex with `_` between them. */
function ligandReceptor(where, content) {
  const rows = table(where, content, [['ligand', 'receptor']]);
  const genes = rows.flat().flatMap(side => side.split('_'));
  if (genes.includes('')) refuse(where, 'a complex has a part without a name');
  return { pairs: once(where, rows.map(row => row.join('\t')), 'the pair'), genes: new Set(genes).size, members: genes.length };
}

/** A model's array: how many finite numbers it holds. */
const NUMBERS = { f32: Float32Array, f64: Float64Array };
function numbers(where, value, expected) {
  keys(where, value, ['type', 'base64']);
  if (!Object.hasOwn(NUMBERS, value.type)) refuse(where, `its type is "${value.type}"`);
  const read = new NUMBERS[value.type](Uint8Array.from(Buffer.from(value.base64, 'base64')).buffer);
  if (read.length !== expected) refuse(where, `holds ${read.length} numbers, not ${expected}`);
  if (!read.every(Number.isFinite)) refuse(where, 'holds a value that is no number');
  return read;
}

/** A CellTypist model: what it says of itself, its types and genes, and the numbers that score a cell. */
function celltypistModel(where, content) {
  if (!content.endsWith('\n')) refuse(where, 'does not end with a line feed');
  const model = JSON.parse(content);
  keys(where, model, ['description', 'cells', 'types', 'genes', 'weights', 'intercepts', 'means', 'scales']);
  count(`${where} cells`, model.cells);
  for (const names of ['types', 'genes']) {
    // A name stands as its authors wrote it, a space at its end included.
    if (!model[names].every(name => typeof name === 'string' && name.trim() !== '')) refuse(where, `one of its ${names} has no name`);
    once(where, model[names], `of its ${names}`);
  }
  const [types, genes] = [model.types.length, model.genes.length];
  numbers(`${where} weights`, model.weights, types * genes);
  numbers(`${where} intercepts`, model.intercepts, types);
  numbers(`${where} means`, model.means, genes);
  if (!numbers(`${where} scales`, model.scales, genes).every(scale => scale > 0)) refuse(`${where} scales`, 'holds one that is not above 0');
  return { types, genes, cells: model.cells };
}

/** Each kind: its file's extension, the parser that says what a file of it holds, and the `facts` an entry of it gives. */
export const KINDS = Object.freeze({
  'gene-sets': Object.freeze({ extension: 'gmt', read: geneSets }),
  network: Object.freeze({ extension: 'tsv', read: network }),
  'ligand-receptor': Object.freeze({ extension: 'tsv', read: ligandReceptor }),
  'celltypist-model': Object.freeze({ extension: 'json', read: celltypistModel, facts: Object.freeze(['about']) }),
  'gene-names': Object.freeze({ extension: 'tsv', read: geneNames }),
  'gene-aliases': Object.freeze({ extension: 'tsv', read: geneAliases }),
  'gene-positions': Object.freeze({ extension: 'tsv', read: genePositions }),
  orthologs: Object.freeze({ extension: 'tsv', read: orthologs }),
});

/** Refuses a catalog that is not of the format (README, "The format"). */
export function checkCatalog(catalog) {
  keys('library.json', catalog, ['schema', 'entries']);
  if (catalog.schema !== 1) refuse('library.json', `its schema is ${catalog.schema}, not 1`);
  if (!Array.isArray(catalog.entries) || catalog.entries.length === 0) refuse('library.json', 'has no entries');
  once('library.json', catalog.entries.map(entry => String(entry?.id)), 'the entry');
  for (const entry of catalog.entries) {
    const where = String(entry?.id);
    keys(where, entry, ['id', 'kind', 'title', 'organism', 'genes', 'license', 'citation', 'source', 'versions'], ['madeFrom', 'facts']);
    if (!ID.test(entry.id)) refuse(where, 'its id is not small letters, digits and hyphens');
    const kind = Object.hasOwn(KINDS, entry.kind) ? KINDS[entry.kind] : refuse(where, `its kind "${entry.kind}" is unknown`);
    if (kind.facts !== undefined || 'facts' in entry) {
      keys(`${where} facts`, entry.facts, kind.facts ?? []);
      for (const fact of Object.values(entry.facts)) text(`${where} facts`, fact);
    }
    text(`${where} title`, entry.title);
    if (!ORGANISMS.includes(entry.organism)) refuse(where, `its organism is "${entry.organism}"`);
    if (!['symbol', 'ensembl'].includes(entry.genes)) refuse(where, `its genes are named by "${entry.genes}"`);

    keys(`${where} license`, entry.license, ['name', 'url'], ['holder', 'parts']);
    text(`${where} license`, entry.license.name);
    address(`${where} license`, entry.license.url);
    if ('holder' in entry.license) text(`${where} license holder`, entry.license.holder);
    for (const part of entry.license.parts ?? []) {
      keys(`${where} license part`, part, ['name', 'license', 'url']);
      text(`${where} license part`, part.name);
      text(`${where} license part`, part.license);
      address(`${where} license part`, part.url);
    }
    keys(`${where} citation`, entry.citation, ['text', 'url']);
    text(`${where} citation`, entry.citation.text);
    address(`${where} citation`, entry.citation.url);
    // The address of the first work cited follows that work, never the last one.
    if (!entry.citation.text.includes(entry.citation.url)) refuse(`${where} citation`, 'has a text without its address');
    address(`${where} source`, entry.source);
    if ('madeFrom' in entry) {
      keys(`${where} madeFrom`, entry.madeFrom, ['dataset', 'license', 'script', 'versions']);
      for (const key of ['dataset', 'license', 'script']) text(`${where} madeFrom`, entry.madeFrom[key]);
      for (const version of Object.values(entry.madeFrom.versions)) text(`${where} madeFrom`, version);
    }

    if (!Array.isArray(entry.versions) || entry.versions.length === 0) refuse(where, 'has no version');
    once(where, entry.versions.map(version => String(version?.version)), 'the version');
    for (const version of entry.versions) {
      const which = `${where} ${version?.version}`;
      keys(which, version, ['version', 'path', 'bytes', 'sha256', 'counts']);
      if (!VERSION.test(version.version)) refuse(which, 'its version cannot name a folder');
      const place = `${entry.id}/${version.version}/${entry.id}.${kind.extension}.gz`;
      if (version.path !== place) refuse(which, `its path is ${version.path}, not ${place}`);
      count(which, version.bytes);
      if (!/^[0-9a-f]{64}$/.test(version.sha256)) refuse(which, 'its sha256 is not a SHA-256');
      for (const value of Object.values(version.counts)) count(`${which} counts`, value);
    }
  }
  return catalog;
}

/** Refuses a version whose file or LICENSE.txt is not what the catalog says. */
async function checkVersion(library, entry, version) {
  const where = version.path;
  const file = path.join(library, ...version.path.split('/'));
  if (!existsSync(file)) refuse(where, 'is not there');
  const packed = await readFile(file);
  if (packed.length !== version.bytes) refuse(where, `has ${packed.length} bytes, not ${version.bytes}`);
  if (packed.length > LARGEST_FILE) refuse(where, 'is larger than GitHub takes');
  // A gzip header with a time or a file name in it would differ from build to build.
  if (packed.readUInt32LE(4) !== 0 || packed[3] !== 0) refuse(where, 'its gzip header names a time or a file');
  const content = gunzipSync(packed);
  const digest = createHash('sha256').update(content).digest('hex');
  if (digest !== version.sha256) refuse(where, `holds ${digest}, not ${version.sha256}`);
  const found = KINDS[entry.kind].read(where, new TextDecoder('utf-8', { fatal: true }).decode(content));
  if (JSON.stringify(found) !== JSON.stringify(version.counts)) {
    refuse(where, `holds ${JSON.stringify(found)}, not ${JSON.stringify(version.counts)}`);
  }

  const licence = path.join(path.dirname(file), 'LICENSE.txt');
  if (!existsSync(licence)) refuse(where, 'has no LICENSE.txt beside it');
  return readFile(licence, 'utf8');
}

/** Refuses a newest version whose LICENSE.txt leaves out something the catalog says of its terms. */
function checkLicence(entry, version, licence) {
  const flat = licence.replaceAll(/\s+/g, ' ');
  const parts = (entry.license.parts ?? []).flatMap(part => [part.name, part.license, part.url]);
  for (const said of [version.path, entry.license.name, entry.license.url, entry.license.holder ?? '', entry.citation.url, ...parts]) {
    if (!flat.includes(said)) refuse(`${path.posix.dirname(version.path)}/LICENSE.txt`, `does not name ${said}`);
  }
}

/** Every file below `folder`, as paths with forward slashes. */
async function filesBelow(folder) {
  const found = await readdir(folder, { recursive: true, withFileTypes: true });
  return found.filter(item => !item.isDirectory())
    .map(item => path.relative(folder, path.join(item.parentPath, item.name)).replaceAll(path.sep, '/'));
}

/** Checks the library below `root` and gives its catalog; the first thing that is wrong is thrown, naming it. */
export async function verifyLibrary(root = ROOT) {
  const library = path.join(root, 'library');
  const catalog = checkCatalog(JSON.parse(await readFile(path.join(library, 'library.json'), 'utf8')));
  const known = new Set(['library.json']);
  for (const entry of catalog.entries) {
    for (const [index, version] of entry.versions.entries()) {
      const licence = await checkVersion(library, entry, version);
      if (index === 0) checkLicence(entry, version, licence);
      known.add(version.path).add(`${path.posix.dirname(version.path)}/LICENSE.txt`);
    }
  }
  for (const file of await filesBelow(library)) if (!known.has(file)) refuse(`library/${file}`, 'the catalog does not name it');
  return catalog;
}

/**
 * The published versions of `earlier` catalogs that `now` no longer has as
 * they were: a file once published is never changed or removed.
 */
export function lostVersions(earlier, now) {
  const versionsOf = catalog => catalog.entries.flatMap(entry => entry.versions.map(version => (
    `${entry.id} ${version.version} ${version.sha256}`
  )));
  const kept = new Set(versionsOf(now));
  return [...new Set(earlier.flatMap(versionsOf))].filter(version => !kept.has(version));
}

// Node names a module by its real path and process.argv[1] by the path that was typed: compared as they are, a check
// started through a link would do nothing and exit 0.
const typed = process.argv[1];
if (typed !== undefined && existsSync(typed) && realpathSync(typed) === realpathSync(fileURLToPath(import.meta.url))) {
  try {
    const { entries } = await verifyLibrary();
    const versions = entries.flatMap(entry => entry.versions);
    const megabytes = versions.reduce((sum, version) => sum + version.bytes, 0) / 1e6;
    console.log(`${entries.length} entries, ${versions.length} versions, ${megabytes.toFixed(1)} MB: the files are what the catalog says`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
