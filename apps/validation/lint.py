#!/usr/bin/env python3
"""Valida o catálogo: campos obrigatórios, enums e referências cruzadas."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "catalog"
STATUSES = {"proposed", "approved"}
REQUIRED = {
    "metrics": ["name", "description", "expression", "product", "grain", "owner", "status"],
    "products": ["name", "description", "table", "grain", "owner", "columns", "status"],
    "queries": ["name", "question", "metrics", "product", "sql", "status"],
}
errors: list[str] = []


def err(path: Path, msg: str) -> None:
    errors.append(f"{path.relative_to(ROOT)}: {msg}")


def load(path: Path):
    try:
        return yaml.safe_load(path.read_text())
    except yaml.YAMLError as e:
        err(path, f"YAML inválido ({e})")


def front_matter(path: Path) -> dict:
    text = path.read_text()
    if not text.startswith("---\n"):
        err(path, "front matter ausente")
        return {}
    return yaml.safe_load(text.split("---\n", 2)[1]) or {}


def check_domain(d: Path) -> None:
    owners = load(d / "owners.yaml") if (d / "owners.yaml").exists() else None
    if not owners or not owners.get("owners"):
        err(d / "owners.yaml", "ausente ou vazio: todo domínio precisa de um responsável")
    handles = {o["handle"] for o in (owners or {}).get("owners", [])}

    items: dict[str, dict[str, dict]] = {k: {} for k in REQUIRED}
    for kind, fields in REQUIRED.items():
        for f in sorted((d / kind).glob("*.yaml")):
            obj = load(f)
            if not isinstance(obj, dict):
                continue
            for field in fields:
                if field not in obj:
                    err(f, f"campo obrigatório ausente: '{field}'")
            if obj.get("status") not in STATUSES:
                err(f, f"status deve ser um de {sorted(STATUSES)}")
            if obj.get("name") != f.stem:
                err(f, "name deve ser igual ao nome do arquivo")
            if obj.get("owner") and obj["owner"] not in handles:
                err(f, f"'{obj['owner']}' não está em owners.yaml")
            items[kind][f.stem] = obj

    for m in items["metrics"].values():
        if m.get("product") not in items["products"]:
            err(d / "metrics" / f"{m['name']}.yaml", f"produto desconhecido '{m.get('product')}'")
    for q in items["queries"].values():
        f = d / "queries" / f"{q['name']}.yaml"
        for m in q.get("metrics", []):
            if m not in items["metrics"]:
                err(f, f"métrica desconhecida '{m}'")
        if q.get("product") not in items["products"]:
            err(f, f"produto desconhecido '{q.get('product')}'")

    glossary = d / "glossary.yaml"
    terms = set()
    if glossary.exists():
        for t in (load(glossary) or {}).get("terms", []):
            terms.add(t.get("term"))
            if "definition" not in t:
                err(glossary, f"termo '{t.get('term')}' sem definição")
            if t.get("metric") and t["metric"] not in items["metrics"]:
                err(glossary, f"termo '{t['term']}' -> métrica desconhecida '{t['metric']}'")
            if t.get("product") and t["product"] not in items["products"]:
                err(glossary, f"termo '{t['term']}' -> produto desconhecido '{t['product']}'")

    for a in sorted((d / "context" / "articles").glob("*.md")):
        ment = front_matter(a).get("mentions", {})
        for t in ment.get("terms", []):
            if t not in terms:
                err(a, f"termo desconhecido '{t}'")
        for m in ment.get("metrics", []):
            if m not in items["metrics"]:
                err(a, f"métrica desconhecida '{m}'")
        for p in ment.get("products", []):
            if p not in items["products"]:
                err(a, f"produto desconhecido '{p}'")


def main() -> int:
    domains = [p for p in sorted(CATALOG.iterdir()) if p.is_dir()]
    for d in domains:
        check_domain(d)
    for e in errors:
        print("ERRO", e)
    print(f"{len(domains)} domínios verificados, {len(errors)} erros")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
