#!/usr/bin/env python3
"""Write the language packages (Python, npm, Rust, Ruby, PHP) for the NL dataset.
Run from the dataset folder: python3 packages/scripts/write_packages.py
All packages bundle the CSV files from data/ unchanged."""
import json, os, shutil, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PKG = os.path.join(ROOT, 'packages')
meta = json.load(open(os.path.join(ROOT, 'metadata.json'), encoding='utf-8'))
VERSION = '1.0.0'
HOME = 'https://teste-de-cidadania.com/'
REPO = 'https://github.com/nesravomigarbi/teste-de-cidadania-portugal-2026'
PHPREPO = 'https://github.com/nesravomigarbi/teste-de-cidadania-portugal-php'
TITLE = meta['title']
SUMMARY = 'Portuguese nationality statistics (INE acquisitions 2008-2025, Eurostat 1998-2024, Central Registry 1995-2024, IRN applications 2020-2025), CIPLE A2 exam data and the 2026 citizenship test rules as CSV.'
CSVS = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'data', '*.csv')))
TABLES = [c[:-4] for c in CSVS]
LICENSE_TXT = open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read()
CITATION = open(os.path.join(ROOT, 'CITATION.cff'), encoding='utf-8').read()
MAIN = 'ine_aquisicao_nacionalidade_por_tipo_2008_2025'

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)

def copy_data(dest):
    os.makedirs(dest, exist_ok=True)
    for c in CSVS:
        shutil.copyfile(os.path.join(ROOT, 'data', c), os.path.join(dest, c))

USAGE = {
 'python': ('pip install teste-de-cidadania-portugal', '''```python
import teste_de_cidadania_portugal as tc_pt

rows = tc_pt.naturalisations(tipo="casamento_uniao_facto")          # 2008-2025
print(tc_pt.naturalisations(ano=2025, tipo="total"))   # 25829
rules = tc_pt.table("regras_nacionalidade_teste")       # any CSV as a list of dicts
print(tc_pt.TABLES)
```'''),
 'npm': ('npm install teste-de-cidadania-portugal', '''```js
import { naturalisations, table, TABLES } from "teste-de-cidadania-portugal";

console.log(naturalisations({ ano: 2025, tipo: "total" })); // 25829
const casamento = naturalisations({ tipo: "casamento_uniao_facto" });                              // rows 2008-2025
const rules = table("regras_nacionalidade_teste");          // any CSV as an array of objects
```'''),
 'rust': ('cargo add teste-de-cidadania-portugal', '''```rust
use teste_de_cidadania_portugal as tc_pt;

fn main() {
    let rows = tc_pt::table("ine_aquisicao_nacionalidade_por_tipo_2008_2025").unwrap();
    let total_2025 = rows.iter()
        .find(|r| r["ano"] == "2025" && r["tipo"] == "total")
        .map(|r| r["aquisicoes"].clone());
    assert_eq!(total_2025.as_deref(), Some("25829"));
    let csv: &str = tc_pt::raw_csv("regras_nacionalidade_teste").unwrap();
    println!("{} tables, {} bytes", tc_pt::TABLES.len(), csv.len());
}
```'''),
 'ruby': ('gem install teste_de_cidadania_portugal', '''```ruby
require "teste_de_cidadania_portugal"

TesteDeCidadaniaPortugal.naturalisations(ano: 2025, tipo: "total") # => 25829
TesteDeCidadaniaPortugal.naturalisations(tipo: "casamento_uniao_facto")                              # rows 2008-2025
TesteDeCidadaniaPortugal.table("regras_nacionalidade_teste")    # any CSV as an array of hashes
```'''),
 'php': ('composer require nesravomigarbi/teste-de-cidadania-portugal', '''```php
use NesraVomigarbi\\TesteDeCidadaniaPortugal\\Dataset;

Dataset::naturalisations(2025, 'total');   // 25829
Dataset::table('regras_nacionalidade_teste'); // any CSV as an array of rows
```'''),
}

