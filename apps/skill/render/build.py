#!/usr/bin/env python3
"""Gera apps/skill/dist/<nome>/ a partir do source. Com --check, falha se o dist estiver velho."""
import re
import sys
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[1]
SRC, DIST = SKILL / "source", SKILL / "dist"
PLACEHOLDER = re.compile(r"\{\{cap:([\w.]+)\}\}")


def render() -> dict[Path, str]:
    meta = yaml.safe_load((SRC / "meta.yaml").read_text())
    caps = yaml.safe_load((SKILL / "capabilities.yaml").read_text())
    body = (SRC / "SKILL.md").read_text()
    missing = set(PLACEHOLDER.findall(body)) - set(caps)
    if missing:
        sys.exit(f"capacidades sem tool: {sorted(missing)}")
    body = PLACEHOLDER.sub(lambda m: f"`{caps[m[1]]}`", body)
    desc = " ".join(meta["description"].split())
    front = f"---\nname: {meta['name']}\ndescription: {desc}\n---\n\n"
    return {DIST / meta["name"] / "SKILL.md": front + body}


def main() -> int:
    out = render()
    if "--check" in sys.argv:
        stale = [p for p, c in out.items() if not p.exists() or p.read_text() != c]
        if stale:
            print("dist desatualizado:", *[str(p.relative_to(SKILL)) for p in stale])
            return 1
        print("dist em dia")
        return 0
    for p, c in out.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(c)
        print("gerado", p.relative_to(SKILL))
    return 0


if __name__ == "__main__":
    sys.exit(main())
