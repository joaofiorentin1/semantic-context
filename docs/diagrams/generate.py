#!/usr/bin/env python3
"""Gera cada diagrama em dois formatos a partir da mesma especificação:
.excalidraw (editável em excalidraw.com) e .svg (embutido no README)."""
import json
import zlib
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent
FONT = 18
COLORS = {  # nome -> (preenchimento, traço)
    "neutral": ("#f1f3f5", "#495057"),
    "red": ("#ffe3e3", "#c92a2a"),
    "green": ("#d3f9d8", "#2b8a3e"),
    "blue": ("#d0ebff", "#1971c2"),
    "yellow": ("#fff3bf", "#e67700"),
    "title": ("#ffffff", "#ffffff"),
}

# id: (x, y, w, h, [linhas], cor)
DIAGRAMS = {
    "with-vs-without": {
        "size": (900, 700),
        "nodes": {
            "t1": (40, 20, 340, 40, ["SEM catálogo"], "title"),
            "t2": (520, 20, 340, 40, ["COM catálogo"], "title"),
            "a1": (40, 80, 340, 70, ["Pergunta:", "\"qual a receita do mês?\""], "neutral"),
            "a2": (40, 210, 340, 70, ["LLM vê só o schema", "(nomes de colunas)"], "neutral"),
            "a3": (40, 340, 340, 70, ["Adivinha o significado", "de revenue, qual tabela, qual filtro"], "yellow"),
            "a4": (40, 470, 340, 70, ["Número plausível e errado", "(sem erro, sem rastro)"], "red"),
            "b1": (520, 80, 340, 70, ["Pergunta:", "\"qual a receita do mês?\""], "neutral"),
            "b2": (520, 190, 340, 60, ["Glossário: receita -> net_revenue"], "blue"),
            "b3": (520, 290, 340, 70, ["Métrica + produto de dados", "expressão, filtros, granularidade"], "blue"),
            "b4": (520, 400, 340, 60, ["Query verificada (ou SQL composto", "com a expressão declarada)"], "blue"),
            "b5": (520, 500, 340, 70, ["Número rastreável", "métrica, produto, período, ressalvas"], "green"),
        },
        "edges": [("a1", "a2"), ("a2", "a3"), ("a3", "a4"),
                  ("b1", "b2"), ("b2", "b3"), ("b3", "b4"), ("b4", "b5")],
    },
    "governance-flow": {
        "size": (460, 760),
        "nodes": {
            "g1": (60, 20, 340, 70, ["Pessoa ou IA propõe", "mudança no catálogo (PR)"], "neutral"),
            "g2": (60, 140, 340, 70, ["CI: lint.py", "campos, status, referências"], "blue"),
            "g3": (60, 260, 340, 70, ["Responsável do domínio revisa", "owners.yaml"], "yellow"),
            "g4": (60, 380, 340, 70, ["status: proposed -> approved", "merge em main"], "green"),
            "g5": (60, 500, 340, 70, ["build.py --check", "gera dist/ da skill"], "blue"),
            "g6": (60, 620, 340, 70, ["Cliente de IA carrega a skill", "e consulta só o que é approved"], "green"),
        },
        "edges": [("g1", "g2"), ("g2", "g3"), ("g3", "g4"), ("g4", "g5"), ("g5", "g6")],
    },
}


def anchors(a, b):
    ax, ay, aw, ah = a[:4]
    bx, by, bw, bh = b[:4]
    return (ax + aw / 2, ay + ah), (bx + bw / 2, by)


def to_svg(spec):
    w, h = spec["size"]
    n = spec["nodes"]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
         f'font-family="Helvetica, Arial, sans-serif" font-size="{FONT}">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
         'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#495057"/></marker></defs>',
         f'<rect width="{w}" height="{h}" fill="#ffffff"/>']
    for s, t in spec["edges"]:
        (x1, y1), (x2, y2) = anchors(n[s], n[t])
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2 - 2}" stroke="#495057" '
                 'stroke-width="2" marker-end="url(#ah)"/>')
    for x, y, bw, bh, lines, color in n.values():
        fill, stroke = COLORS[color]
        if color != "title":
            p.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="2"/>')
        weight = ' font-weight="bold" font-size="22"' if color == "title" else ""
        lh = FONT * 1.3
        y0 = y + bh / 2 - lh * (len(lines) - 1) / 2 + 6
        for i, ln in enumerate(lines):
            p.append(f'<text x="{x + bw / 2}" y="{y0 + i * lh}" text-anchor="middle" '
                     f'fill="#212529"{weight}>{escape(ln)}</text>')
    p.append("</svg>")
    return "\n".join(p)


def base(i, typ, x, y, w, h, **kw):
    e = {"id": i, "type": typ, "x": x, "y": y, "width": w, "height": h, "angle": 0,
         "strokeColor": "#495057", "backgroundColor": "transparent", "fillStyle": "solid",
         "strokeWidth": 2, "strokeStyle": "solid", "roughness": 0, "opacity": 100,
         "groupIds": [], "frameId": None, "roundness": None, "seed": zlib.crc32(i.encode()),
         "version": 1, "versionNonce": zlib.crc32((i + "n").encode()), "isDeleted": False,
         "boundElements": [], "updated": 1, "link": None, "locked": False}
    e.update(kw)
    return e


def to_excalidraw(spec):
    els, n = [], spec["nodes"]
    for nid, (x, y, bw, bh, lines, color) in n.items():
        fill, stroke = COLORS[color]
        txt_id = f"{nid}_t"
        text = "\n".join(lines)
        tw = max(len(l) for l in lines) * FONT * 0.55
        th = len(lines) * FONT * 1.25
        if color != "title":
            els.append(base(nid, "rectangle", x, y, bw, bh, backgroundColor=fill, strokeColor=stroke,
                            roundness={"type": 3}, boundElements=[{"id": txt_id, "type": "text"}]))
        els.append(base(txt_id, "text", x + (bw - tw) / 2, y + (bh - th) / 2, tw, th,
                        text=text, originalText=text, fontSize=FONT if color != "title" else 22,
                        fontFamily=2, textAlign="center", verticalAlign="middle",
                        containerId=None if color == "title" else nid, lineHeight=1.25,
                        autoResize=True, strokeColor="#212529"))
    for k, (s, t) in enumerate(spec["edges"]):
        (x1, y1), (x2, y2) = anchors(n[s], n[t])
        els.append(base(f"e{k}", "arrow", x1, y1, x2 - x1, y2 - y1, points=[[0, 0], [x2 - x1, y2 - y1]],
                        endArrowhead="arrow", startArrowhead=None, lastCommittedPoint=None,
                        startBinding={"elementId": s, "focus": 0, "gap": 1},
                        endBinding={"elementId": t, "focus": 0, "gap": 1}))
        for nid in (s, t):
            for e in els:
                if e["id"] == nid:
                    e["boundElements"].append({"id": f"e{k}", "type": "arrow"})
    return {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": els,
            "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}


for name, spec in DIAGRAMS.items():
    (OUT / f"{name}.svg").write_text(to_svg(spec))
    (OUT / f"{name}.excalidraw").write_text(json.dumps(to_excalidraw(spec), indent=1, ensure_ascii=False))
    print("gerado", name)