def readme(lang):
    inst, use = USAGE[lang]
    tables = '\n'.join(f'- `{t}`' for t in TABLES)
    repo = PHPREPO if lang == 'php' else REPO
    return f'''# teste-de-cidadania-portugal

Data package from **[Teste de Cidadania (teste-de-cidadania.com)]({HOME})**, an independent site that explains the new Portuguese citizenship test (teste de nacionalidade), the CIPLE A2 exam and the route to Portuguese nationality, and has a free practice test. {SUMMARY}

Interactive practice tool built on this dataset: [Teste de Cidadania]({HOME})

Data package for the dataset *{TITLE}* (version {VERSION}).

- **Source repository:** {REPO}
- **License:** CC BY 4.0 (see `LICENSE`)

It bundles INE figures on every acquisition of Portuguese nationality by foreigners since 2008 (by legal ground, sex and residence), Eurostat series 1998-2024 and by former citizenship, Central Registry nationality acts 1995-2024, IRN applications and backlog 2020 - June 2025, CAPLE language-exam data (CIPLE = A2) and the rules of the 2026 Nationality Law, each with its source.

## Install

```bash
{inst}
```

## Usage

{use}

`table(name)` returns any bundled CSV; every value is a string exactly as in the CSV files. `naturalisations()` reads `{MAIN}`: without `ano` it returns rows, with `ano` and `tipo` it returns one number.

## Tables

{tables}

Column descriptions and sources are in the [dataset README]({REPO}#readme).

## Sources

INE indicator 0008368; Eurostat migr_acq; DGPJ open data (Conservatória dos Registos Centrais); IRN (July 2026); CAPLE (University of Lisbon); Lei Orgânica n.º 1/2026, Lei n.º 37/81, Portaria n.º 176/2014, Constitutional Court ruling 1133/2025 and the Council of Ministers communiqué of 29 October 2026. The package is independent and not affiliated with any Portuguese authority.

## Citation

> {meta['suggested_citation']}

Interactive practice tool built on this dataset: [Teste de Cidadania]({HOME})

Ferramenta interativa de treino baseada nestes dados: [Teste de Cidadania]({HOME})
'''

