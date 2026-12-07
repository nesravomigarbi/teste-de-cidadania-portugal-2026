Gem::Specification.new do |s|
  s.name        = "teste_de_cidadania_portugal"
  s.version     = "1.0.0"
  s.summary     = "Portuguese nationality statistics (INE acquisitions 2008-2025, Eurostat 1998-2024, Central Registry 1995-2024, IRN applications 2020-2025), CIPLE A2 exam data and the 2026 citizenship test rules as CSV."
  s.description = "INE acquisitions of Portuguese nationality 2008-2025 by legal ground, Eurostat 1998-2024, Central Registry acts 1995-2024, IRN applications 2020-2025, CAPLE CIPLE (A2) exam data and the 2026 Nationality Law rules for the new citizenship test, with sources."
  s.authors     = ["Nesra Vomigarbi"]
  s.homepage    = "https://teste-de-cidadania.com/"
  s.license     = "CC-BY-4.0"
  s.files       = Dir["lib/**/*.rb", "data/*.csv", "README.md", "LICENSE", "CITATION.cff"]
  s.required_ruby_version = ">= 2.7"
  s.metadata    = {
    "homepage_uri" => "https://teste-de-cidadania.com/",
    "source_code_uri" => "https://github.com/nesravomigarbi/teste-de-cidadania-portugal-2026",
    "documentation_uri" => "https://github.com/nesravomigarbi/teste-de-cidadania-portugal-2026#readme",
    "bug_tracker_uri" => "https://github.com/nesravomigarbi/teste-de-cidadania-portugal-2026/issues"
  }
end
