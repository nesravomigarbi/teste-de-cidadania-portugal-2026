require_relative "../lib/teste_de_cidadania_portugal"
m = TesteDeCidadaniaPortugal
raise "total" unless m.naturalisations(ano: 2025, tipo: "total") == 25829
raise "casamento" unless m.naturalisations(tipo: "casamento_uniao_facto").size == 18
m::TABLES.each { |t| raise t if m.table(t).empty? }
puts "ok"
