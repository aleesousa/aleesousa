"""Gera o circuito animado usando o calendário público de contribuições."""

import re
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

DESTINO = Path(__file__).resolve().parents[1] / "assets" / "atividade.svg"
CORES = ("#22213F", "#5A4712", "#9C7A10", "#E0A800", "#FFD95A")
# Do preto ao amarelo. "AS" em Bungee (SIL OFL 1.1) convertido em contorno por scripts/marca.py.
CONTORNO_AS = "M10.9 -1.4Q10.9 0 9.5 0H3.6Q2.2 0 2.2 -1.4V-12Q2.2 -13.2 2.5 -14.8Q2.9 -16.3 3.7 -18.4L7.2 -27.5Q7.6 -28.8 9.2 -28.8H20Q21.6 -28.8 22 -27.5L25.5 -18.4Q26.3 -16.3 26.7 -14.8Q27 -13.2 27 -12V-1.4Q27 0 25.6 0H19.6Q18 0 18 -1.4V-7H10.9ZM13.2 -20.4 11.3 -14.3H17.6L15.7 -20.4Q15.4 -21.1 15 -21.1H14Q13.5 -21.1 13.2 -20.4ZM44.3 0H31.7Q30.2 0 30.2 -1.4V-6.1Q30.2 -7.6 31.7 -7.6H42.4Q43 -7.6 43.2 -7.9Q43.5 -8.2 43.5 -8.7Q43.5 -9.4 43.2 -9.7Q43 -10 42.4 -10.1L36.4 -10.9Q33.6 -11.4 31.9 -12.8Q30.2 -14.2 30.2 -17.6V-21.8Q30.2 -25.2 32.4 -27Q34.6 -28.8 38.5 -28.8H49.7Q51.2 -28.8 51.2 -27.4V-22.6Q51.2 -21.2 49.7 -21.2H40.4Q39.3 -21.2 39.3 -20Q39.3 -18.8 40.4 -18.7L46.4 -17.9Q48.2 -17.6 49.6 -16.9Q51 -16.2 51.8 -14.8Q52.6 -13.5 52.6 -11.2V-7Q52.6 -3.6 50.4 -1.8Q48.2 0 44.3 0Z"


