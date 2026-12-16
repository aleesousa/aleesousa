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
</style>
<defs>
  <linearGradient id="onda">
    <stop stop-color="#c689ff" stop-opacity="0"/>
    <stop offset=".8" stop-color="#dfbfff" stop-opacity=".38"/>
    <stop offset=".9" stop-color="#fff" stop-opacity=".72"/>
    <stop offset="1" stop-color="#f8dfff" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect width="1000" height="192" rx="18" fill="#2f0e58"/>
<text x="28" y="34">{inicio:%d/%m/%Y} — {fim:%d/%m/%Y}</text>
<text x="498" y="34">Menos</text><text x="652" y="34">Mais</text>"""]
    for i, cor in enumerate(CORES):
        partes.append(f'<rect x="{558+i*17}" y="21" width="13" height="13" rx="3" fill="{cor}"/>')

    partes.append('<g id="calendario">')
    for i in range((fim - inicio).days + 1):
        dia = inicio + timedelta(days=i)
        semana, linha = divmod(i, 7)
        x, y = 28 + 13 * semana, 62 + 15 * linha
        partes.append(f'<rect x="{x}" y="{y}" width="11" height="12" rx="2.5" fill="{CORES[dias[dia]]}"/>')
    partes.append("""</g>
<mask id="dias" style="mask-type:alpha"><use href="#calendario"/></mask>
<g mask="url(#dias)">
  <rect x="-102" y="62" width="130" height="102" fill="url(#onda)">
    <animate attributeName="x" values="-102;704;704" keyTimes="0;.82;1" dur="6s" repeatCount="indefinite"/>
  </rect>
</g>""")

    # Cada linha do calendário alimenta um nó. A intensidade reflete as últimas 4 semanas.
    camadas = [[(712, 68 + 15 * i) for i in range(7)],
               [(795, 47 + 26 * i) for i in range(6)],
               [(878, 65 + 32 * i) for i in range(4)], [(954, 113)]]
    for camada, (origem, destino) in enumerate(zip(camadas, camadas[1:])):
        for i, (x, y) in enumerate(origem):
            for j, (u, v) in enumerate(destino):
                caminho = f'M{x} {y}L{u} {v}'
                partes.append(f'<path d="{caminho}" stroke="#8753bc"/>')
                if (i + j) % 3 == 0:
                    atraso = (camada * 0.5 + i * 0.27 + j * 0.12) % 2
                    partes.append(f'<circle r="3" fill="#f9e4ff"><animateMotion path="{caminho}" '
                                  f'begin="{atraso-2:.2f}s" dur="2s" repeatCount="indefinite"/></circle>')
    for k, camada in enumerate(camadas):
        for i, (x, y) in enumerate(camada):
            if k == 0:
                nivel = max(dias[inicio + timedelta(days=7 * s + i)] for s in range(47, 51))
                cor = CORES[nivel]
            else:
                cor = CORES[k+1]
            partes.append(f'<circle cx="{x}" cy="{y}" r="{4+k}" fill="{cor}" stroke="#d5adff"/>')
    partes.append("""<circle cx="954" cy="113" r="7" stroke="#f2ccff" stroke-width="2" fill="none">
  <animate attributeName="r" values="7;22" dur="2s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/>
</circle>
</svg>""")
    return "\n".join(partes) + "\n"


if __name__ == "__main__":
    calendario = Calendario()
    with urlopen("https://github.com/users/aleesousa/contributions", timeout=25) as resposta:
        calendario.feed(resposta.read().decode("utf-8"))
    svg = desenhar(calendario.dias)
    DESTINO.write_text(svg, encoding="utf-8", newline="\n")
