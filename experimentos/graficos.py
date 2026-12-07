# graficos de linha em svg (sem biblioteca)

from pathlib import Path

LARGURA, ALTURA = 640, 400
MARGEM = {"esq": 90, "dir": 20, "topo": 48, "base": 64}
CORES = {"naive": "#c0392b", "kmp": "#1f6fb2"}
TRACOS = ["", "6 4", "2 4", "10 4 2 4"]


def _escapar(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _passo_bonito(maximo: float, divisoes: int = 5) -> float:
    if maximo <= 0:
        return 1
    bruto = maximo / divisoes
    potencia = 10 ** (len(str(int(bruto))) - 1) if bruto >= 1 else 1
    for fator in (1, 2, 2.5, 5, 10):
        if bruto <= fator * potencia:
            return fator * potencia
    return 10 * potencia


def _formatar(valor: float) -> str:
    if valor >= 1_000_000:
        texto = f"{valor / 1_000_000:.2f}".rstrip("0").rstrip(".")
        return texto.replace(".", ",") + " M"
    if valor >= 1_000:
        return f"{valor / 1_000:.0f} mil"
    return f"{valor:g}"


def grafico_linhas(caminho: Path, titulo: str, rotulo_x: str, rotulo_y: str,
                   series: list[dict]) -> None:
    # series: lista de {nome, algoritmo, pontos}
    xs = [x for s in series for x, _ in s["pontos"]]
    ys = [y for s in series for _, y in s["pontos"]]
    x_min, x_max = min(xs), max(xs)
    if x_min == x_max:
        x_max = x_min + 1
    passo_y = _passo_bonito(max(ys) * 1.05)
    y_max = passo_y * (int(max(ys) * 1.05 / passo_y) + 1)

    topo = 48 + 16 * ((len(series) + 1) // 2)  # espaco da legenda
    margem = dict(MARGEM, topo=topo)
    area_l = LARGURA - margem["esq"] - margem["dir"]
    area_a = ALTURA - margem["topo"] - margem["base"]

    def px(x):
        return margem["esq"] + (x - x_min) / (x_max - x_min) * area_l

    def py(y):
        return margem["topo"] + area_a - y / y_max * area_a

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" '
        f'viewBox="0 0 {LARGURA} {ALTURA}" font-family="Arial, Helvetica, sans-serif" font-size="12">',
        f'<rect width="{LARGURA}" height="{ALTURA}" fill="white"/>',
        f'<text x="{LARGURA / 2}" y="24" text-anchor="middle" font-size="15" '
        f'font-weight="bold">{_escapar(titulo)}</text>',
    ]

    # eixo y
    valor = 0.0
    while valor <= y_max + 1e-9:
        y = py(valor)
        partes.append(f'<line x1="{margem["esq"]}" y1="{y:.1f}" x2="{LARGURA - margem["dir"]}" '
                      f'y2="{y:.1f}" stroke="#e3e3e3"/>')
        partes.append(f'<text x="{margem["esq"] - 8}" y="{y + 4:.1f}" text-anchor="end">'
                      f'{_formatar(valor)}</text>')
        valor += passo_y

    # eixo x
    for x in sorted(set(xs)):
        partes.append(f'<line x1="{px(x):.1f}" y1="{margem["topo"] + area_a}" x2="{px(x):.1f}" '
                      f'y2="{margem["topo"] + area_a + 5}" stroke="#444"/>')
        partes.append(f'<text x="{px(x):.1f}" y="{margem["topo"] + area_a + 19}" '
                      f'text-anchor="middle">{_formatar(x)}</text>')

    partes.append(f'<line x1="{margem["esq"]}" y1="{margem["topo"]}" x2="{margem["esq"]}" '
                  f'y2="{margem["topo"] + area_a}" stroke="#444"/>')
    partes.append(f'<line x1="{margem["esq"]}" y1="{margem["topo"] + area_a}" '
                  f'x2="{LARGURA - margem["dir"]}" y2="{margem["topo"] + area_a}" stroke="#444"/>')
    partes.append(f'<text x="{margem["esq"] + area_l / 2}" y="{ALTURA - 14}" '
                  f'text-anchor="middle">{_escapar(rotulo_x)}</text>')
    partes.append(f'<text transform="translate(18,{margem["topo"] + area_a / 2}) rotate(-90)" '
                  f'text-anchor="middle">{_escapar(rotulo_y)}</text>')

    # linhas
    for s in series:
        cor = CORES[s["algoritmo"]]
        traco = TRACOS[s.get("tracejado", 0) % len(TRACOS)]
        dash = f' stroke-dasharray="{traco}"' if traco else ""
        pontos = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in sorted(s["pontos"]))
        partes.append(f'<polyline points="{pontos}" fill="none" stroke="{cor}" '
                      f'stroke-width="2"{dash}/>')
        for x, y in s["pontos"]:
            partes.append(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="3" fill="{cor}"/>')

    # legenda
    for i, s in enumerate(series):
        cor = CORES[s["algoritmo"]]
        traco = TRACOS[s.get("tracejado", 0) % len(TRACOS)]
        dash = f' stroke-dasharray="{traco}"' if traco else ""
        x0 = margem["esq"] + (i % 2) * (area_l / 2)
        y_leg = 44 + (i // 2) * 16
        partes.append(f'<line x1="{x0}" y1="{y_leg}" x2="{x0 + 28}" y2="{y_leg}" stroke="{cor}" '
                      f'stroke-width="2"{dash}/>')
        partes.append(f'<text x="{x0 + 34}" y="{y_leg + 4}">{_escapar(s["nome"])}</text>')

    partes.append("</svg>")
    caminho.write_text("\n".join(partes) + "\n", encoding="utf-8")
