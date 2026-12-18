"""Gera assets/overview.webp a partir do GIF de abertura, trocando o painel final pelo nome.

    python scripts/overview.py CAMINHO/DO/github-overview.gif

O que o script faz com o GIF:
  * corta a faixa de baixo, onde havia restos de legenda;
  * remove os quadros 74 e 75 (o painel passa atrás do braço do personagem);
  * nos quadros 76 a 87 cobre o painel original com um painel elétrico em que
    raios caem e montam ALEXANDRE / SOUSA, letra por letra;
  * segura o último quadro por ~2,4 s com o nome crepitando e o subtítulo;
  * salva o WebP animado e o quadro final estático.

Precisa de Pillow e do Google Chrome (usado para desenhar o painel em SVG).
"""

import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageSequence

RAIZ = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
LINHAS = ["ALEXANDRE", "SOUSA"]
SUBTITULO = "CIÊNCIA DE DADOS · ENGENHARIA DE IA · BRASÍLIA, DF"
LARGURA, ALTURA = 800, 434          # depois do corte da legenda
REMOVER = {74, 75}
PRIMEIRO_PAINEL = 76
SEGURAR = 30                        # quadros extras no fim (80 ms cada)

rnd = random.Random(7)

LETRAS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.8, 3.7), (3.2, 3.7)]],
    "L": [[(0, 0), (0, 6), (3.6, 6)]],
    "E": [[(3.6, 0), (0, 0), (0, 6), (3.6, 6)], [(0, 3), (2.7, 3)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "D": [[(0, 0), (0, 6), (2.6, 6), (4, 4.5), (4, 1.5), (2.6, 0), (0, 0)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 0.9), (4, 2.1), (3, 3), (0, 3)], [(1.7, 3), (4, 6)]],
    "S": [[(4, 0.7), (3.3, 0), (0.7, 0), (0, 0.7), (0, 2.3), (0.7, 3), (3.3, 3),
           (4, 3.7), (4, 5.3), (3.3, 6), (0.7, 6), (0, 5.3)]],
    "O": [[(0.8, 0), (3.2, 0), (4, 0.8), (4, 5.2), (3.2, 6), (0.8, 6), (0, 5.2), (0, 0.8), (0.8, 0)]],
    "U": [[(0, 0), (0, 5.2), (0.8, 6), (3.2, 6), (4, 5.2), (4, 0)]],
}


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def d_de(pts, fechar=False):
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + (" Z" if fechar else "")


def raio(x0, y0, x1, y1, desvio, nivel=5):
    pts = [(x0, y0), (x1, y1)]
    for _ in range(nivel):
        novos = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            mx, my = (ax + bx) / 2, (ay + by) / 2
            dx, dy = bx - ax, by - ay
            n = math.hypot(dx, dy) or 1
            o = rnd.uniform(-desvio, desvio)
            novos += [(mx - dy / n * o, my + dx / n * o), (bx, by)]
        pts = novos
        desvio /= 2
    return pts


