import { readFileSync } from "node:fs";

export const HOMEPAGE = "https://teste-de-cidadania.com/";
export const TABLES = ["caple_exames_niveis_precos_2026", "caple_exames_portugues_lingua_estrangeira_2020", "dgpj_registos_centrais_atos_nacionalidade_1995_2024", "eurostat_aquisicao_cidadania_portugal_1998_2024", "eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024", "fontes", "ine_aquisicao_nacionalidade_por_tipo_2008_2025", "ine_aquisicao_nacionalidade_sexo_residencia_2008_2025", "irn_composicao_pedidos_e_pendentes_2020_2025", "irn_pedidos_decisoes_nacionalidade_2020_2025", "regras_nacionalidade_teste"];
const MAIN = "ine_aquisicao_nacionalidade_por_tipo_2008_2025";
const cache = new Map();

function parseCsv(text) {
  const rows = []; let row = []; let field = ""; let q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else q = false; }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (c !== "\r") field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, k) => [h, r[k] ?? ""])));
}

export function rawCsv(name) {
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!TABLES.includes(name)) throw new Error(`unknown table: ${name} (see TABLES)`);
  return readFileSync(new URL(`../data/${name}.csv`, import.meta.url), "utf8");
}

export function table(name) {
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
  return cache.get(name).map(r => ({ ...r }));
}

export function naturalisations({ ano, tipo } = {}) {
  const rows = table(MAIN).filter(r => (ano === undefined || r.ano === String(ano)) && (tipo === undefined || r.tipo === tipo));
  if (ano !== undefined && tipo !== undefined) return rows.length && rows[0].aquisicoes ? Number(rows[0].aquisicoes) : null;
  return rows;
}
