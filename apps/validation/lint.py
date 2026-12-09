#!/usr/bin/env python3
"""Valida o catálogo: campos obrigatórios, enums e referências cruzadas.

Uso: python3 apps/validation/lint.py [CAMINHO_DO_CATALOGO]
"""
import sys
from pathlib import Path

import yaml

DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / "catalog"
STATUSES = {"proposed", "approved"}
REQUIRED = {
    "metrics": ["name", "description", "expression", "product", "grain", "owner", "status"],
    "products": ["name", "description", "table", "grain", "owner", "columns", "status"],
    "queries": ["name", "question", "metrics", "product", "sql", "status"],
}


class Linter:
    def __init__(self, catalog: Path) -> None:
        self.catalog = catalog
        self.errors: list[str] = []

    def err(self, path: Path, msg: str) -> None:
        self.errors.append(f"{path.relative_to(self.catalog)}: {msg}")

    def load(self, path: Path):
        try:
            return yaml.safe_load(path.read_text())
        except yaml.YAMLError as e:
            self.err(path, f"YAML inválido ({e})")

    def front_matter(self, path: Path) -> dict:
        text = path.read_text()
        if not text.startswith("---\n"):
            self.err(path, "front matter ausente")
            return {}
        return yaml.safe_load(text.split("---\n", 2)[1]) or {}

    def check_domain(self, d: Path) -> None:
        owners = self.load(d / "owners.yaml") if (d / "owners.yaml").exists() else None
        if not owners or not owners.get("owners"):
            self.err(d / "owners.yaml", "ausente ou vazio: todo domínio precisa de um responsável")
        handles = {o["handle"] for o in (owners or {}).get("owners", [])}

        items: dict[str, dict[str, dict]] = {k: {} for k in REQUIRED}
        for kind, fields in REQUIRED.items():
            for f in sorted((d / kind).glob("*.yaml")):
                obj = self.load(f)
                if not isinstance(obj, dict):
                    continue
                for field in fields:
                    if field not in obj:
                        self.err(f, f"campo obrigatório ausente: '{field}'")
                if obj.get("status") not in STATUSES:
                    self.err(f, f"status deve ser um de {sorted(STATUSES)}")
                if obj.get("name") != f.stem:
                    self.err(f, "name deve ser igual ao nome do arquivo")
                if obj.get("owner") and obj["owner"] not in handles:
                    self.err(f, f"'{obj['owner']}' não está em owners.yaml")
                items[kind][f.stem] = obj

        for m in items["metrics"].values():
            if m.get("product") not in items["products"]:
                self.err(d / "metrics" / f"{m['name']}.yaml", f"produto desconhecido '{m.get('product')}'")
        for q in items["queries"].values():
            f = d / "queries" / f"{q['name']}.yaml"
            for m in q.get("metrics", []):
                if m not in items["metrics"]:
                    self.err(f, f"métrica desconhecida '{m}'")
            if q.get("product") not in items["products"]:
                self.err(f, f"produto desconhecido '{q.get('product')}'")

        glossary = d / "glossary.yaml"
        terms: set[str] = set()
        if glossary.exists():
            for t in (self.load(glossary) or {}).get("terms", []):
                terms.add(t.get("term"))
                if "definition" not in t:
                    self.err(glossary, f"termo '{t.get('term')}' sem definição")
                if t.get("metric") and t["metric"] not in items["metrics"]:
                    self.err(glossary, f"termo '{t['term']}' -> métrica desconhecida '{t['metric']}'")
                if t.get("product") and t["product"] not in items["products"]:
                    self.err(glossary, f"termo '{t['term']}' -> produto desconhecido '{t['product']}'")

        for a in sorted((d / "context" / "articles").glob("*.md")):
            ment = self.front_matter(a).get("mentions", {})
            for t in ment.get("terms", []):
                if t not in terms:
                    self.err(a, f"termo desconhecido '{t}'")
            for m in ment.get("metrics", []):
                if m not in items["metrics"]:
                    self.err(a, f"métrica desconhecida '{m}'")
            for p in ment.get("products", []):
                if p not in items["products"]:
                    self.err(a, f"produto desconhecido '{p}'")

    def run(self) -> list[str]:
        for d in sorted(p for p in self.catalog.iterdir() if p.is_dir()):
            self.check_domain(d)
        return self.errors


def lint(catalog: Path = DEFAULT_CATALOG) -> list[str]:
    return Linter(catalog).run()


def main() -> int:
    catalog = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CATALOG
    errors = lint(catalog)
    for e in errors:
        print("ERRO", e)
    n = sum(1 for p in catalog.iterdir() if p.is_dir())
    print(f"{n} domínios verificados, {len(errors)} erros")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