# ---------------------------------------------------------------- Python (repo root)
def python(dest):
    w(os.path.join(dest, 'pyproject.toml'), f'''[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "teste-de-cidadania-portugal"
version = "{VERSION}"
description = "{SUMMARY}"
readme = "PACKAGE_README.md"
license = "CC-BY-4.0"
license-files = ["LICENSE"]
authors = [{{ name = "Nesra Vomigarbi" }}]
maintainers = [{{ name = "Nesra Vomigarbi" }}]
keywords = ["teste de cidadania", "teste de nacionalidade", "nacionalidade portuguesa", "cidadania portuguesa", "naturalizacao", "CIPLE", "Portugal", "naturalisation", "citizenship", "INE", "open data", "dataset"]
classifiers = [
  "Development Status :: 5 - Production/Stable",
  "Intended Audience :: Education",
  "Intended Audience :: Science/Research",
  "Natural Language :: Portuguese",
  "Programming Language :: Python :: 3",
  "Topic :: Education",
  "Topic :: Sociology",
  "Typing :: Typed",
]
requires-python = ">=3.9"
dependencies = []

[project.urls]
Homepage = "{HOME}"
Repository = "{REPO}"
Documentation = "{REPO}#readme"
"Bug Tracker" = "{REPO}/issues"

[tool.hatch.build.targets.sdist]
include = ["src/teste_de_cidadania_portugal", "data/*.csv", "tests", "PACKAGE_README.md", "LICENSE", "CITATION.cff"]

[tool.hatch.build.targets.wheel]
packages = ["src/teste_de_cidadania_portugal"]

[tool.hatch.build.targets.wheel.force-include]
"data" = "teste_de_cidadania_portugal/data"
''')
    w(os.path.join(dest, 'PACKAGE_README.md'), readme('python'))
    w(os.path.join(dest, 'src/teste_de_cidadania_portugal/py.typed'), '')
    w(os.path.join(dest, 'src/teste_de_cidadania_portugal/__init__.py'), f'''"""{SUMMARY}"""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional, Union

__version__ = "{VERSION}"
__author__ = "Nesra Vomigarbi"
HOMEPAGE = "{HOME}"
TABLES = {json.dumps(TABLES, ensure_ascii=False)}
MAIN_TABLE = "{MAIN}"

Row = Dict[str, str]


def _read_text(name: str) -> str:
    resource = files("teste_de_cidadania_portugal").joinpath("data", name + ".csv")
    if resource.is_file():
        return resource.read_text(encoding="utf-8")
    return (Path(__file__).resolve().parents[2] / "data" / (name + ".csv")).read_text(encoding="utf-8")


def raw_csv(name: str) -> str:
    """Return one bundled CSV file as text."""
    if name.endswith(".csv"):
        name = name[:-4]
    if name not in TABLES:
        raise KeyError(f"unknown table: {{name}} (see TABLES)")
    return _read_text(name)


@lru_cache(maxsize=None)
def _table(name: str) -> tuple:
    return tuple(csv.DictReader(io.StringIO(raw_csv(name))))


def table(name: str) -> List[Row]:
    """Return one bundled CSV file as a list of dicts (all values are strings)."""
    return [dict(r) for r in _table(name[:-4] if name.endswith(".csv") else name)]


def naturalisations(ano: Optional[int] = None, tipo: Optional[str] = None) -> Union[List[Row], Optional[int]]:
    """Acquisitions of Portuguese nationality by foreigners per year and legal ground (INE 0008368, 2008-2025).
    With ano and tipo: one number (or None). Otherwise: the matching rows."""
    rows = [r for r in table(MAIN_TABLE)
            if (ano is None or r["ano"] == str(ano)) and (tipo is None or r["tipo"] == tipo)]
    if ano is not None and tipo is not None:
        return int(rows[0]["aquisicoes"]) if rows and rows[0]["aquisicoes"] else None
    return rows


__all__ = ["HOMEPAGE", "TABLES", "raw_csv", "table", "naturalisations"]
''')
    w(os.path.join(dest, 'tests/test_dataset.py'), '''import teste_de_cidadania_portugal as tc_pt


def test_counts():
    assert tc_pt.naturalisations(2025, "total") == 25829
    assert tc_pt.naturalisations(2008, "casamento_uniao_facto") == 4129
    assert len(tc_pt.naturalisations(tipo="casamento_uniao_facto")) == 18
    for name in tc_pt.TABLES:
        assert tc_pt.table(name)
''')
    w(os.path.join(dest, '.github/workflows/publish-pypi.yml'), '''name: Publish to PyPI

on:
  workflow_dispatch:

jobs:
  pypi:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
      contents: read
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build
        run: |
          python -m pip install build
          python -m build

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          packages-dir: dist/
''')

