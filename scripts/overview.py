"""Gera assets/overview.webp a partir do GIF de abertura, trocando o painel final pelo nome.

    python scripts/overview.py CAMINHO/DO/github-overview.gif CAMINHO/DO/alfabeto-grafite.png

O que o script faz com o GIF:
  * corta a faixa de baixo, onde havia restos de legenda;
  * remove os quadros 74 e 75 (o painel passa atrás do braço do personagem);
  * nos quadros 76 a 87 cobre o painel original com um painel branco em que
    raios caem e montam ALEXANDRE / SOUSA, letra por letra, com as letras
    recortadas do alfabeto de grafite (vetor gratuito da Freepik/Magnific);
  * segura o último quadro por ~2,4 s com o nome crepitando e o subtítulo;
  * salva o WebP animado e o quadro final estático.

Precisa de Pillow e do Google Chrome (usado para desenhar o painel em SVG).
"""

import base64
import io
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

from collections import deque

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageSequence

RAIZ = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
LINHAS = ["ALEXANDRE", "SOUSA"]
SUBTITULO = "ENGENHARIA DE IA · CIÊNCIA DE DADOS · BRASÍLIA, DF"
FONTE_SUBTITULO = Path(__file__).resolve().parent / "fontes" / "Bungee-Regular.ttf"   # SIL OFL 1.1
LARGURA, ALTURA = 800, 434          # depois do corte da legenda
REMOVER = {74, 75}
PRIMEIRO_PAINEL = 76
SEGURAR = 30                        # quadros extras no fim (80 ms cada)

rnd = random.Random(7)

COR_TINTA = (46, 36, 89)
ESCALA = 0.56                       # tamanho das letras do alfabeto no painel
FOLGA = 3                           # distância mínima entre letras vizinhas (px do alfabeto)

# Onde cada letra está no alfabeto: um ponto dentro dela e, quando ela encosta
# nas vizinhas, o polígono de corte. A linha diz a que fileira ela pertence,
# para manter o alinhamento vertical original.
FILEIRAS = [15, 160, 300]
RECORTES = {
    "A": ((90, 60), [(62, 20), (150, 20), (150, 170), (40, 170), (60, 128), (62, 122)], 0),
    "D": ((290, 100), [(262, 18), (334, 18), (338, 160), (266, 160)], 0),
    "E": ((360, 120), [(334, 18), (392, 18), (400, 160), (338, 160)], 0),
    "L": ((180, 200), [(160, 160), (215, 160), (216, 296), (168, 296)], 1),
    "N": ((340, 220), [(301, 164), (378, 164), (378, 277), (301, 277)], 1),
    "O": ((405, 223), [(373, 168), (438, 168), (438, 279), (373, 279)], 1),
    "R": ((600, 250), [(582, 160), (697, 160), (697, 296), (580, 296)], 1),
    "S": ((68, 381), [(11, 322), (125, 322), (125, 441), (11, 441)], 2),
    "U": ((235, 381), [(194, 325), (276, 325), (276, 438), (194, 438)], 2),
    "X": ((452, 364), [(405, 306), (500, 306), (500, 423), (405, 423)], 2),
}


def recorta_letras(caminho):
    """Devolve {letra: (imagem RGBA, deslocamento vertical na fileira)}."""
    src = Image.open(caminho).convert("RGBA")
    fundo = Image.new("RGBA", src.size, "white")
    fundo.alpha_composite(src)
    cinza = fundo.convert("L")
    W, H = cinza.size
    gp = cinza.load()
    alfa = cinza.point(lambda v: 0 if v > 235 else (255 if v < 120 else int((235 - v) * 255 / 115)))

    def componente(x, y):
        """Pixels de tinta ligados ao ponto (x, y)."""
        if gp[x, y] >= 120:
            x, y = min(((abs(i - x) + abs(j - y), (i, j)) for j in range(y - 15, y + 15)
                        for i in range(x - 15, x + 15) if gp[i, j] < 120))[1]
        m = Image.new("L", (W, H), 0)
        mp = m.load()
        visto, fila = {(x, y)}, deque([(x, y)])
        while fila:
            cx, cy = fila.popleft()
            mp[cx, cy] = 255
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in visto and gp[nx, ny] < 200:
                        visto.add((nx, ny))
                        fila.append((nx, ny))
        return m.filter(ImageFilter.MaxFilter(5))

    letras = {}
    for c in set("".join(LINHAS)):
        ponto, poligono, fileira = RECORTES[c]
        m = componente(*ponto)
        if poligono:
            p = Image.new("L", (W, H), 0)
            ImageDraw.Draw(p).polygon(poligono, fill=255)
            m = ImageChops.multiply(m, p)
        a = ImageChops.multiply(alfa, m)
        caixa = a.getbbox()
        img = Image.new("RGBA", (W, H), COR_TINTA + (0,))
        img.putalpha(a)
        letras[c] = (img.crop(caixa), caixa[1] - FILEIRAS[fileira])
    return letras


