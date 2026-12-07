//! Portuguese nationality statistics (INE acquisitions 2008-2025, Eurostat 1998-2024, Central Registry 1995-2024, IRN applications 2020-2025), CIPLE A2 exam data and the 2026 citizenship test rules as CSV.
//!
//! Homepage: <https://teste-de-cidadania.com/>
use std::collections::HashMap;

pub const HOMEPAGE: &str = "https://teste-de-cidadania.com/";
pub const VERSION: &str = "1.0.0";

const DATA: &[(&str, &str)] = &[
    ("caple_exames_niveis_precos_2026", include_str!("../data/caple_exames_niveis_precos_2026.csv")),
    ("caple_exames_portugues_lingua_estrangeira_2020", include_str!("../data/caple_exames_portugues_lingua_estrangeira_2020.csv")),
    ("dgpj_registos_centrais_atos_nacionalidade_1995_2024", include_str!("../data/dgpj_registos_centrais_atos_nacionalidade_1995_2024.csv")),
    ("eurostat_aquisicao_cidadania_portugal_1998_2024", include_str!("../data/eurostat_aquisicao_cidadania_portugal_1998_2024.csv")),
    ("eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024", include_str!("../data/eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024.csv")),
    ("fontes", include_str!("../data/fontes.csv")),
    ("ine_aquisicao_nacionalidade_por_tipo_2008_2025", include_str!("../data/ine_aquisicao_nacionalidade_por_tipo_2008_2025.csv")),
    ("ine_aquisicao_nacionalidade_sexo_residencia_2008_2025", include_str!("../data/ine_aquisicao_nacionalidade_sexo_residencia_2008_2025.csv")),
    ("irn_composicao_pedidos_e_pendentes_2020_2025", include_str!("../data/irn_composicao_pedidos_e_pendentes_2020_2025.csv")),
    ("irn_pedidos_decisoes_nacionalidade_2020_2025", include_str!("../data/irn_pedidos_decisoes_nacionalidade_2020_2025.csv")),
    ("regras_nacionalidade_teste", include_str!("../data/regras_nacionalidade_teste.csv")),
];

/// Names of all bundled tables.
pub const TABLES: &[&str] = &["caple_exames_niveis_precos_2026", "caple_exames_portugues_lingua_estrangeira_2020", "dgpj_registos_centrais_atos_nacionalidade_1995_2024", "eurostat_aquisicao_cidadania_portugal_1998_2024", "eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024", "fontes", "ine_aquisicao_nacionalidade_por_tipo_2008_2025", "ine_aquisicao_nacionalidade_sexo_residencia_2008_2025", "irn_composicao_pedidos_e_pendentes_2020_2025", "irn_pedidos_decisoes_nacionalidade_2020_2025", "regras_nacionalidade_teste"];

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {
    let name = name.strip_suffix(".csv").unwrap_or(name);
    DATA.iter().find(|(n, _)| *n == name).map(|(_, c)| *c)
}

fn parse(text: &str) -> Vec<Vec<String>> {
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut q = false;
    let mut it = text.chars().peekable();
    while let Some(c) = it.next() {
        if q {
            if c == '"' {
                if it.peek() == Some(&'"') { field.push('"'); it.next(); } else { q = false; }
            } else { field.push(c); }
        } else if c == '"' { q = true; }
        else if c == ',' { row.push(std::mem::take(&mut field)); }
        else if c == '\n' { row.push(std::mem::take(&mut field)); rows.push(std::mem::take(&mut row)); }
        else if c != '\r' { field.push(c); }
    }
    if !field.is_empty() || !row.is_empty() { row.push(field); rows.push(row); }
    rows
}

/// One bundled CSV file as rows of column name -> value.
pub fn table(name: &str) -> Option<Vec<HashMap<String, String>>> {
    let rows = parse(raw_csv(name)?);
    let (head, body) = rows.split_first()?;
    Some(body.iter().map(|r| head.iter().cloned().zip(r.iter().cloned()).collect()).collect())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn counts() {
        for t in TABLES { assert!(!table(t).unwrap().is_empty()); }
        let rows = table("ine_aquisicao_nacionalidade_por_tipo_2008_2025").unwrap();
        assert!(rows.iter().any(|r| r["ano"] == "2025" && r["tipo"] == "total" && r["aquisicoes"] == "25829"));
    }
}