def descarga(x0, y0, x1, y1, desvio, ramos=2, nivel=0):
    pts = raio(x0, y0, x1, y1, desvio, 5 if nivel == 0 else 4)
    saida = [(pts, nivel)]
    if nivel < 2:
        base, total = math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
        for _ in range(ramos):
            x, y = pts[rnd.randrange(len(pts) // 5, len(pts) * 4 // 5)]
            a = base + rnd.choice([-1, 1]) * rnd.uniform(0.3, 0.95)
            c = total * rnd.uniform(0.18, 0.38)
            saida += descarga(x, y, x + math.cos(a) * c, y + math.sin(a) * c, c * 0.28,
                              ramos=1 if nivel == 0 else 0, nivel=nivel + 1)
    return saida


ESP = {0: (9, 3, 1.4), 1: (6, 1.8, .9), 2: (4, 1.1, .6)}


def desenha(segs, meio="#5CE1FF", escala=1.0):
    out = []
    for k, (cls, cor) in enumerate([("eg", "#8B5CF6"), ("em", meio), ("ec", "#F6FCFF")]):
        out.append(f'<g class="{cls}" stroke="{cor}">' + "".join(
            f'<path d="{d_de(p)}" stroke-width="{f(ESP[n][k] * escala)}"/>' for p, n in segs) + "</g>")
    return "".join(out)


def onda(x0, x1, y, para_cima):
    pts, x = [], x0
    while x <= x1:
        h = rnd.uniform(1, 6) if rnd.random() < 0.85 else rnd.uniform(6, 11)
        pts += [(x, y), (x + 1.2, y - h if para_cima else y + h), (x + 2.4, y)]
        x += rnd.uniform(3, 5)
    return d_de(pts)


def layout(direita):
    """Geometria do painel e das letras para uma borda direita."""
    topo, base = 163, 326
    R = direita + 6
    painel = [(R - 445, topo), (R, topo), (R, base), (R - 470, base)]
    U, GAP = 7.6, 1.3
    cx = R - 228
    topos = [topo + 26, topo + 26 + 6 * U + 14]
    desvios = [-14, 30]
    letras = []
    for n, palavra in enumerate(LINHAS):
        larg = (len(palavra) * 4 + (len(palavra) - 1) * GAP) * U
        x = cx + desvios[n] - larg / 2
        cy = topos[n] + 3 * U
        for c in palavra:
            tracos = [[(x + px * U, topos[n] + py * U) for px, py in tr] for tr in LETRAS[c]]
            letras.append({"tracos": tracos, "linha": n, "cx": cx, "cy": cy,
                           "topo": (x + 2 * U, topos[n] + U)})
            x += (4 + GAP) * U
    return painel, letras, topos, U, cx


def skew(cx, cy, conteudo):
    return (f'<g transform="translate({f(cx)} {f(cy)}) skewX(-12) translate({f(-cx)} {f(-cy)})">'
            f"{conteudo}</g>")


def overlay_svg(direita, abertura=1.0, visiveis=0, golpes=(), crepitar=False, clarao=0.0,
                subtitulo=0.0, raio_grande=False):
    painel, letras, topos, U, cx = layout(direita)
    (x0, t), (x1, _), (x2, b), (x3, _) = painel
    partes = []
    # painel abrindo da esquerda para a direita
    escala = f"translate({f(x3)} 0) scale({abertura:.3f} 1) translate({f(-x3)} 0)"
    partes.append(
        f'<g transform="{escala}">'
        f'<path d="{d_de(painel, True)}" style="fill:#120F33"/>'
        f'<path d="{d_de(painel, True)}" style="fill:url(#ht)"/>'
        f'<path d="{d_de(painel, True)}" stroke="#6553BD" stroke-width="1.2"/>'
        f'<path d="{onda(x0 + 6, x1 - 4, t, True)} {onda(x3 + 6, x2 - 4, b, False)}" '
        f'stroke="#37DAFF" stroke-width="1.1" fill="none"/>'
        f'<rect x="{f(x1 - 4)}" y="{t}" width="5" height="{b - t}" fill="#2F6BFF"/></g>')

    por_linha = {0: [], 1: []}
    for i, L in enumerate(letras[:visiveis]):
        d = " ".join(d_de(tr) for tr in L["tracos"])
        por_linha[L["linha"]].append(
            f'<path class="l0" d="{d}" transform="translate(3 3.5)"/>'
            f'<path class="l1" d="{d}"/><path class="l2" stroke="url(#g{L["linha"]})" d="{d}"/>')
    for n in (0, 1):
        if por_linha[n]:
            L0 = [L for L in letras if L["linha"] == n][0]
            partes.append(skew(L0["cx"], L0["cy"], "".join(por_linha[n])))

    if crepitar:
        for n in (0, 1):
            segs = []
            for L in [L for L in letras[:visiveis] if L["linha"] == n]:
                for tr in L["tracos"]:
                    if rnd.random() < 0.35 and len(tr) > 1:
                        a, b2 = sorted(rnd.sample(range(len(tr)), 2))
                        segs.append((raio(*tr[a], *tr[b2], 6, 4), 2))
            if segs:
                L0 = [L for L in letras if L["linha"] == n][0]
                partes.append(skew(L0["cx"], L0["cy"], desenha(segs, meio="#7DF9FF", escala=1.2)))

    for i in golpes:
        lx, ly = letras[i]["topo"]
        partes.append(desenha(descarga(lx + rnd.uniform(-70, 70), -5, lx, ly, 34)))
        riscos = []
        for _ in range(8):
            a = rnd.uniform(0, 2 * math.pi)
            r0, r1 = rnd.uniform(4, 8), rnd.uniform(14, 28)
            riscos.append(f"M{f(lx + math.cos(a) * r0)} {f(ly + math.sin(a) * r0)} "
                          f"L{f(lx + math.cos(a) * r1)} {f(ly + math.sin(a) * r1)}")
        partes.append(f'<circle cx="{f(lx)}" cy="{f(ly)}" r="11" fill="none" stroke="#F6FCFF" stroke-width="2.2"/>'
                      f'<path d="{" ".join(riscos)}" stroke="#FFE14A" stroke-width="1.6" fill="none"/>')

    if raio_grande:
        alvo = cx + rnd.uniform(-120, 120)
        partes.append(desenha(descarga(alvo + rnd.uniform(-60, 60), -5, alvo, topos[0] + 10, 45, ramos=4),
                              escala=1.3))

    if subtitulo:
        partes.append(f'<text x="{f(cx + 6)}" y="{b + 24}" opacity="{subtitulo:.2f}" '
                      f'font-family="Segoe UI,Arial,sans-serif" font-weight="600" font-size="12.5" '
                      f'letter-spacing="2.6" fill="#E4DCFF" text-anchor="middle" '
                      f'stroke="#0A0820" stroke-width="3" paint-order="stroke">{SUBTITULO}</text>')
    if clarao:
        partes.append(f'<rect width="{LARGURA}" height="{ALTURA}" fill="#DCEBFF" opacity="{clarao:.2f}"/>')

    g = 'x1="0" x2="0" gradientUnits="userSpaceOnUse"'
    paradas = ('<stop stop-color="#E9FDFF"/><stop offset=".35" stop-color="#5CE1FF"/>'
               '<stop offset=".7" stop-color="#4C6BFF"/><stop offset="1" stop-color="#7C4DFF"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" viewBox="0 0 {LARGURA} {ALTURA}">
<defs>
<linearGradient id="g0" {g} y1="{f(topos[0])}" y2="{f(topos[0] + 6 * U)}">{paradas}</linearGradient>
<linearGradient id="g1" {g} y1="{f(topos[1])}" y2="{f(topos[1] + 6 * U)}">{paradas}</linearGradient>
<pattern id="ht" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="1.1" fill="#A78BFA" opacity=".3"/></pattern>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>
<style>
path{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.l0,.l1,.l2{{stroke-linecap:square;stroke-linejoin:miter}}
.l0{{stroke:#06051A;stroke-width:9.5}}.l1{{stroke:#F4F8FF;stroke-width:8.4}}.l2{{stroke-width:4.6}}
.eg{{opacity:.8;filter:url(#soft)}}
</style>
{"".join(partes)}
</svg>"""


def renderiza(svg, pasta, nome):
    caminho = pasta / f"{nome}.svg"
    html = pasta / f"{nome}.html"
    png = pasta / f"{nome}.png"
    caminho.write_text(svg, encoding="utf-8")
    html.write_text(f'<html><body style="margin:0;background:transparent">{svg}</body></html>', encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", f"--window-size={LARGURA},{ALTURA}",
                    f"--screenshot={png}", html.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(png).convert("RGBA")


def borda_direita(quadro):
    """Maior x dos pixels azuis da barra lateral do painel original."""
    px = quadro.load()
    maior = 0
    for y in range(150, 330, 2):
        for x in range(400, LARGURA):
            r, g, b = px[x, y][:3]
            if b > 200 and r < 70 and 70 < g < 150:
                maior = max(maior, x)
    return maior


def main(origem):
    gif = Image.open(origem)
    quadros, duracoes = [], []
    for i, q in enumerate(ImageSequence.Iterator(gif)):
        quadros.append(q.convert("RGB").crop((0, 0, LARGURA, ALTURA)))
        duracoes.append(q.info.get("duration", 80))

    total = len(quadros)
    ultimo = total - 1
    letras_total = sum(len(p) for p in LINHAS)
    passos_letras = list(range(PRIMEIRO_PAINEL + 3, ultimo))      # quadros em que as letras caem
    saida, saida_dur = [], []

    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp)
        for i, q in enumerate(quadros):
            if i in REMOVER:
                continue
            if i < PRIMEIRO_PAINEL:
                saida.append(q)
                saida_dur.append(duracoes[i])
                continue
            direita = borda_direita(q)
            k = i - PRIMEIRO_PAINEL
            if i in passos_letras:
                j = passos_letras.index(i)
                ate = round(letras_total * (j + 1) / len(passos_letras))
                antes = round(letras_total * j / len(passos_letras))
                svg = overlay_svg(direita, 1.0, ate, golpes=range(antes, ate), crepitar=True)
            elif i == ultimo:
                svg = overlay_svg(direita, 1.0, letras_total, crepitar=True, clarao=0.28, subtitulo=0.4)
            else:
                svg = overlay_svg(direita, 1.0, 0, clarao=[0.45, 0.2, 0.08][k])
            camada = renderiza(svg, pasta, f"q{i}")
            saida.append(Image.alpha_composite(q.convert("RGBA"), camada).convert("RGB"))
            saida_dur.append(duracoes[i])

        # segura o final com o nome crepitando
        fundo = quadros[ultimo].convert("RGBA")
        direita = borda_direita(quadros[ultimo])
        for h in range(SEGURAR):
            grande = h in (9, 22)
            svg = overlay_svg(direita, 1.0, letras_total, crepitar=h % 3 != 2, subtitulo=min(1.0, 0.4 + h * 0.2),
                              raio_grande=grande, clarao=0.12 if grande else 0)
            camada = renderiza(svg, pasta, f"h{h}")
            saida.append(Image.alpha_composite(fundo, camada).convert("RGB"))
            saida_dur.append(80)
        estatico = Image.alpha_composite(
            fundo, renderiza(overlay_svg(direita, 1.0, letras_total, subtitulo=1.0), pasta, "estatico")).convert("RGB")

    destino = RAIZ / "assets" / "overview.webp"
    saida[0].save(destino, save_all=True, append_images=saida[1:], duration=saida_dur, loop=0,
                  quality=80, method=6)
    estatico.save(RAIZ / "assets" / "overview-static.webp", quality=88, method=6)
    print(f"{destino.name}: {len(saida)} quadros, {sum(saida_dur) / 1000:.1f}s, "
          f"{destino.stat().st_size / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path.home() / "Downloads" / "github-overview.gif"))
