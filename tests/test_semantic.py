"""The KPI register and the DAX must never drift apart."""
from me_model import registry

ROOT = registry.ROOT


def test_every_dax_measure_is_registered_and_vice_versa():
    names = {m["name"] for m in registry.load()}
    dax = registry.dax_measures()
    assert set(dax) == names, (set(dax) ^ names)


def test_home_tables_agree():
    dax = registry.dax_measures()
    wrong = [(m["name"], m["table"], dax[m["name"]]) for m in registry.load() if dax[m["name"]] != m["table"]]
    assert not wrong, wrong


def test_required_fields_and_sql_references():
    for m in registry.load():
        missing = [f for f in registry.REQUIRED if not m.get(f)]
        assert not missing, (m["name"], missing)
        if m.get("sql_reference"):
            assert (ROOT / m["sql_reference"]).exists(), m["sql_reference"]


def test_metric_dictionary_is_up_to_date():
    assert registry.OUT.read_text() == registry.render(registry.load()), "run `make docs`"