# ---------------------------------------------------------------- npm
def npm(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('npm'))
    w(os.path.join(d, 'package.json'), json.dumps({
        'name': 'teste-de-cidadania-portugal', 'version': VERSION, 'description': SUMMARY,
        'type': 'module', 'main': './src/index.js', 'types': './types/index.d.ts',
        'exports': {'.': {'types': './types/index.d.ts', 'import': './src/index.js'}},
        'files': ['src', 'types', 'data', 'LICENSE', 'CITATION.cff', 'README.md'],
        'scripts': {'test': 'node test/test.js'},
        'keywords': ['teste-de-cidadania', 'nacionalidade', 'cidadania', 'portugal', 'naturalisation', 'citizenship', 'ine', 'ciple', 'open-data', 'dataset'],
        'homepage': HOME, 'license': 'CC-BY-4.0', 'author': 'Nesra Vomigarbi',
        'repository': {'type': 'git', 'url': 'git+' + REPO + '.git', 'directory': 'packages/npm'},
        'bugs': {'url': REPO + '/issues'}, 'engines': {'node': '>=16'}}, ensure_ascii=False, indent=2) + '\n')
    w(os.path.join(d, 'src/index.js'), f'''import {{ readFileSync }} from "node:fs";

export const HOMEPAGE = "{HOME}";
export const TABLES = {json.dumps(TABLES, ensure_ascii=False)};
const MAIN = "{MAIN}";
const cache = new Map();

function parseCsv(text) {{
  const rows = []; let row = []; let field = ""; let q = false;
  for (let i = 0; i < text.length; i++) {{
    const c = text[i];
    if (q) {{
      if (c === '"') {{ if (text[i + 1] === '"') {{ field += '"'; i++; }} else q = false; }}
      else field += c;
    }} else if (c === '"') q = true;
    else if (c === ",") {{ row.push(field); field = ""; }}
    else if (c === "\\n") {{ row.push(field); rows.push(row); row = []; field = ""; }}
    else if (c !== "\\r") field += c;
  }}
  if (field !== "" || row.length) {{ row.push(field); rows.push(row); }}
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, k) => [h, r[k] ?? ""])));
}}

export function rawCsv(name) {{
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!TABLES.includes(name)) throw new Error(`unknown table: ${{name}} (see TABLES)`);
  return readFileSync(new URL(`../data/${{name}}.csv`, import.meta.url), "utf8");
}}

export function table(name) {{
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
  return cache.get(name).map(r => ({{ ...r }}));
}}

export function naturalisations({{ ano, tipo }} = {{}}) {{
  const rows = table(MAIN).filter(r => (ano === undefined || r.ano === String(ano)) && (tipo === undefined || r.tipo === tipo));
  if (ano !== undefined && tipo !== undefined) return rows.length && rows[0].aquisicoes ? Number(rows[0].aquisicoes) : null;
  return rows;
}}
''')
    w(os.path.join(d, 'types/index.d.ts'), '''export type Row = Record<string, string>;
export declare const HOMEPAGE: string;
export declare const TABLES: string[];
export declare function rawCsv(name: string): string;
export declare function table(name: string): Row[];
export declare function naturalisations(opts: { ano: number; tipo: string }): number | null;
export declare function naturalisations(opts?: { ano?: number; tipo?: string }): Row[];
''')
    w(os.path.join(d, 'test/test.js'), '''import assert from "node:assert";
import { naturalisations, table, TABLES } from "../src/index.js";
assert.strictEqual(naturalisations({ ano: 2025, tipo: "total" }), 25829);
assert.strictEqual(naturalisations({ tipo: "casamento_uniao_facto" }).length, 18);
for (const t of TABLES) assert.ok(table(t).length > 0, t);
console.log("ok");
''')

# ---------------------------------------------------------------- Rust
def rust(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('rust'))
    w(os.path.join(d, 'Cargo.toml'), f'''[package]
name = "teste-de-cidadania-portugal"
version = "{VERSION}"
edition = "2021"
description = "Portuguese nationality statistics (INE 2008-2025, Eurostat, IRN), CIPLE A2 exam data and the 2026 citizenship test rules as CSV"
license = "CC-BY-4.0"
authors = ["Nesra Vomigarbi"]
homepage = "{HOME}"
repository = "{REPO}"
documentation = "{REPO}#readme"
readme = "README.md"
keywords = ["portugal", "citizenship", "naturalisation", "dataset", "statistics"]
categories = ["science"]
include = ["src/**", "data/*.csv", "README.md", "LICENSE", "CITATION.cff", "Cargo.toml"]

[dependencies]
''')
    entries = '\n'.join(f'    ("{t}", include_str!("../data/{t}.csv")),' for t in TABLES)
    w(os.path.join(d, 'src/lib.rs'), f'''//! {SUMMARY}
//!
//! Homepage: <{HOME}>
use std::collections::HashMap;

pub const HOMEPAGE: &str = "{HOME}";
pub const VERSION: &str = "{VERSION}";

const DATA: &[(&str, &str)] = &[
{entries}
];

/// Names of all bundled tables.
pub const TABLES: &[&str] = &[{', '.join(f'"{t}"' for t in TABLES)}];

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {{
    let name = name.strip_suffix(".csv").unwrap_or(name);
    DATA.iter().find(|(n, _)| *n == name).map(|(_, c)| *c)
}}

fn parse(text: &str) -> Vec<Vec<String>> {{
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut q = false;
    let mut it = text.chars().peekable();
    while let Some(c) = it.next() {{
        if q {{
            if c == '"' {{
                if it.peek() == Some(&'"') {{ field.push('"'); it.next(); }} else {{ q = false; }}
            }} else {{ field.push(c); }}
        }} else if c == '"' {{ q = true; }}
        else if c == ',' {{ row.push(std::mem::take(&mut field)); }}
        else if c == '\\n' {{ row.push(std::mem::take(&mut field)); rows.push(std::mem::take(&mut row)); }}
        else if c != '\\r' {{ field.push(c); }}
    }}
    if !field.is_empty() || !row.is_empty() {{ row.push(field); rows.push(row); }}
    rows
}}

/// One bundled CSV file as rows of column name -> value.
pub fn table(name: &str) -> Option<Vec<HashMap<String, String>>> {{
    let rows = parse(raw_csv(name)?);
    let (head, body) = rows.split_first()?;
    Some(body.iter().map(|r| head.iter().cloned().zip(r.iter().cloned()).collect()).collect())
}}

#[cfg(test)]
mod tests {{
    use super::*;
    #[test]
    fn counts() {{
        for t in TABLES {{ assert!(!table(t).unwrap().is_empty()); }}
        let rows = table("{MAIN}").unwrap();
        assert!(rows.iter().any(|r| r["ano"] == "2025" && r["tipo"] == "total" && r["aquisicoes"] == "25829"));
    }}
}}
''')

