#!/usr/bin/env python3
"""Build the data/*.csv files of the Portuguese nationality / citizenship test dataset
from the raw downloads and transcriptions in _raw/. Run from the dataset folder:
    python3 scripts/build.py
Every value comes from an official source listed in data/fontes.csv."""
import csv, json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW = os.path.join(ROOT, '_raw')
DATA = os.path.join(ROOT, 'data')
CHECKED = '2026-12-07'
os.makedirs(DATA, exist_ok=True)

def write(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    print(f'{name}: {len(rows)} rows')

# ------------------------------------------------------------------ INE 0008368 by type
TIPOS = [  # INE code, key, INE label, level
 ('T', 'total', 'Total', 'total'),
 ('1', 'filho_menor_de_quem_adquiriu', 'Por efeito da vontade em caso de filho menor ou incapaz, cujo pai ou mãe tenha adquirido a nacionalidade portuguesa', 'tipo'),
 ('2', 'casamento_uniao_facto', 'Em caso de casamento ou união de facto com cidadão português há mais de três anos', 'tipo'),
 ('3', 'declaracao_apos_perda_incapacidade', 'Mediante declaração da vontade após perda da nacionalidade durante a incapacidade', 'tipo'),
 ('4', 'adocao_plena', 'Por efeito de adopção plena por cidadão português', 'tipo'),
 ('5', 'naturalizacao', 'Por efeito da naturalização', 'tipo'),
 ('51', 'naturalizacao_residencia', 'Estrangeiro residente no território português há pelo menos seis anos', 'subtipo_naturalizacao'),
 ('52', 'naturalizacao_menor_nascido_em_portugal', 'Menor nascido no território português, filho de estrangeiro, desde que um dos progenitores resida legalmente em Portugal há pelo menos seis anos', 'subtipo_naturalizacao'),
 ('53', 'naturalizacao_ex_nacional', 'Pessoa que tenha tido a nacionalidade portuguesa', 'subtipo_naturalizacao'),
 ('54', 'naturalizacao_descendente_de_portugues', 'Estrangeiro que seja descendente de nacional português', 'subtipo_naturalizacao'),
 ('55', 'naturalizacao_nascido_em_portugal_10_anos', 'Estrangeiro nascido no território português, filho de estrangeiro, com permanência habitual em Portugal nos dez anos imediatamente anteriores ao pedido', 'subtipo_naturalizacao'),
 ('56', 'naturalizacao_casos_especiais', 'Casos especiais', 'subtipo_naturalizacao'),
 ('57', 'naturalizacao_sefarditas', 'Estrangeiros descendentes de judeus sefarditas portugueses', 'subtipo_naturalizacao'),
 ('58', 'naturalizacao_menores_institucionalizados', 'Aquisição por naturalização de menores institucionalizados', 'subtipo_naturalizacao'),
 ('59', 'naturalizacao_ascendentes_de_portugues', 'Aquisição por naturalização de ascendentes de português originário', 'subtipo_naturalizacao'),
 ('60', 'naturalizacao_nascidos_ex_colonias', 'Aquisição por naturalização a nascidos nas ex-colónias, residentes em Portugal, à data da independência e atualmente e seus filhos', 'subtipo_naturalizacao'),
]
raw = {int(r['ano']): r for r in csv.DictReader(open(os.path.join(RAW, 'ine_0008368_HM_por_tipo.csv')))}
rows = []
for ano in sorted(raw):
    r = {k: int(v) for k, v in raw[ano].items()}
    assert sum(r[f'c{i}'] for i in range(51, 61)) == r['c5'], ano
    assert r['c1'] + r['c2'] + r['c3'] + r['c4'] + r['c5'] == r['cT'], ano
    for code, key, label, level in TIPOS:
        v = r['c' + code]
        share = round(100 * v / r['cT'], 1)
        rows.append([ano, key, code, label, level, v, share, 'INE_0008368'])
MAIN = 'ine_aquisicao_nacionalidade_por_tipo_2008_2025.csv'
write(MAIN, ['ano', 'tipo', 'codigo_ine', 'tipo_ine', 'nivel', 'aquisicoes', 'percentagem_do_total', 'fonte_id'], rows)
TOTAL = {ano: int(raw[ano]['cT']) for ano in raw}

# ------------------------------------------------------------------ INE by sex and by residence
rows = []
for r in csv.DictReader(open(os.path.join(RAW, 'ine_0008368_por_sexo.csv'))):
    a = int(r['ano']); assert int(r['total']) == TOTAL[a]
    rows += [[a, 'sexo', 'Homens', r['homens'], 'INE_0008368'], [a, 'sexo', 'Mulheres', r['mulheres'], 'INE_0008368']]
for r in csv.DictReader(open(os.path.join(RAW, 'ine_0008368_HM_por_residencia.csv'))):
    a = int(r['ano']); assert int(r['total']) == TOTAL[a]
    rows += [[a, 'local_de_residencia', 'Portugal', r['residentes_portugal'], 'INE_0008368'],
             [a, 'local_de_residencia', 'Estrangeiro', r['residentes_estrangeiro'], 'INE_0008368']]
for a in sorted(TOTAL):
    rows.append([a, 'total', 'Total', TOTAL[a], 'INE_0008368'])
rows.sort(key=lambda x: (x[0], x[1] != 'total', x[1], x[2]))
write('ine_aquisicao_nacionalidade_sexo_residencia_2008_2025.csv', ['ano', 'dimensao', 'categoria', 'aquisicoes', 'fonte_id'], rows)

# ------------------------------------------------------------------ Eurostat migr_acq (residents of Portugal)
d = json.load(open(os.path.join(RAW, 'eurostat_migr_acq_PT_all.json')))
ids, size = d['id'], d['size']
cat = {k: d['dimension'][k]['category'] for k in ids}
inv = {k: {i: c for c, i in cat[k]['index'].items()} for k in ids}
vals = {}
for flat, v in d['value'].items():
    flat = int(flat); idx = {}
    for k, s in zip(reversed(ids), reversed(size)):
        idx[k] = inv[k][flat % s]; flat //= s
    vals[(idx['citizen'], idx['sex'], idx['time'])] = v
years = sorted(cat['time']['index'])
SEX = {'T': 'Total', 'M': 'Homens', 'F': 'Mulheres'}
rows = []
for y in years:
    for s in ['T', 'M', 'F']:
        v = vals.get(('TOTAL', s, y))
        if v is not None:
            rows.append([int(y), SEX[s], int(v), 'EUROSTAT_MIGR_ACQ'])
# cross-check with INE residents in Portugal
ine_res = {int(r['ano']): int(r['residentes_portugal']) for r in csv.DictReader(open(os.path.join(RAW, 'ine_0008368_HM_por_residencia.csv')))}
for y in years:
    v = vals.get(('TOTAL', 'T', y))
    if v is not None and int(y) in ine_res:
        assert int(v) == ine_res[int(y)], (y, v, ine_res[int(y)])
write('eurostat_aquisicao_cidadania_portugal_1998_2024.csv', ['ano', 'sexo', 'aquisicoes', 'fonte_id'], rows)

rows = []
for (c, s, y), v in vals.items():
    if s != 'T' or c == 'TOTAL' or int(v) == 0:
        continue  # zero cells omitted
    agg = 'nao' if len(c) == 2 else 'sim'
    rows.append([int(y), c, cat['citizen']['label'][c], agg, int(v), 'EUROSTAT_MIGR_ACQ'])
rows.sort(key=lambda x: (x[0], x[3], -x[4], x[1]))
write('eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024.csv',
      ['ano', 'codigo_cidadania_anterior', 'cidadania_anterior', 'agregado', 'aquisicoes', 'fonte_id'], rows)

# ------------------------------------------------------------------ DGPJ Registos Centrais
rows = []
for r in csv.DictReader(open(os.path.join(RAW, 'dgpj_registos_centrais_numero_actos.csv'), encoding='utf-8-sig')):
    n2 = r['TipoActoN2']
    if 'acionalidade' not in n2:
        continue
    v = r['NumeroActos'].strip()
    note = ''
    if v == '..':
        v, note = '', 'valor confidencial ou não disponível («..» na fonte)'
    if r['Ano'] == '1995':
        note = 'valores de 1995 publicados assim pela DGPJ; parecem códigos de preenchimento, usar com cautela'
    rows.append([int(r['Ano']), r['TipoActoN1'], n2, v, note, 'DGPJ_REGISTOS_CENTRAIS'])
rows.sort(key=lambda x: (x[0], x[1], x[2]))
write('dgpj_registos_centrais_atos_nacionalidade_1995_2024.csv', ['ano', 'tipo_ato', 'ato', 'numero_atos', 'nota', 'fonte_id'], rows)

# ------------------------------------------------------------------ IRN applications and decisions 2020 - June 2025
irn = [  # periodo, novos pedidos, registos (concessão), recusados, em análise no fim do período
 ('2020', 228344, 225586, 7988, 156543),
 ('2021', 273542, 211955, 8533, 209597),
 ('2022', 367348, 199769, 8237, 368939),
 ('2023', 274820, 195946, 8015, 440622),
 ('2024', 277656, 220496, 8019, 489780),
 ('2025-S1', 121460, 92257, 3649, 515334),
]
rows = []
for p, a, b, c, e in irn:
    for ind, v in [('novos_pedidos_atribuicao_e_aquisicao', a), ('registos_concessao_de_nacionalidade', b),
                   ('processos_recusados', c), ('processos_em_analise_fim_do_periodo', e)]:
        rows.append([p, ind, v, 'IRN_NOTICIA_2026_07'])
rows += [
 ['2022', 'novos_pedidos_art_6_n7_sefarditas', 124663, 'IRN_NOTICIA_2026_07'],
 ['2020-2025-S1', 'novos_pedidos_total', 1543000, 'IRN_NOTICIA_2026_07'],
]
write('irn_pedidos_decisoes_nacionalidade_2020_2025.csv', ['periodo', 'indicador', 'valor', 'fonte_id'], rows)

rows = [
 ['2020-2025-S1', 'composicao_novos_pedidos', 'Atribuição (artigo 1.º)', 64, 'IRN_NOTICIA_2026_07'],
 ['2020-2025-S1', 'composicao_novos_pedidos', 'Aquisição por naturalização (artigo 6.º)', 27, 'IRN_NOTICIA_2026_07'],
 ['2020-2025-S1', 'composicao_novos_pedidos', 'Aquisição por outros fundamentos', 9, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Naturalização de descendentes de judeus sefarditas portugueses', 31, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Naturalização por tempo de residência legal (pelo menos cinco anos)', 20, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Atribuição a filhos de portugueses nascidos no estrangeiro', 15, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Aquisição por casamento ou união de facto com português', 14, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Atribuição a netos de portugueses nascidos no estrangeiro', 12, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Aquisição por filhos menores ou incapazes de quem adquiriu a nacionalidade', 6, 'IRN_NOTICIA_2026_07'],
 ['2025-06-30', 'processos_em_analise', 'Outros fundamentos', 2, 'IRN_NOTICIA_2026_07'],
]
write('irn_composicao_pedidos_e_pendentes_2020_2025.csv', ['periodo', 'indicador', 'fundamento', 'percentagem', 'fonte_id'], rows)

# ------------------------------------------------------------------ CAPLE (Portuguese as a foreign language exams)
ex = json.load(open(os.path.join(RAW, 'caple_inscricao.json')))
rows = []
for e in ex['exams']:
    x = e['Exam']
    rows.append([x['acronym'] if x['code_exam'] == 'TEJO' else x['code_exam'], ' '.join(x['name'].split()), x['nivelQECR'],
                 x['preco'], x['escala_classificacao'], x['num_componentes'], ' '.join(x['duracao'].split()), 'CAPLE_INSCRICAO'])
write('caple_exames_niveis_precos_2026.csv', ['exame', 'nome', 'nivel_qecr', 'preco_eur', 'escala_aprovacao', 'componentes', 'duracao', 'fonte_id'], rows)

rows = [
 [2020, 'exames_aplicados', 'Total', 'Total', 3513, 'numero', 'CAPLE_ESTATISTICA_2020'],
 [2020, 'exames_aplicados', 'Local', 'Portugal', 1766, 'numero', 'CAPLE_ESTATISTICA_2020'],
 [2020, 'exames_aplicados', 'Local', 'Estrangeiro', 1747, 'numero', 'CAPLE_ESTATISTICA_2020'],
]
nivel = {'CIPLE': (59.2, 42.4), 'DIPLE': (15.6, 22.7), 'DEPLE': (14.6, 12.9), 'DAPLE': (7.2, 16.2),
         'DUPLE': (2.7, 5.3), 'ACESSO': (0.7, 0.5), 'CIPLE-e': (0.0, 0.1)}
for k, (h, m) in nivel.items():
    rows += [[2020, 'exames_por_nivel_e_sexo', k, 'Homens', h, 'percentagem', 'CAPLE_ESTATISTICA_2020'],
             [2020, 'exames_por_nivel_e_sexo', k, 'Mulheres', m, 'percentagem', 'CAPLE_ESTATISTICA_2020']]
mot = {'Nacionalidade': (51.9, 37.1), 'Profissionais': (16.5, 16.2), 'Académicos': (16.2, 31.8),
       'Pessoais': (12.3, 12.0), 'Outras': (3.2, 2.9)}
for k, (h, m) in mot.items():
    rows += [[2020, 'exames_por_motivacao_e_sexo', k, 'Homens', h, 'percentagem', 'CAPLE_ESTATISTICA_2020'],
             [2020, 'exames_por_motivacao_e_sexo', k, 'Mulheres', m, 'percentagem', 'CAPLE_ESTATISTICA_2020']]
write('caple_exames_portugues_lingua_estrangeira_2020.csv', ['ano', 'indicador', 'categoria', 'grupo', 'valor', 'unidade', 'fonte_id'], rows)

# ------------------------------------------------------------------ rules
LO = 'https://diariodarepublica.pt/dr/detalhe/lei-organica/1-2026-1123539996'
LN = 'https://diariodarepublica.pt/dr/legislacao-consolidada/lei/1981-34536975'
RULES = [
 ('R01', 'naturalizacao_residencia', 'Residência legal mínima para a naturalização (regra desde 19 de maio de 2026), nacionais de países de língua oficial portuguesa e cidadãos da UE', '7', 'anos', 'Lei n.º 37/81, art. 6.º, n.º 1, al. b), redação da Lei Orgânica n.º 1/2026', LO, ''),
 ('R02', 'naturalizacao_residencia', 'Residência legal mínima para a naturalização (regra desde 19 de maio de 2026), nacionais de outros países', '10', 'anos', 'Lei n.º 37/81, art. 6.º, n.º 1, al. b), redação da Lei Orgânica n.º 1/2026', LO, ''),
 ('R03', 'naturalizacao_residencia', 'Residência legal mínima no regime anterior (aplica-se aos pedidos pendentes a 19 de maio de 2026)', '5', 'anos', 'IRN; Lei Orgânica n.º 1/2026, art. 7.º, n.º 2', 'https://irn.justica.gov.pt/Noticias-do-IRN/Nacionalidade-IRN-recebeu-mais-de-1-5-milhoes-de-pedidos-em-5-anos', 'O IRN descreve a naturalização por residência como «tempo de residência legal em Portugal (há pelo menos cinco anos)»'),
 ('R04', 'naturalizacao_residencia', 'Contagem da residência legal: soma de períodos seguidos ou interpolados dentro de um intervalo máximo de 6 (apátridas), 9 (CPLP e UE) ou 12 anos (outros)', '6 / 9 / 12', 'anos', 'Lei n.º 37/81, art. 15.º, n.º 3, redação da Lei Orgânica n.º 1/2026', LO, ''),
 ('R05', 'teste_de_nacionalidade', 'Comprovar, através de teste ou de certificado, conhecimento suficiente da língua e da cultura portuguesas, da história e dos símbolos nacionais', '', '', 'Lei n.º 37/81, art. 6.º, n.º 1, al. c)', LO, 'Formato, preço, nota mínima e datas do teste dependem do decreto-lei de regulamentação'),
 ('R06', 'teste_de_nacionalidade', 'Conhecer suficientemente os direitos e deveres fundamentais inerentes à nacionalidade portuguesa e a organização política do Estado português', '', '', 'Lei n.º 37/81, art. 6.º, n.º 1, al. d)', LO, ''),
 ('R07', 'teste_de_nacionalidade', 'Declarar solenemente a adesão aos princípios fundamentais do Estado de direito democrático', '', '', 'Lei n.º 37/81, art. 6.º, n.º 1, al. e)', LO, ''),
 ('R08', 'teste_de_nacionalidade', 'Presume-se que os nacionais de países de língua oficial portuguesa cumprem a parte linguística da alínea c), salvo falta manifesta de domínio da língua', '', '', 'Lei n.º 37/81, art. 6.º, n.º 10', LO, 'A presunção cobre só a língua, não a cultura, a história ou os símbolos'),
 ('R09', 'naturalizacao_requisitos', 'Não ter sido condenado, com trânsito em julgado, a pena de prisão efetiva superior a 3 anos por terrorismo, criminalidade violenta, especialmente violenta ou altamente organizada, crimes contra a segurança do Estado ou auxílio à imigração ilegal', '3', 'anos de prisão efetiva', 'Lei n.º 37/81, art. 6.º, n.º 1, al. f)', LO, ''),
 ('R10', 'naturalizacao_requisitos', 'Possuir capacidade para assegurar a sua subsistência', '', '', 'Lei n.º 37/81, art. 6.º, n.º 1, al. i)', LO, ''),
 ('R11', 'naturalizacao_casos_especiais', 'Apátridas: residência legal mínima', '4', 'anos', 'Lei n.º 37/81, art. 6.º, n.º 3', LO, 'Também têm de cumprir as alíneas c) a h) do n.º 1'),
 ('R12', 'naturalizacao_casos_especiais', 'Menores nascidos em Portugal, filhos de estrangeiros: um dos progenitores com residência legal mínima', '5', 'anos', 'Lei n.º 37/81, art. 6.º, n.º 2, al. a)', LO, 'O menor tem também de frequentar a escolaridade obrigatória, quando aplicável'),
 ('R13', 'naturalizacao_casos_especiais', 'Descendentes em 3.º grau na linha reta de portugueses originários (bisnetos): residência legal mínima, com dispensa da alínea b)', '5', 'anos', 'Lei n.º 37/81, art. 6.º, n.º 8', LO, ''),
 ('R14', 'aquisicao_por_vontade', 'Casamento ou união de facto com nacional português: duração mínima', '3', 'anos', 'Lei n.º 37/81, art. 3.º', LO, ''),
 ('R15', 'calendario', 'Publicação da Lei Orgânica n.º 1/2026 no Diário da República (1.ª série, n.º 95)', '2026-05-18', 'data', 'Lei Orgânica n.º 1/2026', LO, ''),
 ('R16', 'calendario', 'Entrada em vigor da Lei Orgânica n.º 1/2026 (dia seguinte ao da publicação)', '2026-05-19', 'data', 'Lei Orgânica n.º 1/2026, art. 8.º', LO, ''),
 ('R17', 'calendario', 'Pedidos pendentes à data de entrada em vigor seguem a Lei n.º 37/81 na redação anterior', '', '', 'Lei Orgânica n.º 1/2026, art. 7.º, n.º 2', LO, ''),
 ('R18', 'calendario', 'Prazo para o Governo alterar o Regulamento da Nacionalidade Portuguesa (Decreto-Lei n.º 237-A/2006)', '90', 'dias a contar da publicação', 'Lei Orgânica n.º 1/2026, art. 4.º', LO, 'Valor derivado: o prazo terminou a 16 de agosto de 2026'),
 ('R19', 'calendario', 'Conselho de Ministros aprova o decreto-lei que regulamenta a nova Lei da Nacionalidade, incluindo as provas de conhecimento da língua, cultura, história e instituições portuguesas', '2026-10-29', 'data', 'Comunicado do Conselho de Ministros de 29 de outubro de 2026, ponto 2', 'https://www.portugal.gov.pt/pt/gc25/governo/comunicados-do-conselho-de-ministros/comunicado-do-conselho-de-ministros-de-29-de-outubro-de-2026', 'Não encontrámos o decreto-lei publicado no Diário da República até 7 de dezembro de 2026'),
 ('R20', 'calendario', 'Tribunal Constitucional pronuncia-se pela inconstitucionalidade de quatro normas do Decreto n.º 17/XVII (primeira versão da alteração)', '4', 'normas', 'Acórdão do Tribunal Constitucional n.º 1133/2025 (DR 1.ª série, 5 de janeiro de 2026)', 'https://diariodarepublica.pt/dr/detalhe/acordao-tribunal-constitucional/1133-2025-993782284', ''),
 ('R21', 'prova_de_lingua', 'Nível de conhecimento suficiente da língua portuguesa para a nacionalidade', 'A2', 'QECR', 'Portaria n.º 176/2014, art. 2.º, n.º 1', 'https://dge.mec.pt/sites/default/files/Basico/Documentos/portaria_176.pdf', ''),
 ('R22', 'prova_de_lingua', 'Prova de língua para a nacionalidade (Portaria 176/2014): classificação de 0 a 100; Aprovado com 50 % ou mais', '50', 'percentagem mínima', 'Portaria n.º 176/2014, art. 6.º', 'https://dge.mec.pt/sites/default/files/Basico/Documentos/portaria_176.pdf', ''),
 ('R23', 'prova_de_lingua', 'Duração da prova (art. 2.º, n.º 2) / da prova exclusivamente oral (art. 2.º, n.º 3)', '75 / 15', 'minutos', 'Portaria n.º 176/2014, art. 5.º, n.os 3 e 4', 'https://dge.mec.pt/sites/default/files/Basico/Documentos/portaria_176.pdf', ''),
 ('R24', 'prova_de_lingua', 'CIPLE (CAPLE, Universidade de Lisboa) corresponde ao nível A2; preço de inscrição em 2026', '95', 'EUR', 'CAPLE', 'https://caple.letras.ulisboa.pt/exame/2/ciple', 'Escala de aprovação 55 % a 100 %; épocas internacionais em maio, julho e novembro e épocas nacionais CIPLE-P'),
 ('R25', 'custos', 'Emolumento IRN: procedimento de aquisição da nacionalidade por efeito da vontade, adoção ou naturalização, maiores', '250', 'EUR', 'IRN, Custos dos serviços (Regulamento Emolumentar dos Registos e do Notariado)', 'https://irn.justica.gov.pt/Custos-dos-servicos', ''),
 ('R26', 'custos', 'Emolumento IRN: aquisição por efeito da vontade ou naturalização, incapazes', '200', 'EUR', 'IRN, Custos dos serviços', 'https://irn.justica.gov.pt/Custos-dos-servicos', ''),
 ('R27', 'custos', 'Emolumento IRN: atribuição da nacionalidade, maiores (inclui inscrição do nascimento)', '175', 'EUR', 'IRN, Custos dos serviços', 'https://irn.justica.gov.pt/Custos-dos-servicos', ''),
 ('R28', 'custos', 'Naturalização de menores nascidos em Portugal, apátridas e menores institucionalizados (art. 6.º, n.os 2, 3 e 4)', '0', 'EUR', 'Lei n.º 37/81, art. 6.º, n.º 12', LO, 'Procedimento gratuito'),
]
write('regras_nacionalidade_teste.csv', ['regra_id', 'tema', 'descricao', 'valor', 'unidade', 'base_legal_ou_entidade', 'fonte_url', 'nota'], RULES)

# ------------------------------------------------------------------ sources
SOURCES = [
 ('INE_0008368', 'INE, População estrangeira que adquiriu nacionalidade portuguesa (N.º) por Sexo, Nacionalidade anterior e Tipo de aquisição de nacionalidade; Anual (indicador 0008368, 2008–2025, atualizado 28/09/2026), API JSON', 'https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=0008368&lang=PT', 'INE, Aquisição e atribuição da nacionalidade portuguesa; reutilização com citação da fonte (INE)', CHECKED),
 ('INE_0008368_META', 'INE, metainformação do indicador 0008368', 'https://www.ine.pt/bddXplorer/htdocs/minfo.jsp?lingua=PT&var_cd=0008368', 'INE', CHECKED),
 ('EUROSTAT_MIGR_ACQ', 'Eurostat, Acquisition of citizenship by age group, sex and former citizenship (migr_acq), Portugal, atualizado 26/11/2026 (dados transmitidos pelo INE; residentes em Portugal)', 'https://ec.europa.eu/eurostat/databrowser/view/migr_acq/default/table?lang=en', 'Eurostat, CC BY 4.0', CHECKED),
 ('DGPJ_REGISTOS_CENTRAIS', 'DGPJ, Estatísticas da Justiça: Atos da Conservatória dos Registos Centrais (dados abertos, 1995–2024)', 'https://apiestatisticas.justica.gov.pt/OpenData/api/PT/RegistoNotariado/RegistosCentrais/CSV/DownloadNumeroActos', 'Dados abertos da Justiça (DGPJ); reutilização com citação', CHECKED),
 ('IRN_NOTICIA_2026_07', 'IRN, «Nacionalidade: IRN recebeu mais de 1,5 milhões de pedidos em 5 anos» (atualizado 28.07.2026), quadro «Evolução do número de pedidos e decisões: 2020 a 2025»', 'https://irn.justica.gov.pt/Noticias-do-IRN/Nacionalidade-IRN-recebeu-mais-de-1-5-milhoes-de-pedidos-em-5-anos', 'Factos citados com a fonte', CHECKED),
 ('CAPLE_ESTATISTICA_2020', 'CAPLE (Universidade de Lisboa), Estatística: exames de português língua estrangeira em 2020 (gráficos 1, 3 e 5)', 'https://caple.letras.ulisboa.pt/estatisticas', 'Factos citados com a fonte; valores lidos dos gráficos publicados', CHECKED),
 ('CAPLE_INSCRICAO', 'CAPLE, dados de inscrição nos exames (nível, preço, escala, componentes, duração)', 'https://caple.letras.ulisboa.pt/inscricao', 'Factos citados com a fonte', CHECKED),
 ('CAPLE_CIPLE', 'CAPLE, CIPLE – Certificado Inicial de Português Língua Estrangeira (nível A2)', 'https://caple.letras.ulisboa.pt/exame/2/ciple', 'Factos citados com a fonte', CHECKED),
 ('DR_LO_1_2026', 'Lei Orgânica n.º 1/2026, de 18 de maio, alteração à Lei n.º 37/81 (Lei da Nacionalidade), Diário da República 1.ª série n.º 95', 'https://diariodarepublica.pt/dr/detalhe/lei-organica/1-2026-1123539996', 'Atos legislativos não protegidos por direito de autor (CDADC art. 7.º)', CHECKED),
 ('DR_LO_1_2026_PDF', 'Lei Orgânica n.º 1/2026, PDF oficial', 'https://files.diariodarepublica.pt/1s/2026/05/09500/0000200020.pdf', 'Atos legislativos não protegidos por direito de autor', CHECKED),
 ('DR_LEI_37_81', 'Lei n.º 37/81, de 3 de outubro (Lei da Nacionalidade), legislação consolidada', 'https://diariodarepublica.pt/dr/legislacao-consolidada/lei/1981-34536975', 'Atos legislativos não protegidos por direito de autor', CHECKED),
 ('DR_DL_237A_2006', 'Decreto-Lei n.º 237-A/2006 (Regulamento da Nacionalidade Portuguesa), legislação consolidada', 'https://diariodarepublica.pt/dr/legislacao-consolidada/decreto-lei/2006-34442175', 'Atos legislativos não protegidos por direito de autor', CHECKED),
 ('DR_TC_1133_2025', 'Acórdão do Tribunal Constitucional n.º 1133/2025 (DR 1.ª série, 5 de janeiro de 2026)', 'https://diariodarepublica.pt/dr/detalhe/acordao-tribunal-constitucional/1133-2025-993782284', 'Decisões judiciais não protegidas por direito de autor', CHECKED),
 ('CM_2026_10_29', 'Comunicado do Conselho de Ministros de 29 de outubro de 2026, ponto 2', 'https://www.portugal.gov.pt/pt/gc25/governo/comunicados-do-conselho-de-ministros/comunicado-do-conselho-de-ministros-de-29-de-outubro-de-2026', 'Factos citados com a fonte', CHECKED),
 ('DGE_PORTARIA_176_2014', 'Portaria n.º 176/2014, de 11 de setembro (prova de conhecimento da língua portuguesa para a nacionalidade), cópia na Direção-Geral da Educação', 'https://dge.mec.pt/sites/default/files/Basico/Documentos/portaria_176.pdf', 'Atos legislativos não protegidos por direito de autor', CHECKED),
 ('IRN_CUSTOS', 'IRN, Custos dos serviços (emolumentos da nacionalidade)', 'https://irn.justica.gov.pt/Custos-dos-servicos', 'Factos citados com a fonte', CHECKED),
]
write('fontes.csv', ['fonte_id', 'titulo', 'url', 'licenca_ou_uso', 'consultado_em'], SOURCES)
print('ok')