class Calendario(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dias = {}
        self.ids = {}           # id da célula -> data
        self.dicas = {}         # id da célula -> texto da dica ("3 contributions on ...")
        self._dica = None

    def handle_starttag(self, tag, attrs):
        dados = dict(attrs)
        if tag == "td" and "data-date" in dados and "data-level" in dados:
            nivel = int(dados["data-level"])
            if not 0 <= nivel < len(CORES):
                raise ValueError("Nível de contribuição desconhecido")
            dia = date.fromisoformat(dados["data-date"])
            self.dias[dia] = nivel
            if "id" in dados:
                self.ids[dados["id"]] = dia
        elif tag == "tool-tip" and "for" in dados:
            self._dica = dados["for"]
            self.dicas[self._dica] = ""

    def handle_data(self, texto):
        if self._dica:
            self.dicas[self._dica] += texto

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self._dica = None

    def contagens(self):
        """Contribuições por dia, lidas das dicas de cada célula."""
        total = {}
        for celula, dia in self.ids.items():
            texto = self.dicas.get(celula, "").strip()
            numero = re.match(r"([\d,]+) contributions? ", texto)
            if numero:
                total[dia] = int(numero.group(1).replace(",", ""))
            elif texto.startswith("No contributions"):
                total[dia] = 0
        return total


def desenhar(dias, contagens):
    if len(dias) < 358:
        raise ValueError("Calendário incompleto. O SVG anterior será preservado.")
    fim = max(dias)
    inicio = fim - timedelta(days=51 * 7 + (fim.weekday() + 1) % 7)
    periodo = [inicio + timedelta(days=i) for i in range((fim - inicio).days + 1)]
    if any(dia not in dias for dia in periodo):
        raise ValueError("Calendário com lacunas. O SVG anterior será preservado.")
    niveis = [dias[dia] for dia in periodo]
    dates = f"{inicio:%d/%m/%Y} a {fim:%d/%m/%Y}"
    if any(dia not in contagens for dia in periodo):
        raise ValueError("Contagem de contribuições incompleta. O SVG anterior será preservado.")
    total = sum(contagens[dia] for dia in periodo)
    label = "contribuição no último ano" if total == 1 else "contribuições no último ano"
    numero = f"{total:,}".replace(",", ".")
    out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="314" viewBox="0 0 1000 314" role="img">
    <title>Circuito de contribuições</title>
    <desc>Os dias ativos emitem pulsos que percorrem as trilhas da placa até o processador AS.</desc>
    <defs>
      <linearGradient id="base" x2="1" y2="1"><stop stop-color="#1B194B"/><stop offset=".6" stop-color="#0D111F"/><stop offset="1" stop-color="#1D1953"/></linearGradient>
      <linearGradient id="metal" x2=".7" y2="1"><stop stop-color="#D7C9FF"/><stop offset=".52" stop-color="#6553BD"/><stop offset="1" stop-color="#A78BFA"/></linearGradient>
      <linearGradient id="die" x2=".45" y2="1"><stop stop-color="#5143AD"/><stop offset="1" stop-color="#15153B"/></linearGradient>
      <radialGradient id="hot"><stop stop-color="#FFFFFF"/><stop offset=".25" stop-color="#E8F4FF" stop-opacity=".9"/><stop offset="1" stop-color="#5BC0FF" stop-opacity="0"/></radialGradient>
      <radialGradient id="halo"><stop stop-color="#B7A5FF"/><stop offset="1" stop-color="#8156FF" stop-opacity="0"/></radialGradient>
      <pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r=".8" fill="#9385F4" opacity=".2"/></pattern>
      <g id="via"><circle r="4" fill="#100E2C" stroke="#9081D6" stroke-width="1.6"/><circle r="1.3" fill="#BFB5FF"/></g>
      <style>text{font-family:Arial,sans-serif;fill:#F3F1FF}.mono{font:15px Consolas,monospace;fill:#D6CFFA;letter-spacing:.5px}</style>
    </defs>
    <rect x="1" y="1" width="998" height="312" rx="20" fill="url(#base)" stroke="#413683" stroke-width="2"/>
    <rect x="5" y="5" width="990" height="304" rx="18" fill="url(#dots)"/>''']
    emit=out.append

    def trace(d, color='#6552AF', width=2):
        emit(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')

    def pulse(d, start, duration, cycle, color):
        # A frente do sinal e o seu rastro percorrem a mesma trilha.
        t=duration/cycle
        emit(f"""<g opacity="0">
    <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;{.05*t:.6f};{.94*t:.6f};{t:.6f};1" dur="{cycle}s" begin="{start}s" repeatCount="indefinite"/>
    <path d="{d}" fill="none" pathLength="100" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-dasharray="7 200">
    <animate attributeName="stroke-dashoffset" values="7;-93;-93" keyTimes="0;{t:.6f};1" dur="{cycle}s" begin="{start}s" repeatCount="indefinite"/>
    </path>
    <g><animateMotion path="{d}" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{t:.6f};1" dur="{cycle}s" begin="{start}s" repeatCount="indefinite"/>
    <circle r="13" fill="url(#hot)"/><circle r="2.8" fill="white"/></g></g>""")

    def via(x,y):
        emit(f'<use href="#via" x="{x}" y="{y}"/>')

    for x in (22,978):
        for y in (22,292):
            emit(f'<circle cx="{x}" cy="{y}" r="6" fill="#080A18" stroke="#655CA0" stroke-width="2"/>')
            trace(f'M{x-2} {y+2}l4 -4','#857CBA',1.3)
    for side in (1,-1):
        for k in range(4):
            x=137+k*13
            y=157+side*59
            endy=157+side*(135-k*10)
            endx=230+14*k
            d=f'M{x} {y} V{endy-side*23} l23 {side*23} H{endx}'
            trace(d)
            via(endx,endy)
            if k in (0,2):
                pulse(d,-(k+1)*.49-(side+1)*.5,1.8,4,'#FFC72C')
        for k in range(4):
            y=157+side*(k+1)*13
            d=f'M78 {y} H{44+k*8} l-16 {side*16} v{side*27}'
            trace(d)
            via(28+k*8,y+side*43)
        for k in range(3):
            x=98+13*k
            y=157+side*(91+10*k)
            trace(f'M{x} {157+side*59} V{y-side*20}l-20 {side*20}H{38+k*12}')
            via(38+k*12,y)
    for y in (67,247):
        trace(f'M296 {y} H936 l12 {(-9 if y==67 else 9)} h13','#534A94',1.5)
        via(296,y)
        via(961,y+(-9 if y==67 else 9))
        pulse(f'M296 {y}H936',-1 if y==67 else -3,3,4,'#FFC72C')
    emit(f'<text x="290" y="44" font-size="24" font-weight="bold">Circuito de contribuições</text><text class="mono" x="965" y="43" text-anchor="end">{dates}</text>')
    emit(f'<text x="290" y="289" font-size="17" fill="#D6CFFA">{numero} {label}</text>')
    emit('<text class="mono" x="758" y="289">Menos</text><text class="mono" x="965" y="289" text-anchor="end">Mais</text>')
    for i,c in enumerate(CORES):
        emit(f'<rect x="{817+20*i}" y="276" width="15" height="14" rx="3" fill="{c}"/>')
    # Cada linha é um dia da semana. Somente as células ativas emitem pulsos.
    for row in range(7):
        y=94+row*21
        pin=157+(row-3)*13
        bend=221+abs(3-row)*10
        d=f'H{bend} l{-abs(y-pin)} {pin-y} H195'
        trace(f'M971 {y}'+d, '#564B99',2.4)
        for x in (277,971):
            via(x,y)
        idx=range(row,len(niveis),7)
        for j in idx:
            x = 296 + 13 * (j // 7)
            emit(f'<rect x="{x-5.5}" y="{y-7}" width="11" height="14" rx="2" fill="{CORES[niveis[j]]}"/>')
        actives=[j for j in idx if niveis[j]]
        cycle=max(4,len(actives)*2)
        for k,j in enumerate(actives):
            x = 296 + 13 * (j // 7)
            start=round((k*2-row*.73-.55)%cycle-cycle,3)
            duration=round(1+(x-296)/730,3)
            emit(f'<rect x="{x-6}" y="{y-7}" width="12" height="14" rx="2" fill="#E8F4FF" opacity="0"><animate attributeName="opacity" values="1;0;0" keyTimes="0;{.6/cycle:.6f};1" begin="{start}s" dur="{cycle}s" repeatCount="indefinite"/></rect>')
            pulse(f'M{x} {y}'+d,start,duration,cycle,'#FFC72C' if row%2 else '#FFD95A')
    emit('<circle cx="137" cy="157" r="104" fill="url(#halo)"><animate attributeName="opacity" values=".22;.67;.22" dur="2s" repeatCount="indefinite"/></circle>')
    for a in (0,90,180,270):
        emit(f'<g transform="rotate({a} 137 157)">')
        for k in range(-4,5):
            emit(f'<rect x="190" y="{154+k*13}" width="16" height="6" rx="1.5" fill="url(#metal)"/>')
        emit('</g>')
    emit(f'''<rect x="79" y="99" width="116" height="116" rx="11" stroke="url(#metal)" stroke-width="3" fill="#0D1117"/>
    <rect x="89" y="109" width="96" height="96" rx="6" fill="url(#die)" stroke="#887ADE"/>
    <rect x="92" y="112" width="90" height="90" rx="5" fill="none" stroke="#E8F4FF" stroke-width="2" stroke-dasharray="26 324" pathLength="350">
    <animate attributeName="stroke-dashoffset" from="0" to="-350" dur="3s" repeatCount="indefinite"/></rect>
    <circle cx="101" cy="121" r="2.5" fill="#DBCCFF"/>
    <path d="{CONTORNO_AS}" transform="translate(109.9 166)" fill="#FFC72C"/>
    <text x="137" y="186" text-anchor="middle" style="font:12px Consolas,monospace;letter-spacing:3px;fill:#CFCAFF">CORE</text>
    </svg>''')
    svg = "\n".join(out) + "\n"
    ElementTree.fromstring(svg)
    return svg


if __name__ == "__main__":
    calendario = Calendario()
    with urlopen("https://github.com/users/aleesousa/contributions", timeout=25) as resposta:
        calendario.feed(resposta.read().decode("utf-8"))
    svg = desenhar(calendario.dias, calendario.contagens())
    DESTINO.write_text(svg, encoding="utf-8", newline="\n")