# ---------------------------------------------------------------- Ruby
def ruby(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('ruby'))
    w(os.path.join(d, 'teste_de_cidadania_portugal.gemspec'), f'''Gem::Specification.new do |s|
  s.name        = "teste_de_cidadania_portugal"
  s.version     = "{VERSION}"
  s.summary     = "{SUMMARY}"
  s.description = "INE acquisitions of Portuguese nationality 2008-2025 by legal ground, Eurostat 1998-2024, Central Registry acts 1995-2024, IRN applications 2020-2025, CAPLE CIPLE (A2) exam data and the 2026 Nationality Law rules for the new citizenship test, with sources."
  s.authors     = ["Nesra Vomigarbi"]
  s.homepage    = "{HOME}"
  s.license     = "CC-BY-4.0"
  s.files       = Dir["lib/**/*.rb", "data/*.csv", "README.md", "LICENSE", "CITATION.cff"]
  s.required_ruby_version = ">= 2.7"
  s.metadata    = {{
    "homepage_uri" => "{HOME}",
    "source_code_uri" => "{REPO}",
    "documentation_uri" => "{REPO}#readme",
    "bug_tracker_uri" => "{REPO}/issues"
  }}
end
''')
    w(os.path.join(d, 'lib/teste_de_cidadania_portugal.rb'), f'''# frozen_string_literal: true
require "csv"

# {SUMMARY}
module TesteDeCidadaniaPortugal
  VERSION = "{VERSION}"
  HOMEPAGE = "{HOME}"
  TABLES = {json.dumps(TABLES, ensure_ascii=False)}.freeze
  MAIN_TABLE = "{MAIN}"
  DATA_DIR = File.expand_path("../data", __dir__)

  def self.raw_csv(name)
    name = name.delete_suffix(".csv")
    raise KeyError, "unknown table: #{{name}}" unless TABLES.include?(name)
    File.read(File.join(DATA_DIR, "#{{name}}.csv"), encoding: "UTF-8")
  end

  def self.table(name)
    @cache ||= {{}}
    key = name.delete_suffix(".csv")
    @cache[key] ||= CSV.parse(raw_csv(key), headers: true).map(&:to_h).freeze
    @cache[key].map(&:dup)
  end

  def self.naturalisations(ano: nil, tipo: nil)
    rows = table(MAIN_TABLE).select do |r|
      (ano.nil? || r["ano"] == ano.to_s) && (tipo.nil? || r["tipo"] == tipo)
    end
    return rows if ano.nil? || tipo.nil?
    v = rows.first && rows.first["aquisicoes"]
    v.nil? || v.empty? ? nil : v.to_i
  end
end
''')
    w(os.path.join(d, 'test/test_dataset.rb'), '''require_relative "../lib/teste_de_cidadania_portugal"
m = TesteDeCidadaniaPortugal
raise "total" unless m.naturalisations(ano: 2025, tipo: "total") == 25829
raise "casamento" unless m.naturalisations(tipo: "casamento_uniao_facto").size == 18
m::TABLES.each { |t| raise t if m.table(t).empty? }
puts "ok"
''')

