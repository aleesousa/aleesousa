"""Gera o SVG do perfil com as intensidades do calendário público do GitHub."""

from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

DESTINO = Path(__file__).resolve().parents[1] / "assets" / "atividade.svg"
CORES = ("#492574", "#7042ad", "#8243e9", "#b477ff", "#efb7ff")


class Calendario(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dias = {}

    def handle_starttag(self, tag, attrs):
        dados = dict(attrs)
        if tag == "td" and "data-date" in dados and "data-level" in dados:
            nivel = int(dados["data-level"])
            if not 0 <= nivel < len(CORES):
                raise ValueError("Nível de contribuição desconhecido")
            self.dias[date.fromisoformat(dados["data-date"])] = nivel


def desenhar(dias):
    if len(dias) < 358:
        raise ValueError("Calendário incompleto. O SVG anterior será preservado.")
    fim = max(dias)
    inicio = fim - timedelta(days=51 * 7 + (fim.weekday() + 1) % 7)
    partes = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 192">
<title>Contribuições de {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}</title>
<style>
  text{{font:16px Arial,sans-serif;fill:#e1caff}}
  .sinal{{stroke-dasharray:5 95;animation:fluxo 3s linear infinite}}
  @keyframes fluxo{{to{{stroke-dashoffset:-100}}}}
  @media (prefers-reduced-motion:reduce){{.sinal{{animation:none;display:none}}}}
</style>
<rect width="1000" height="192" rx="18" fill="#2f0e58"/>
<text x="28" y="34">{inicio:%d/%m/%Y} — {fim:%d/%m/%Y}</text>
<text x="498" y="34">Menos</text><text x="652" y="34">Mais</text>"""]
    for i, cor in enumerate(CORES):
        partes.append(f'<rect x="{558+i*17}" y="21" width="13" height="13" rx="3" fill="{cor}"/>')

    for i in range((fim - inicio).days + 1):
        dia = inicio + timedelta(days=i)
        semana, linha = divmod(i, 7)
        x, y = 28 + 13 * semana, 62 + 15 * linha
        partes.append(f'<rect x="{x}" y="{y}" width="11" height="12" rx="2.5" fill="{CORES[dias[dia]]}"/>')

    # Cada linha do calendário alimenta um nó. A intensidade reflete as últimas 4 semanas.
    camadas = [[(712, 68 + 15 * i) for i in range(7)],
               [(795, 47 + 26 * i) for i in range(6)],
               [(878, 65 + 32 * i) for i in range(4)], [(954, 113)]]
    for camada, (origem, destino) in enumerate(zip(camadas, camadas[1:])):
        for i, (x, y) in enumerate(origem):
            for j, (u, v) in enumerate(destino):
                linha = f'<path d="M{x} {y}L{u} {v}" pathLength="100"'
                partes.append(linha + ' stroke="#633c91"/>')
                if (i + j) % 3 == 0:
                    atraso = (camada + i * 0.4) % 3
                    partes.append(linha + f' class="sinal" style="animation-delay:{atraso-3:.1f}s" stroke="#f4cbff" stroke-width="2"/>')
    for k, camada in enumerate(camadas):
        for i, (x, y) in enumerate(camada):
            if k == 0:
                nivel = max(dias[inicio + timedelta(days=7 * s + i)] for s in range(47, 51))
                cor = CORES[nivel]
            else:
                cor = CORES[k+1]
            partes.append(f'<circle cx="{x}" cy="{y}" r="{4+k}" fill="{cor}" stroke="#d5adff"/>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    calendario = Calendario()
    with urlopen("https://github.com/users/aleesousa/contributions", timeout=25) as resposta:
        calendario.feed(resposta.read().decode("utf-8"))
    svg = desenhar(calendario.dias)
    DESTINO.write_text(svg, encoding="utf-8", newline="\n")
