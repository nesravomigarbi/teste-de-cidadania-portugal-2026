#!/usr/bin/env python3
"""Write README.md, metadata.json, CITATION.cff, the chart table and the Hugging Face card.
Run after scripts/build.py:  python3 scripts/make_docs.py"""
import csv, json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
D = lambda *p: os.path.join(ROOT, *p)
SITE = 'https://teste-de-cidadania.com/'
SITE_EN = 'https://teste-de-cidadania.com/en/portugal-citizenship-test/'
BRAND = 'Teste de Cidadania'
REPO = 'https://github.com/nesravomigarbi/teste-de-cidadania-portugal-2026'
PHPREPO = 'https://github.com/nesravomigarbi/teste-de-cidadania-portugal-php'
VERSION = '1.0.0'
CHECKED = '2026-12-07'
TITLE = 'Portuguese Citizenship Test and Naturalisation: INE Acquisitions of Portuguese Nationality 2008–2025, IRN Applications 2020–2025 and the 2026 Nationality Law Rules'
TITLE_PT = 'Teste de cidadania e nacionalidade portuguesa: aquisições da nacionalidade (INE 2008–2025), pedidos ao IRN 2020–2025 e regras da Lei da Nacionalidade de 2026'
CTA_EN = f'Interactive practice tool built on this dataset: [{BRAND}]({SITE})'
CTA_PT = f'Ferramenta interativa de treino baseada nestes dados: [{BRAND}]({SITE})'
CITATION_TXT = f'Vomigarbi, N. (2026). {TITLE} (Version {VERSION}) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25002331'
RELATED = [SITE + p for p in ['simulado/', 'como-funciona-o-teste/', 'quem-tem-de-fazer-o-teste/', 'quando-comeca-o-teste/',
           'nova-lei-da-nacionalidade/', 'lei-da-nacionalidade/', 'nacionalidade-portuguesa/', 'ciple/', 'certificado-a2-nacionalidade/']] + [SITE_EN, SITE_EN + 'practice/']
ALSO = D('_internal', 'also_available_on.md')

def rows(name):
    with open(D('data', name), encoding='utf-8') as f: return sum(1 for _ in f) - 1

t = list(csv.DictReader(open(D('data', 'ine_aquisicao_nacionalidade_por_tipo_2008_2025.csv'), encoding='utf-8')))
g = lambda a, k: int(next(r['aquisicoes'] for r in t if r['ano'] == str(a) and r['tipo'] == k))
sef = sum(g(a, 'naturalizacao_sefarditas') for a in range(2008, 2026))
tot = sum(g(a, 'total') for a in range(2008, 2026))
f = lambda n: f'{n:,}'

