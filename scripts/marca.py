"""Gera os títulos das seções e os botões no estilo de legenda de quadrinho.

    python scripts/marca.py

O texto usa a fonte Bungee (SIL OFL 1.1) convertida em contornos, porque um SVG
aberto como <img> não carrega fontes externas. Precisa de fontTools
(pip install fonttools); as imagens geradas não dependem dele.
"""

import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

RAIZ = Path(__file__).resolve().parent.parent
FONTE = TTFont(RAIZ / "scripts" / "fontes" / "Bungee-Regular.ttf")
GLIFOS = FONTE.getGlyphSet()
CMAP = FONTE.getBestCmap()
UPM = FONTE["head"].unitsPerEm

AMARELO = "#FFC72C"
TINTA = "#0D1117"
# Raio genérico (não é o emblema do personagem), 14 x 24.
RAIO = "M8 0L0 14h6l-3 10 11-15H8l3-9z"


def texto(conteudo, tamanho, espaco=0.0):
    """Devolve (d do path com a linha de base em y=0, largura)."""
    escala = tamanho / UPM
    caneta = SVGPathPen(GLIFOS)
    x = 0.0
    for letra in conteudo:
        nome = CMAP[ord(letra)]
        GLIFOS[nome].draw(TransformPen(caneta, (escala, 0, 0, -escala, x, 0)))
        x += GLIFOS[nome].width * escala + espaco
    d = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):.1f}".rstrip("0").rstrip("."), caneta.getCommands())
    return d, x - espaco


def titulo(nome, rotulo):
    d, largura = texto(rotulo.upper(), 17, 0.6)
    inclina = 8                       # deslocamento horizontal do topo da caixa
    caixa_l = largura + 34
    W, H = round(caixa_l + inclina + 40), 46
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>{rotulo}</title>
<g transform="rotate(-1.5 {W / 2:.0f} {H / 2:.0f})">
  <path d="M{4 + inclina} 5H{caixa_l + inclina + 4}L{caixa_l + 4} 39H4z" fill="{TINTA}" transform="translate(3 3)"/>
  <path d="M{4 + inclina} 5H{caixa_l + inclina + 4}L{caixa_l + 4} 39H4z" fill="{AMARELO}" stroke="{TINTA}" stroke-width="3" stroke-linejoin="round"/>
  <path d="{d}" transform="translate({4 + inclina / 2 + 17:.1f} 30)" fill="{TINTA}"/>
</g>
<path d="{RAIO}" transform="translate({caixa_l + inclina + 16:.0f} 9) scale(1.15)" fill="{AMARELO}" stroke="{TINTA}" stroke-width="2" stroke-linejoin="round"/>
</svg>
'''
    (RAIZ / "assets" / f"{nome}.svg").write_text(svg, encoding="utf-8", newline="\n")


ICONES = {
    "portfolio": '<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="1.5" y="6" width="21" height="15" rx="3"/><path d="M8 6V3h8v3M2 11q10 5 20 0M12 12v4"/></g>',
    "linkedin": f'<rect x="1" y="1" width="22" height="22" rx="3" fill="currentColor"/><g fill="{AMARELO}"><circle cx="6.4" cy="6.6" r="1.85"/><path d="M4.8 10H8v9.4H4.8zM10.1 10h3.1v1.3c1.6-2.6 6.5-2.4 6.5 2.6v5.5h-3.2v-5c0-2.6-3.2-2.6-3.2 0v5h-3.2z"/></g>',
    "curriculo": '<g stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" fill="none"><path d="M4 1.5h11l5 5v16H4zM15 2v5h5M7 15h10M7 18h8"/><circle cx="10" cy="7" r="1.6"/><path d="M7 12a3 3 0 0 1 6 0"/></g>',
}


def botao(nome, rotulo):
    d, largura = texto(rotulo.upper(), 12, 0.4)
    W, H = 136, 42
    forma = "M10 3H132L126 37H4z"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>{rotulo}</title>
<path d="{forma}" fill="{TINTA}" transform="translate(3 3)"/>
<path d="{forma}" fill="{AMARELO}" stroke="{TINTA}" stroke-width="2.5" stroke-linejoin="round"/>
<g transform="translate(16 10) scale(.83)" color="{TINTA}">{ICONES[nome]}</g>
<path d="{d}" transform="translate({80 - largura / 2:.1f} 25)" fill="{TINTA}"/>
</svg>
'''
    (RAIZ / "assets" / f"{nome}.svg").write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    titulo("projetos", "Projetos em destaque")
    titulo("tecnologias", "Tecnologias")
    titulo("github", "Atividade no GitHub")
    botao("portfolio", "Portfólio")
    botao("linkedin", "LinkedIn")
    botao("curriculo", "Currículo")
    d, largura = texto("AS", 40, -1)
    print(f"AS (Bungee 40px, largura {largura:.1f}):\n{d}")