# ---------------------------------------------------------------- PHP (separate repo)
def php(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('php'))
    w(os.path.join(d, 'composer.json'), json.dumps({
        'name': 'nesravomigarbi/teste-de-cidadania-portugal', 'description': SUMMARY, 'type': 'library',
        'keywords': ['teste-de-cidadania', 'nacionalidade', 'portugal', 'naturalisation', 'citizenship', 'open-data', 'dataset'],
        'homepage': HOME, 'license': 'CC-BY-4.0', 'authors': [{'name': 'Nesra Vomigarbi', 'homepage': HOME}],
        'support': {'issues': PHPREPO + '/issues', 'source': PHPREPO, 'docs': REPO + '#readme'},
        'require': {'php': '>=7.4'}, 'autoload': {'psr-4': {'NesraVomigarbi\\TesteDeCidadaniaPortugal\\': 'src/'}},
        'scripts': {'test': 'php tests/smoke.php'}}, ensure_ascii=False, indent=4) + '\n')
    tl = ', '.join(f"'{t}'" for t in TABLES)
    w(os.path.join(d, 'src/Dataset.php'), f'''<?php
declare(strict_types=1);

namespace NesraVomigarbi\\TesteDeCidadaniaPortugal;

use InvalidArgumentException;

/** {SUMMARY} */
final class Dataset
{{
    public const VERSION = '{VERSION}';
    public const HOMEPAGE = '{HOME}';
    public const MAIN_TABLE = '{MAIN}';
    public const TABLES = [{tl}];

    /** @var array<string, list<array<string, string>>> */
    private static array $cache = [];

    public static function rawCsv(string $name): string
    {{
        $name = preg_replace('/\\.csv$/', '', $name);
        if (!in_array($name, self::TABLES, true)) {{
            throw new InvalidArgumentException("unknown table: $name");
        }}
        return (string) file_get_contents(__DIR__ . '/../data/' . $name . '.csv');
    }}

    /** @return list<array<string, string>> */
    public static function table(string $name): array
    {{
        $name = preg_replace('/\\.csv$/', '', $name);
        if (!isset(self::$cache[$name])) {{
            $fh = fopen('php://memory', 'r+');
            fwrite($fh, self::rawCsv($name));
            rewind($fh);
            $head = fgetcsv($fh, 0, ',', '"', '');
            $rows = [];
            while (($r = fgetcsv($fh, 0, ',', '"', '')) !== false) {{
                if ($r === [null]) {{ continue; }}
                $rows[] = array_combine($head, array_pad($r, count($head), ''));
            }}
            fclose($fh);
            self::$cache[$name] = $rows;
        }}
        return self::$cache[$name];
    }}

    /** @return int|null|list<array<string, string>> */
    public static function naturalisations(?int $ano = null, ?string $tipo = null)
    {{
        $rows = array_values(array_filter(self::table(self::MAIN_TABLE), static function (array $r) use ($ano, $tipo): bool {{
            return ($ano === null || $r['ano'] === (string) $ano) && ($tipo === null || $r['tipo'] === $tipo);
        }}));
        if ($ano !== null && $tipo !== null) {{
            return ($rows !== [] && $rows[0]['aquisicoes'] !== '') ? (int) $rows[0]['aquisicoes'] : null;
        }}
        return $rows;
    }}
}}
''')
    w(os.path.join(d, 'tests/smoke.php'), '''<?php
require __DIR__ . '/../src/Dataset.php';
use NesraVomigarbi\\TesteDeCidadaniaPortugal\\Dataset;
if (Dataset::naturalisations(2025, 'total') !== 25829) exit(1);
if (count(Dataset::naturalisations(null, 'casamento_uniao_facto')) !== 18) exit(1);
foreach (Dataset::TABLES as $t) { if (!Dataset::table($t)) exit(1); }
echo "ok\\n";
''')
    w(os.path.join(d, '.gitignore'), 'vendor/\ncomposer.lock\n')

if __name__ == '__main__':
    python(os.path.join(PKG, 'python'))
    npm(os.path.join(PKG, 'npm')); rust(os.path.join(PKG, 'rust')); ruby(os.path.join(PKG, 'ruby')); php(os.path.join(PKG, 'php'))
    print('written', len(TABLES), 'tables')
