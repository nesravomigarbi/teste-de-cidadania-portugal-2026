"""Portuguese nationality statistics (INE acquisitions 2008-2025, Eurostat 1998-2024, Central Registry 1995-2024, IRN applications 2020-2025), CIPLE A2 exam data and the 2026 citizenship test rules as CSV."""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional, Union

__version__ = "1.0.0"
__author__ = "Nesra Vomigarbi"
HOMEPAGE = "https://teste-de-cidadania.com/"
TABLES = ["caple_exames_niveis_precos_2026", "caple_exames_portugues_lingua_estrangeira_2020", "dgpj_registos_centrais_atos_nacionalidade_1995_2024", "eurostat_aquisicao_cidadania_portugal_1998_2024", "eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024", "fontes", "ine_aquisicao_nacionalidade_por_tipo_2008_2025", "ine_aquisicao_nacionalidade_sexo_residencia_2008_2025", "irn_composicao_pedidos_e_pendentes_2020_2025", "irn_pedidos_decisoes_nacionalidade_2020_2025", "regras_nacionalidade_teste"]
MAIN_TABLE = "ine_aquisicao_nacionalidade_por_tipo_2008_2025"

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
        raise KeyError(f"unknown table: {name} (see TABLES)")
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