# chart-ready wide table
os.makedirs(D('_charts'), exist_ok=True)
with open(D('_charts', 'portugal_acquisitions_2008_2025_by_type.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['year', 'total', 'naturalisation_residence', 'naturalisation_sephardic', 'naturalisation_other', 'marriage_or_partnership', 'minor_child_of_new_citizen', 'other_declaration_or_adoption'])
    for a in range(2008, 2026):
        nat, res, sf = g(a, 'naturalizacao'), g(a, 'naturalizacao_residencia'), g(a, 'naturalizacao_sefarditas')
        w.writerow([a, g(a, 'total'), res, sf, nat - res - sf, g(a, 'casamento_uniao_facto'), g(a, 'filho_menor_de_quem_adquiriu'),
                    g(a, 'declaracao_apos_perda_incapacidade') + g(a, 'adocao_plena')])

FILES = [
 ('ine_aquisicao_nacionalidade_por_tipo_2008_2025.csv', 'INE indicator 0008368: foreigners who acquired Portuguese nationality per year 2008–2025 by type of acquisition (marriage, minor child, adoption, naturalisation and its 10 sub-grounds such as residence and Sephardic descent), with share of the year total'),
 ('ine_aquisicao_nacionalidade_sexo_residencia_2008_2025.csv', 'INE 0008368: the same acquisitions by sex and by place of residence (Portugal or abroad), 2008–2025'),
 ('eurostat_aquisicao_cidadania_portugal_1998_2024.csv', 'Eurostat migr_acq (data transmitted by INE): acquisitions of citizenship by residents of Portugal 1998–2024 (no 2007), by sex from 2008'),
 ('eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024.csv', 'Eurostat migr_acq: acquisitions by residents of Portugal by former citizenship (countries and aggregates), 2002–2024; zero cells omitted'),
 ('dgpj_registos_centrais_atos_nacionalidade_1995_2024.csv', 'DGPJ justice statistics: nationality acts of the Conservatória dos Registos Centrais 1995–2024 (registrations, annotations, nationality proceedings for attribution, acquisition and loss)'),
 ('irn_pedidos_decisoes_nacionalidade_2020_2025.csv', 'IRN: new nationality applications, nationality registrations, refusals and cases pending, 2020 – June 2025'),
 ('irn_composicao_pedidos_e_pendentes_2020_2025.csv', 'IRN: share of applications by legal ground 2020–2025 and of cases pending on 30 June 2025'),
 ('caple_exames_portugues_lingua_estrangeira_2020.csv', 'CAPLE (University of Lisbon): Portuguese-as-a-foreign-language exams in 2020, by place, level and sex, and by motivation (nationality, work, study) and sex'),
 ('caple_exames_niveis_precos_2026.csv', 'CAPLE exam catalogue 2026: CIPLE (A2) and the other levels with CEFR level, fee, pass scale, components and duration'),
 ('regras_nacionalidade_teste.csv', 'Rules: naturalisation requirements and the new citizenship test (Lei n.º 37/81 as amended by Lei Orgânica n.º 1/2026), timeline, A2 language proof (Portaria n.º 176/2014, CIPLE) and IRN fees, each with its legal basis and source'),
 ('fontes.csv', 'All sources with URL, terms of use and access date'),
]
ft = '\n'.join(f'| `data/{n}` | {rows(n)} | {d} |' for n, d in FILES)
also = open(ALSO, encoding='utf-8').read().strip() + '\n\n' if os.path.exists(ALSO) and open(ALSO).read().strip() else ''

INTRO = f'''**[{BRAND} (teste-de-cidadania.com)]({SITE})** publishes this open dataset. The site explains the new Portuguese citizenship test (teste de nacionalidade) created by the 2026 amendment of the Nationality Law, the CIPLE A2 Portuguese exam and the route to Portuguese nationality, and has a free practice test with explained questions ([English version]({SITE_EN})). The dataset collects the official numbers and rules behind those pages in one place: how many foreigners became Portuguese every year since 2008 and on which legal ground, the longer Eurostat and registry series back to the late 1990s, the IRN application and backlog figures, the CAPLE language exams, and the new legal requirements with their sources.'''

DISCLAIMER = f'{BRAND} is an independent exam-preparation site. It is not a government service and does not speak for AIMA, the IRN, INE, the DGPJ, CAPLE or any Portuguese authority.'

KEY = f'''| | Value |
|---|---|
| Foreigners who acquired Portuguese nationality, 2025 (INE) | {f(g(2025,'total'))} (2024: {f(g(2024,'total'))}, −44.9 %) |
| Of which by naturalisation, 2025 | {f(g(2025,'naturalizacao'))}: {f(g(2025,'naturalizacao_residencia'))} on residence, {f(g(2025,'naturalizacao_sefarditas'))} as descendants of Portuguese Sephardic Jews |
| Marriage or civil partnership, 2025 | {f(g(2025,'casamento_uniao_facto'))} |
| Peak year since 2008 | 2020: {f(g(2020,'total'))} |
| All acquisitions 2008–2025 | {f(tot)}, of which {f(sef)} Sephardic naturalisations (2016–2025) |
| Residence of new citizens, 2025 | 12,829 living in Portugal, 13,000 abroad |
| Largest former citizenships, residents of Portugal 2024 (Eurostat) | Brazil 7,187, Cabo Verde 2,265, Angola 2,003, Guinea-Bissau 1,440 |
| IRN nationality applications | 367,348 in 2022 (124,663 Sephardic), 277,656 in 2024; 515,334 cases pending on 30 June 2025 |
| New residence rule (since 19 May 2026) | 7 years (Portuguese-speaking countries and EU) or 10 years (others), up from 5 |
| Citizenship test | in the law since 19 May 2026; decree-law approved 29 Oct 2026, not yet published on 7 Dec 2026 |
| CIPLE (A2) exam fee 2026 | €95; pass mark 55 % |
| IRN fee for an adult naturalisation | €250 |'''

README = f'''# {TITLE}

{INTRO}

{CTA_EN}

**Version {VERSION} · Data checked on 7 December 2026 · License: CC BY 4.0**
**Author:** Nesra Vomigarbi, {BRAND} ([teste-de-cidadania.com]({SITE}))
**DOI:** [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25002331.svg)](https://doi.org/10.5281/zenodo.25002331) [10.5281/zenodo.25002331](https://doi.org/10.5281/zenodo.25002331) (all versions: [10.5281/zenodo.25002330](https://doi.org/10.5281/zenodo.25002330)) · Zenodo record: https://zenodo.org/records/25002331
*Portuguese title: {TITLE_PT}*

{DISCLAIMER}

## Summary

Lei Orgânica n.º 1/2026 (published 18 May 2026, in force 19 May 2026) rewrote the naturalisation rules of the Nationality Law (Lei n.º 37/81). An adult applicant now needs 7 years of legal residence (nationals of Portuguese-speaking countries and EU citizens) or 10 years (others), and must prove "through a test or a certificate" sufficient knowledge of the Portuguese language and culture, history and national symbols, know the fundamental rights and duties and the political organisation of the State, and make a solemn declaration of adherence to the rule of law. Applications pending on 19 May 2026 follow the old law (5 years of residence and A2 Portuguese). The Council of Ministers approved the implementing decree-law on 29 October 2026; on 7 December 2026 it had not been published, so the format, fee and pass mark of the test are not yet known.

This dataset contains:

1. **INE acquisition statistics**: every acquisition of Portuguese nationality by foreigners 2008–2025, by legal ground, sex and residence;
2. **Longer series**: Eurostat acquisitions by residents of Portugal 1998–2024 and by former citizenship, and the Central Registry's nationality acts 1995–2024 (DGPJ);
3. **IRN figures**: applications, registrations, refusals and the backlog 2020 – June 2025, and the legal grounds of pending cases;
4. **Language exams**: the CAPLE exam catalogue (CIPLE = A2) with 2026 fees, and CAPLE's 2020 exam statistics, where "nationality" was the main motivation;
5. **The rules**: the new requirements, the timeline, the A2 language proof and the IRN fees, each with its legal basis.

Only official sources are used. Values are copied unchanged; reshaping and derived values are labelled. The site's guides: [Simulado (practice test)]({SITE}simulado/) · [Como funciona o teste]({SITE}como-funciona-o-teste/) · [Quem tem de fazer o teste]({SITE}quem-tem-de-fazer-o-teste/) · [Quando começa o teste]({SITE}quando-comeca-o-teste/) · [Nova lei da nacionalidade]({SITE}nova-lei-da-nacionalidade/) · [CIPLE]({SITE}ciple/) · [Portugal citizenship test (English)]({SITE_EN}).

## Key figures (calculated from the files)

{KEY}

## Files

| File | Rows | Content |
|---|---|---|
{ft}

All files are UTF-8 CSV with a header row, in long format (one value per row where possible). Every row carries a `fonte_id` that points to `data/fontes.csv`. A chart-ready table (`_charts/portugal_acquisitions_2008_2025_by_type.csv`) is included for visualisations.

## Column dictionary

- `ano` year; `periodo` year or part of a year as the source names it (`2025-S1` = first half of 2025).
- INE: `tipo` short key of the legal ground; `codigo_ine` and `tipo_ine` the INE code and label; `nivel` = `total`, `tipo` (the five main types, which add up to the total) or `subtipo_naturalizacao` (the sub-grounds, which add up to `naturalizacao`); `aquisicoes` number of persons; `percentagem_do_total` derived share of the year total. INE labels keep the wording of the law in force when the series was designed (e.g. "seis anos").
- `dimensao`/`categoria`: `sexo` (Homens, Mulheres) or `local_de_residencia` (Portugal, Estrangeiro).
- Eurostat: `sexo` Total/Homens/Mulheres; `codigo_cidadania_anterior` Eurostat code; `agregado` = `sim` for groups such as EU27_2020 (do not add them to countries).
- DGPJ: `tipo_ato` and `ato` as published; empty `numero_atos` = `..` in the source; 1995 values look like placeholders and are flagged.
- IRN: `indicador` and `valor` (numbers) or `percentagem` (shares as printed).
- CAPLE: `valor` in number or percent (`unidade`); `preco_eur` registration fee.
- Rules: `regra_id`, `tema`, `descricao`, `valor`, `unidade`, `base_legal_ou_entidade`, `fonte_url`, `nota`.

## Method

1. Queried the INE indicator 0008368 through the INE JSON API on 7 December 2026 (one request per year for the types, one for sex and one for residence). Checks: the sub-grounds add up to "Por efeito da naturalização" and the five types add up to the total in every year.
2. Downloaded Eurostat `migr_acq` for Portugal. Check: Eurostat's total equals INE's "residents in Portugal" in every year 2008–2024.
3. Downloaded the DGPJ open-data CSV of Central Registry acts and kept the rows about nationality. Check: the 2020–2024 annotations of acquisition equal the INE totals within a few units.
4. Transcribed the IRN table and percentages exactly as printed in the IRN news item of 28 July 2026.
5. Read CAPLE's exam data file and the 2020 statistics page (values from the published charts).
6. Took the rules from the official PDF of Lei Orgânica n.º 1/2026, Portaria n.º 176/2014, the Council of Ministers communiqué of 29 October 2026, the Constitutional Court ruling 1133/2025 and the IRN fee page.

## Known limitations

- INE counts acquisitions by foreigners only; attributions of nationality of origin (for example to grandchildren of Portuguese citizens) are not in INE 0008368.
- INE (all new citizens) and Eurostat (residents of Portugal only) differ: in 2021–2025 about half or more of all new citizens lived abroad.
- No pass rates exist yet for the new citizenship test, because it has not started. CAPLE publishes exam counts, not pass rates; its latest public statistics are for 2020.
- The IRN figures come from one news item; the IRN open-data files on dados.justica.gov.pt returned HTTP 502 on 7 December 2026.
- Row labels are in Portuguese, exactly as in the sources.

## Sources

- INE, População estrangeira que adquiriu nacionalidade portuguesa (indicador 0008368, 2008–2025, atualizado 28/09/2026): https://www.ine.pt/bddXplorer/htdocs/minfo.jsp?lingua=PT&var_cd=0008368
- Eurostat, Acquisition of citizenship (migr_acq), Portugal: https://ec.europa.eu/eurostat/databrowser/view/migr_acq/default/table?lang=en
- DGPJ, Estatísticas da Justiça, atos da Conservatória dos Registos Centrais: https://apiestatisticas.justica.gov.pt/OpenData/api/PT/RegistoNotariado/RegistosCentrais/CSV/DownloadNumeroActos
- IRN, Nacionalidade: IRN recebeu mais de 1,5 milhões de pedidos em 5 anos (28.07.2026): https://irn.justica.gov.pt/Noticias-do-IRN/Nacionalidade-IRN-recebeu-mais-de-1-5-milhoes-de-pedidos-em-5-anos
- IRN, Custos dos serviços: https://irn.justica.gov.pt/Custos-dos-servicos
- Lei Orgânica n.º 1/2026, Diário da República: https://diariodarepublica.pt/dr/detalhe/lei-organica/1-2026-1123539996
- Lei n.º 37/81 (Lei da Nacionalidade), consolidada: https://diariodarepublica.pt/dr/legislacao-consolidada/lei/1981-34536975
- Acórdão do Tribunal Constitucional n.º 1133/2025: https://diariodarepublica.pt/dr/detalhe/acordao-tribunal-constitucional/1133-2025-993782284
- Comunicado do Conselho de Ministros de 29 de outubro de 2026: https://www.portugal.gov.pt/pt/gc25/governo/comunicados-do-conselho-de-ministros/comunicado-do-conselho-de-ministros-de-29-de-outubro-de-2026
- Portaria n.º 176/2014 (prova de língua portuguesa para a nacionalidade): https://dge.mec.pt/sites/default/files/Basico/Documentos/portaria_176.pdf
- CAPLE, Estatística and CIPLE: https://caple.letras.ulisboa.pt/estatisticas · https://caple.letras.ulisboa.pt/exame/2/ciple

Full list with terms of use: `data/fontes.csv`.

{also}## Code packages

The same CSV files are bundled, unchanged, in small loader packages (all CC BY 4.0, version 1.0.0):

| Language | Package | Source |
|---|---|---|
| Python | `pip install teste-de-cidadania-portugal` | `pyproject.toml`, `src/` |
| Rust | `cargo add teste-de-cidadania-portugal` | `packages/rust` |
| Ruby | `gem install teste_de_cidadania_portugal` | `packages/ruby` |
| PHP | `composer require nesravomigarbi/teste-de-cidadania-portugal` | [teste-de-cidadania-portugal-php]({PHPREPO}) |
| JavaScript | `teste-de-cidadania-portugal` (npm, coming) | `packages/npm` |

## License and citation

The compilation, reshaping and derived values are released under **CC BY 4.0** (see `LICENSE`).

- INE data: reuse with citation of the source (Fonte: INE). Eurostat data: CC BY 4.0. DGPJ and IRN figures are public statistics quoted with their source.
- Laws and court rulings are not protected by copyright in Portugal (Código do Direito de Autor, art. 7.º).

> {CITATION_TXT}


{CTA_EN}

{CTA_PT}
'''
open(D('README.md'), 'w', encoding='utf-8').write(README)

meta = {
 'title': TITLE, 'title_pt': TITLE_PT,
 'short_description': f'Open dataset by {BRAND} ({SITE}): INE acquisitions of Portuguese nationality 2008–2025 by legal ground, sex and residence; Eurostat 1998–2024 and by former citizenship; Central Registry acts 1995–2024; IRN applications and backlog 2020–2025; CAPLE CIPLE (A2) exams; and the 2026 Nationality Law rules for the new citizenship test.',
 'keywords': ['teste de cidadania', 'teste de nacionalidade', 'nacionalidade portuguesa', 'cidadania portuguesa', 'naturalização', 'Lei da Nacionalidade', 'Lei Orgânica 1/2026', 'CIPLE', 'Portugal', 'naturalisation', 'citizenship test', 'INE', 'IRN', 'open data'],
 'author': 'Nesra Vomigarbi', 'publisher_brand': BRAND, 'website': SITE, 'website_en': SITE_EN, 'related_pages': RELATED,
 'license': 'CC-BY-4.0', 'language': ['pt', 'en'], 'version': VERSION, 'date_checked': CHECKED,
 'temporal_coverage': '1995-01-01/2026-12-07', 'spatial_coverage': 'Portugal (PT)', 'upload_type': 'dataset',
 'files': [n for n, _ in FILES], 'repository': REPO, 'suggested_citation': CITATION_TXT,
}
json.dump(meta, open(D('metadata.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

kw = '\n'.join(f'  - {k}' for k in meta['keywords'])
open(D('CITATION.cff'), 'w', encoding='utf-8').write(f'''cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
title: "{TITLE}"
authors:
  - family-names: Vomigarbi
    given-names: Nesra
    affiliation: "{BRAND} (teste-de-cidadania.com)"
type: dataset
version: {VERSION}
date-released: "{CHECKED}"
doi: 10.5281/zenodo.25002331
identifiers:
  - type: doi
    value: 10.5281/zenodo.25002331
    description: "Zenodo"
license: CC-BY-4.0
url: "{SITE}"
repository-code: "{REPO}"
keywords:
{kw}
''')

os.makedirs(D('_internal', 'hf'), exist_ok=True)
open(D('_internal', 'hf', 'README.md'), 'w', encoding='utf-8').write('''---
license: cc-by-4.0
language:
- pt
- en
pretty_name: Portuguese Citizenship Test and Naturalisation Statistics
tags:
- portugal
- citizenship
- naturalisation
- statistics
size_categories:
- 1K<n<10K
---

''' + README)
print('docs ok')
