# frozen_string_literal: true
require "csv"

# Portuguese nationality statistics (INE acquisitions 2008-2025, Eurostat 1998-2024, Central Registry 1995-2024, IRN applications 2020-2025), CIPLE A2 exam data and the 2026 citizenship test rules as CSV.
module TesteDeCidadaniaPortugal
  VERSION = "1.0.0"
  HOMEPAGE = "https://teste-de-cidadania.com/"
  TABLES = ["caple_exames_niveis_precos_2026", "caple_exames_portugues_lingua_estrangeira_2020", "dgpj_registos_centrais_atos_nacionalidade_1995_2024", "eurostat_aquisicao_cidadania_portugal_1998_2024", "eurostat_aquisicao_cidadania_portugal_por_cidadania_anterior_2002_2024", "fontes", "ine_aquisicao_nacionalidade_por_tipo_2008_2025", "ine_aquisicao_nacionalidade_sexo_residencia_2008_2025", "irn_composicao_pedidos_e_pendentes_2020_2025", "irn_pedidos_decisoes_nacionalidade_2020_2025", "regras_nacionalidade_teste"].freeze
  MAIN_TABLE = "ine_aquisicao_nacionalidade_por_tipo_2008_2025"
  DATA_DIR = File.expand_path("../data", __dir__)

  def self.raw_csv(name)
    name = name.delete_suffix(".csv")
    raise KeyError, "unknown table: #{name}" unless TABLES.include?(name)
    File.read(File.join(DATA_DIR, "#{name}.csv"), encoding: "UTF-8")
  end

  def self.table(name)
    @cache ||= {}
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
