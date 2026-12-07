import teste_de_cidadania_portugal as tc_pt


def test_counts():
    assert tc_pt.naturalisations(2025, "total") == 25829
    assert tc_pt.naturalisations(2008, "casamento_uniao_facto") == 4129
    assert len(tc_pt.naturalisations(tipo="casamento_uniao_facto")) == 18
    for name in tc_pt.TABLES:
        assert tc_pt.table(name)
