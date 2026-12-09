import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lint import DEFAULT_CATALOG, lint  # noqa: E402


@pytest.fixture
def catalog(tmp_path: Path) -> Path:
    dest = tmp_path / "catalog"
    shutil.copytree(DEFAULT_CATALOG, dest)
    return dest


def test_catalogo_de_referencia_e_valido():
    assert lint(DEFAULT_CATALOG) == []


def test_termo_apontando_para_metrica_inexistente(catalog: Path):
    g = catalog / "example_sales" / "glossary.yaml"
    g.write_text(g.read_text().replace("metric: net_revenue", "metric: nao_existe"))
    assert any("métrica desconhecida 'nao_existe'" in e for e in lint(catalog))


def test_query_com_metrica_nao_declarada(catalog: Path):
    q = catalog / "example_sales" / "queries" / "net_revenue_by_month.yaml"
    q.write_text(q.read_text().replace("metrics: [net_revenue]", "metrics: [fantasma]"))
    assert any("métrica desconhecida 'fantasma'" in e for e in lint(catalog))


def test_dominio_sem_responsavel(catalog: Path):
    (catalog / "example_sales" / "owners.yaml").unlink()
    assert any("precisa de um responsável" in e for e in lint(catalog))


def test_status_invalido(catalog: Path):
    m = catalog / "example_sales" / "metrics" / "gross_sales.yaml"
    m.write_text(m.read_text().replace("status: approved", "status: pronto"))
    assert any("status deve ser" in e for e in lint(catalog))


def test_responsavel_fora_do_owners(catalog: Path):
    m = catalog / "example_sales" / "metrics" / "gross_sales.yaml"
    m.write_text(m.read_text().replace("owner: lider-analytics-vendas", "owner: desconhecido"))
    assert any("não está em owners.yaml" in e for e in lint(catalog))