def png_base64(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


LETRAS_IMG = {}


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
COR_NOME = "#2E2459"                # mesma tinta das letras
HALO = "#8C7FD9"                    # tom claro da mesma cor, para o raio aparecer no céu escuro
NUCLEO = "#E4DEFF"


def desenha(segs, meio=COR_NOME, escala=1.0):
    out = []
    for k, (cls, cor) in enumerate([("eg", HALO), ("em", meio), ("ec", NUCLEO)]):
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


def perfis(img):
    """Para cada linha da letra, o primeiro e o último pixel de tinta."""
    a = img.getchannel("A").load()
    w, h = img.size
    esq, dir_ = {}, {}
    for y in range(h):
        xs = [x for x in range(w) if a[x, y] > 110]
        if xs:
            esq[y], dir_[y] = xs[0], xs[-1]
    return esq, dir_


def encaixa(palavra):
    """Posição x de cada letra (em px do alfabeto), encostando no contorno da anterior."""
    xs, contorno = [], {}
    for c in palavra:
        img, dy = LETRAS_IMG[c]
        esq, dir_ = perfis(img)
        if not contorno:
            x = 0
        else:
            x = max(contorno[dy + y] - esq[y] + FOLGA for y in esq if dy + y in contorno)
        xs.append(x)
        for y, d in dir_.items():
            contorno[dy + y] = max(contorno.get(dy + y, -10 ** 6), x + d)
    largura = max(contorno.values())
    return xs, largura


def layout(direita):
    """Geometria do painel e posição de cada letra para uma borda direita."""
    topo, base = 163, 326
    R = direita + 6
    painel = [(R - 445, topo), (R, topo), (R, base), (R - 470, base)]
    cx = R - 232
    linhas_y = [topo + 2, topo + 78]
    desvios = [-8, 30]
    letras = []
    for n, palavra in enumerate(LINHAS):
        xs, largura = encaixa(palavra)
        x0 = cx + desvios[n] - largura * ESCALA / 2
        for c, xl in zip(palavra, xs):
            img, dy = LETRAS_IMG[c]
            w, h = img.size[0] * ESCALA, img.size[1] * ESCALA
            x, y = x0 + xl * ESCALA, linhas_y[n] + dy * ESCALA
            letras.append({"c": c, "x": x, "y": y, "w": w, "h": h, "topo": (x + w / 2, y + 6)})
    return painel, letras, linhas_y, cx


def overlay_svg(direita, abertura=1.0, visiveis=0, golpes=(), crepitar=False, clarao=0.0,
                subtitulo=0.0, raio_grande=False):
    painel, letras, linhas_y, cx = layout(direita)
    (x0, t), (x1, _), (x2, b), (x3, _) = painel
    partes = []
    # painel abrindo da esquerda para a direita
    escala = f"translate({f(x3)} 0) scale({abertura:.3f} 1) translate({f(-x3)} 0)"
    partes.append(
        f'<g transform="{escala}">'
        f'<path d="{d_de(painel, True)}" style="fill:#FBFAFF"/>'
        f'<path d="{d_de(painel, True)}" style="fill:url(#ht)"/>'
        f'<path d="{d_de(painel, True)}" stroke="#6553BD" stroke-width="1.2"/>'
        f'<path d="{onda(x0 + 6, x1 - 4, t, True)} {onda(x3 + 6, x2 - 4, b, False)}" '
        f'stroke="#37DAFF" stroke-width="1.1" fill="none"/>'
        f'<rect x="{f(x1 - 4)}" y="{t}" width="5" height="{b - t}" fill="#2F6BFF"/></g>')

    # letras: sombra ciano deslocada + tinta
    for L in letras[:visiveis]:
        href = f'href="#{L["c"]}"'
        partes.append(f'<use {href} x="{f(L["x"] + 3)}" y="{f(L["y"] + 3)}" width="{f(L["w"])}" height="{f(L["h"])}" filter="url(#ciano)"/>'
                      f'<use {href} x="{f(L["x"])}" y="{f(L["y"])}" width="{f(L["w"])}" height="{f(L["h"])}"/>')

    if crepitar:
        segs = []
        for L in letras[:visiveis]:
            if rnd.random() < 0.4:
                x0 = L["x"] + rnd.uniform(0, L["w"] * .4)
                y0 = L["y"] + rnd.uniform(0, L["h"])
                segs.append((raio(x0, y0, x0 + rnd.uniform(14, 30), y0 + rnd.uniform(-14, 14), 5, 4), 2))
        if segs:
            partes.append(desenha(segs, escala=1.2))

    for i in golpes:
        lx, ly = letras[i]["topo"]
        partes.append(desenha(descarga(lx + rnd.uniform(-70, 70), -5, lx, ly, 34)))
        riscos = []
        for _ in range(8):
            a = rnd.uniform(0, 2 * math.pi)
            r0, r1 = rnd.uniform(4, 8), rnd.uniform(14, 28)
            riscos.append(f"M{f(lx + math.cos(a) * r0)} {f(ly + math.sin(a) * r0)} "
                          f"L{f(lx + math.cos(a) * r1)} {f(ly + math.sin(a) * r1)}")
        partes.append(f'<circle cx="{f(lx)}" cy="{f(ly)}" r="11" fill="none" stroke="{COR_NOME}" stroke-width="2.2"/>'
                      f'<path d="{" ".join(riscos)}" stroke="{COR_NOME}" stroke-width="1.6" fill="none"/>')

    if raio_grande:
        alvo = cx + rnd.uniform(-120, 120)
        partes.append(desenha(descarga(alvo + rnd.uniform(-60, 60), -5, alvo, linhas_y[0] + 12, 45, ramos=4),
                              escala=1.3))

    if subtitulo:
        partes.append(f'<text x="{f(cx + 6)}" y="{b + 24}" opacity="{subtitulo:.2f}" '
                      f'font-family="Bungee" font-size="12" letter-spacing="1.2" fill="#F2EDFF" '
                      f'text-anchor="middle" stroke="#0A0820" stroke-width="3.5" paint-order="stroke">'
                      f'{SUBTITULO}</text>')
    if clarao:
        partes.append(f'<rect width="{LARGURA}" height="{ALTURA}" fill="#DCEBFF" opacity="{clarao:.2f}"/>')

    simbolos = "".join(
        f'<symbol id="{c}" viewBox="0 0 {img.size[0]} {img.size[1]}" preserveAspectRatio="none">'
        f'<image href="{png_base64(img)}" width="{img.size[0]}" height="{img.size[1]}"/></symbol>'
        for c, (img, _) in LETRAS_IMG.items())
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{LARGURA}" height="{ALTURA}" viewBox="0 0 {LARGURA} {ALTURA}">
<defs>
{simbolos}
<filter id="ciano" x="-10%" y="-10%" width="120%" height="120%"><feFlood flood-color="#37DAFF"/><feComposite in2="SourceAlpha" operator="in"/></filter>
<pattern id="ht" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="3.5" cy="3.5" r="1.1" fill="#A78BFA" opacity=".3"/></pattern>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>
<style>
@font-face{{font-family:'Bungee';src:url('{FONTE_SUBTITULO.as_uri()}')}}
path{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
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


def main(origem, alfabeto):
    LETRAS_IMG.update(recorta_letras(alfabeto))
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
    downloads = Path.home() / "Downloads"
    main(sys.argv[1] if len(sys.argv) > 1 else str(downloads / "github-overview.gif"),
         sys.argv[2] if len(sys.argv) > 2 else str(downloads / "alfabeto-grafite.png"))
