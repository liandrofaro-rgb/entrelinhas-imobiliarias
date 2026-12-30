#!/usr/bin/env python3
"""Gera as páginas de artigos a partir de content/artigos.json.

Uso: python3 scripts/build-articles.py
Escreve: dist/artigo-<slug>.html, dist/capa-<slug>.svg, a lista em dist/artigos.html
e as entradas no sitemap. Segue content/guia-editorial-artigos.md.
"""
import hashlib, html, json, re, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import geo
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
ORIGIN = 'https://liandrofaro.adv.br'
MESES = ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ']
FORMATOS = {'analise': 'ANÁLISE', 'explicativo': 'EXPLICANDO', 'debate': 'EM DEBATE', 'caso': 'CASO PRÁTICO', 'roteiro': 'ROTEIRO', 'guia': 'GUIA PRÁTICO'}


def curta(iso):
    d = date.fromisoformat(iso)
    return f'{d.day} {MESES[d.month - 1]} {d.year}'


INTERNO = r'(?:https://liandrofaro\.adv\.br)?(/[^)\s]*)'


def inline(t):
    t = html.escape(t, quote=False)
    # link interno (caminho a partir da raiz ou endereço do próprio site): mesma aba
    t = re.sub(r'\[([^\]]+)\]\(' + INTERNO + r'\)', r'<a class="art-cite" href="\2">\1</a>', t)
    t = re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)', r'<a class="art-cite" href="\2" target="_blank" rel="noopener">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'==(.+?)==', r'<mark class="kw">\1</mark>', t)
    return re.sub(r'(?<![*\w])\*([^*\s][^*]*?)\*(?![*\w])', r'<em>\1</em>', t)


def plain(t):
    return re.sub(r'\*\*|\*|==', '', re.sub(r'\[([^\]]+)\]\((?:https://|/)[^)\s]+\)', r'\1', t))


def tabela(p):
    # tabela comparativa: "|| Critério | Coluna A | Coluna B" + uma linha por critério (células separadas por " | ")
    linhas = [l.split(' | ') for l in p[3:].split('\n')]
    cab, corpo = linhas[0], linhas[1:]
    th = ''.join(f'<th scope="col">{inline(c)}</th>' for c in cab)
    tr = ''.join('<tr>' + f'<th scope="row">{inline(l[0])}</th>' + ''.join(f'<td data-label="{html.escape(plain(cab[i + 1]), quote=True)}">{inline(c)}</td>' for i, c in enumerate(l[1:])) + '</tr>\n' for l in corpo)
    return f'<div class="art-table-wrap"><table class="art-table"><thead><tr>{th}</tr></thead>\n<tbody>\n{tr}</tbody></table></div>\n'


def lista(p):
    # passo a passo: linhas "1. ...", "2. ..."; itens: linhas "- ..."
    linhas = [l.strip() for l in p.split('\n') if l.strip()]
    if linhas[0].startswith('1. '):
        return '<ol class="art-passos">\n' + ''.join(f'<li>{inline(l.split(". ", 1)[1])}</li>\n' for l in linhas) + '</ol>\n'
    return '<ul class="art-itens">\n' + ''.join(f'<li>{inline(l[2:])}</li>\n' for l in linhas) + '</ul>\n'


def figura(p):
    # mapa ou ilustração do próprio site: "!! arquivo.svg | texto alternativo | legenda"
    arq, alt, leg = (p[3:].split(' | ') + ['', ''])[:3]
    cap = f'<figcaption>{inline(leg)}</figcaption>' if leg else ''
    return f'<figure class="art-figure"><img src="{html.escape(arq, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy" decoding="async">{cap}</figure>\n'


def para(p):
    if p.startswith('!! '): return figura(p)
    if p.startswith('|| '): return tabela(p)
    if p.startswith('1. ') or p.startswith('- '): return lista(p)
    # citação literal em destaque: "> “texto” | Min. Fulano, relator (REsp 0)"
    if p.startswith('> '):
        texto, _, autor = p[2:].partition(' | ')
        cite = f'<cite>{inline(autor)}</cite>' if autor else ''
        return f'<blockquote class="art-quote"><p>{inline(texto)}</p>{cite}</blockquote>\n'
    return f'<p>{inline(p)}</p>\n'


def paras(lista):
    return ''.join(para(p) for p in lista)


# ---------- capa (estilo A: capa editorial escura com blocos isométricos) ----------
def cube(cx, cy, a, h, top, left, right):
    p = lambda *xy: ' '.join(f'{x},{y}' for x, y in xy)
    return (f'<polygon points="{p((cx-a,cy),(cx,cy-a//2),(cx+a,cy),(cx,cy+a//2))}" fill="{top}"/>'
            f'<polygon points="{p((cx-a,cy),(cx,cy+a//2),(cx,cy+a//2+h),(cx-a,cy+h))}" fill="{left}"/>'
            f'<polygon points="{p((cx+a,cy),(cx,cy+a//2),(cx,cy+a//2+h),(cx+a,cy+h))}" fill="{right}"/>')


BLUE = ('#8fb8dc', '#1e5e91', '#12375b')
PALE = ('#bcd3e6', '#1e5e91', '#12375b')
GOLD = ('#c8a154', '#a8863f', '#8a6c2e')


def blocos(seed):
    v = seed % 3
    if v == 0:  # pilha
        return cube(900, 430, 120, 110, *BLUE) + cube(940, 310, 100, 70, *PALE) + cube(970, 200, 70, 50, *GOLD)
    if v == 1:  # escada
        return cube(760, 470, 80, 60, *BLUE) + cube(890, 400, 80, 100, *PALE) + cube(1020, 330, 80, 150, *BLUE) + cube(1020, 190, 60, 40, *GOLD)
    return cube(820, 430, 90, 110, *BLUE) + cube(990, 350, 90, 170, *PALE) + cube(905, 260, 60, 40, *GOLD)  # torres



# ---------- cenas exclusivas por artigo (mesma identidade: azul-marinho, isométrico, um detalhe dourado) ----------
def face(lado, cx, cy, a, h, pts):
    """Mapeia pontos (u,v) de 0 a 1 para uma face esquerda ('e') ou direita ('d') do cubo."""
    out = []
    for u, v in pts:
        if lado == 'e': out.append((cx - a + a * u, cy + (a / 2) * u + h * v))
        else: out.append((cx + a * u, cy + a / 2 - (a / 2) * u + h * v))
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in out)


def janelas(lado, cx, cy, a, h, cols, rows, cor, ouro=None):
    out = ''
    for i in range(cols):
        for j in range(rows):
            u0, u1 = 0.12 + i * (0.76 / cols), 0.12 + i * (0.76 / cols) + 0.76 / cols * 0.62
            v0, v1 = 0.07 + j * (0.86 / rows), 0.07 + j * (0.86 / rows) + 0.86 / rows * 0.55
            c = '#c8a154' if ouro == (i, j) else cor
            out += f'<polygon points="{face(lado, cx, cy, a, h, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])}" fill="{c}"/>'
    return out


def cena_airbnb():
    cx, cy, a, h = 900, 250, 120, 250
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(cx, cy, a, h, *BLUE)
            + janelas('e', cx, cy, a, h, 3, 5, '#bcd3e6') + janelas('d', cx, cy, a, h, 3, 5, '#5f8fb8', ouro=(1, 2))
            + cube(780, 520, 55, 38, *GOLD)
            + '<path d="M762 506 q18 -26 36 0" fill="none" stroke="#8a6c2e" stroke-width="5" stroke-linecap="round"/>')


def cena_usucapiao():
    cx, cy, a, h = 900, 400, 110, 110
    relogio = [(0.5 + 0.30 * __import__('math').cos(t / 24 * 6.2832), 0.5 + 0.30 * __import__('math').sin(t / 24 * 6.2832)) for t in range(24)]
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(cx, cy, a, h, *BLUE).replace(f'<polygon points="{cx-a},{cy} {cx},{cy-a//2} {cx+a},{cy} {cx},{cy+a//2}" fill="#8fb8dc"/>', '')
            + f'<polygon points="{cx-a},{cy} {cx},{cy+a//2} {cx},265" fill="#1e5e91" stroke="#07172f" stroke-width="3"/>'
            + f'<polygon points="{cx+a},{cy} {cx},{cy+a//2} {cx},265" fill="#12375b" stroke="#07172f" stroke-width="3"/>'
            + f'<polygon points="{face("e", cx, cy, a, h, [(0.15, 0.25), (0.45, 0.25), (0.45, 0.95), (0.15, 0.95)])}" fill="#bcd3e6"/>'
            + f'<polygon points="{face("d", cx, cy, a, h, relogio)}" fill="#07172f" stroke="#c8a154" stroke-width="6"/>'
            + f'<polyline points="{face("d", cx, cy, a, h, [(0.5, 0.25), (0.5, 0.5), (0.68, 0.62)])}" fill="none" stroke="#c8a154" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')


def cena_distrato():
    # bloco azul (o que permanece) e bloco dourado (a parte retida), sobre a base do empreendimento
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 400, 110, 150, *BLUE) + janelas('e', 840, 400, 110, 150, 3, 3, '#bcd3e6') + janelas('d', 840, 400, 110, 150, 3, 3, '#5f8fb8')
            + cube(1010, 330, 70, 90, *GOLD)
            + '<circle cx="1010" cy="190" r="42" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<circle cx="995" cy="178" r="7" fill="none" stroke="#07172f" stroke-width="4"/><circle cx="1025" cy="204" r="7" fill="none" stroke="#07172f" stroke-width="4"/>'
            + '<path d="M1030 174 L990 208" stroke="#07172f" stroke-width="5" stroke-linecap="round"/>')


def cena_caso_heranca():
    import math
    cx, cy, a, h = 900, 400, 110, 110
    coracao = []
    for t in range(0, 36):
        r = t / 36 * 2 * math.pi
        x = 16 * math.sin(r) ** 3
        y = 13 * math.cos(r) - 5 * math.cos(2 * r) - 2 * math.cos(3 * r) - math.cos(4 * r)
        coracao.append((0.5 + x / 40, 0.46 - y / 40))
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(cx, cy, a, h, *BLUE).replace(f'<polygon points="{cx-a},{cy} {cx},{cy-a//2} {cx+a},{cy} {cx},{cy+a//2}" fill="#8fb8dc"/>', '')
            + f'<polygon points="{cx-a},{cy} {cx},{cy+a//2} {cx},265" fill="#1e5e91" stroke="#07172f" stroke-width="3"/>'
            + f'<polygon points="{cx+a},{cy} {cx},{cy+a//2} {cx},265" fill="#12375b" stroke="#07172f" stroke-width="3"/>'
            + f'<polygon points="{face("e", cx, cy, a, h, [(0.15, 0.25), (0.45, 0.25), (0.45, 0.95), (0.15, 0.95)])}" fill="#bcd3e6"/>'
            + f'<polygon points="{face("d", cx, cy, a, h, coracao)}" fill="#c8a154" stroke="#8a6c2e" stroke-width="3"/>')


def cena_inventario_itcmd():
    # prédio do cartório (azul) e moeda dourada com o sinal de percentual: o imposto ao lado da escritura
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 400, 110, 150, *BLUE) + janelas('e', 840, 400, 110, 150, 3, 3, '#bcd3e6') + janelas('d', 840, 400, 110, 150, 3, 3, '#5f8fb8')
            + cube(1010, 340, 70, 80, *PALE)
            + '<circle cx="1010" cy="200" r="46" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<text x="1010" y="219" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="52" fill="#07172f" stroke="none">%</text>')


def cena_violencia_patrimonial():
    # cartório (azul) e escudo dourado com visto: a proteção entra no ato
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 400, 110, 150, *BLUE) + janelas('e', 840, 400, 110, 150, 3, 3, '#bcd3e6') + janelas('d', 840, 400, 110, 150, 3, 3, '#5f8fb8')
            + cube(1010, 340, 70, 80, *PALE)
            + '<polygon points="1010,150 1060,170 1060,215 1010,255 960,215 960,170" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<polyline points="988,202 1005,220 1036,184" fill="none" stroke="#07172f" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')


def cena_terreno_marinha():
    # casa (azul) avançando sobre a faixa da maré de 1831: ondas douradas e o marco da linha
    ondas = ''.join(f'<path d="M{700 + k * 24} {540 + k * 30} q22 -16 44 0 t44 0 t44 0" fill="none" stroke="#c8a154" stroke-width="7" stroke-linecap="round"/>' for k in range(3))
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + ondas
            + cube(940, 380, 110, 130, *BLUE) + janelas('e', 940, 380, 110, 130, 3, 3, '#bcd3e6') + janelas('d', 940, 380, 110, 130, 3, 3, '#5f8fb8')
            + '<rect x="752" y="300" width="14" height="190" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<polygon points="766,296 866,320 766,344" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<text x="804" y="328" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="20" fill="#07172f" stroke="none">1831</text>')



def cena_herdeiro():
    # a casa da família (azul) com uma chave dourada: a posse exclusiva
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(880, 400, 110, 140, *BLUE) + janelas('e', 880, 400, 110, 140, 3, 3, '#bcd3e6') + janelas('d', 880, 400, 110, 140, 3, 3, '#5f8fb8')
            + '<circle cx="990" cy="210" r="40" fill="none" stroke="#c8a154" stroke-width="16"/>'
            + '<rect x="1020" y="203" width="120" height="14" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<rect x="1100" y="217" width="14" height="36" fill="#c8a154" stroke="#07172f" stroke-width="3"/><rect x="1074" y="217" width="14" height="26" fill="#c8a154" stroke="#07172f" stroke-width="3"/>')


def cena_cartorio_justica():
    # dois blocos lado a lado (cartório e fórum) ligados por uma ponte dourada: dois caminhos, um registro
    return (f'<polygon points="640,570 900,440 1160,570 900,700" fill="#12375b" fill-opacity=".55"/>'
            + cube(790, 420, 90, 130, *BLUE) + janelas('e', 790, 420, 90, 130, 2, 3, '#bcd3e6') + janelas('d', 790, 420, 90, 130, 2, 3, '#5f8fb8')
            + cube(1010, 420, 90, 190, *PALE) + janelas('e', 1010, 420, 90, 190, 2, 4, '#5f8fb8') + janelas('d', 1010, 420, 90, 190, 2, 4, '#bcd3e6')
            + cube(900, 360, 40, 18, *GOLD))


def cena_gaveta():
    # gaveta (azul) entreaberta com um papel dourado: o contrato guardado, sem registro
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(860, 430, 120, 120, *BLUE)
            + f'<polygon points="{face("e", 860, 430, 120, 120, [(0.18, 0.2), (0.82, 0.2), (0.82, 0.6), (0.18, 0.6)])}" fill="#1e5e91" stroke="#bcd3e6" stroke-width="4"/>'
            + f'<polygon points="{face("e", 860, 430, 120, 120, [(0.42, 0.34), (0.58, 0.34), (0.58, 0.4), (0.42, 0.4)])}" fill="#c8a154"/>'
            + '<polygon points="960,250 1060,222 1100,300 1000,330" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M1005 282 l62 -17 M1012 303 l62 -17" stroke="#07172f" stroke-width="5" stroke-linecap="round"/>')


def cena_itbi_belem():
    # prédio (azul) e moeda dourada com "ITBI": o imposto sobre a transmissão
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 400, 110, 150, *BLUE) + janelas('e', 840, 400, 110, 150, 3, 3, '#bcd3e6') + janelas('d', 840, 400, 110, 150, 3, 3, '#5f8fb8')
            + cube(1010, 340, 70, 80, *PALE)
            + '<circle cx="1010" cy="200" r="52" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<text x="1010" y="214" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="34" fill="#07172f" stroke="none">ITBI</text>')


def cena_furto_portaria():
    # prédio (azul) com a portaria em destaque e um cadeado dourado aberto: o controle de acesso que falhou
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(860, 330, 110, 220, *BLUE) + janelas('e', 860, 330, 110, 220, 3, 5, '#bcd3e6') + janelas('d', 860, 330, 110, 220, 3, 5, '#5f8fb8')
            + f'<polygon points="{face("e", 860, 330, 110, 220, [(0.38, 0.8), (0.62, 0.8), (0.62, 1.0), (0.38, 1.0)])}" fill="#c8a154"/>'
            + '<rect x="990" y="250" width="100" height="80" rx="10" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M1010 250 v-38 a30 30 0 0 1 60 0 v-6" fill="none" stroke="#c8a154" stroke-width="14" stroke-linecap="round"/>'
            + '<circle cx="1040" cy="282" r="10" fill="#07172f"/><rect x="1035" y="285" width="10" height="24" fill="#07172f"/>')


def cena_colacao():
    # casa da família (azul) e balança dourada: o bem recebido em vida volta para a conta da herança
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(820, 420, 100, 130, *BLUE) + janelas('e', 820, 420, 100, 130, 3, 3, '#bcd3e6') + janelas('d', 820, 420, 100, 130, 3, 3, '#5f8fb8')
            + '<rect x="1033" y="200" width="14" height="230" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<rect x="990" y="430" width="100" height="16" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<rect x="960" y="210" width="160" height="12" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M970 222 l-22 60 h44 z M1110 222 l-22 60 h44 z" fill="none" stroke="#c8a154" stroke-width="5"/>'
            + '<path d="M944 282 a26 14 0 0 0 52 0 z M1084 282 a26 14 0 0 0 52 0 z" fill="#c8a154" stroke="#07172f" stroke-width="3"/>')


def cena_print_prova():
    # celular (azul) com balões de conversa e um selo dourado: a captura de tela como prova
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(880, 420, 110, 40, *BLUE)
            + '<rect x="800" y="150" width="170" height="300" rx="22" fill="#1e5e91" stroke="#07172f" stroke-width="3"/>'
            + '<rect x="815" y="180" width="140" height="240" rx="6" fill="#bcd3e6"/>'
            + '<rect x="828" y="198" width="90" height="34" rx="12" fill="#5f8fb8"/>'
            + '<rect x="852" y="246" width="90" height="34" rx="12" fill="#ffffff"/>'
            + '<rect x="828" y="294" width="100" height="34" rx="12" fill="#5f8fb8"/>'
            + '<circle cx="1040" cy="330" r="58" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M1012 330 l20 20 l38 -42" fill="none" stroke="#07172f" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')


def cena_adpf_1375():
    # casa antiga (azul) e duas alianças douradas: casamentos anteriores a 1988 e a partilha consolidada
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(830, 420, 110, 130, *BLUE) + janelas('e', 830, 420, 110, 130, 3, 3, '#bcd3e6') + janelas('d', 830, 420, 110, 130, 3, 3, '#5f8fb8')
            + '<circle cx="1010" cy="250" r="44" fill="none" stroke="#c8a154" stroke-width="14"/>'
            + '<circle cx="1068" cy="282" r="44" fill="none" stroke="#c8a154" stroke-width="14"/>'
            + '<text x="1040" y="380" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="34" fill="#c8a154" stroke="none">1988</text>')


def cena_adjudicado_estado():
    # edifício público com colunas (azul) e moeda dourada: o crédito passa do imóvel para a indenização
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(850, 420, 120, 120, *BLUE)
            + ''.join(f'<polygon points="{face("e", 850, 420, 120, 120, [(u, 0.15), (u + 0.08, 0.15), (u + 0.08, 0.95), (u, 0.95)])}" fill="#bcd3e6"/>' for u in (0.12, 0.34, 0.56, 0.78))
            + '<polygon points="730,420 850,330 970,420" fill="#8fb8dc" stroke="#07172f" stroke-width="3"/>'
            + '<circle cx="1040" cy="230" r="52" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<text x="1040" y="246" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="44" fill="#07172f" stroke="none">R$</text>')


def cena_aluguel_tributo():
    # prédio de apartamentos (azul) e recibo dourado: a nota fiscal do aluguel
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 360, 110, 200, *BLUE) + janelas('e', 840, 360, 110, 200, 3, 4, '#bcd3e6') + janelas('d', 840, 360, 110, 200, 3, 4, '#5f8fb8')
            + '<path d="M985 180 h110 v190 l-18 -12 l-18 12 l-18 -12 l-18 12 l-18 -12 l-20 12 z" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M1005 220 h70 M1005 250 h70 M1005 280 h45" stroke="#07172f" stroke-width="6" stroke-linecap="round"/>')


def cena_aluguel_reajuste():
    # prédio (azul) e seta dourada para cima: o reajuste do aluguel
    return (f'<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 380, 110, 180, *BLUE) + janelas('e', 840, 380, 110, 180, 3, 4, '#bcd3e6') + janelas('d', 840, 380, 110, 180, 3, 4, '#5f8fb8', ouro=(1, 1))
            + cube(1010, 400, 50, 40, *PALE) + cube(1010, 330, 50, 40, *PALE)
            + '<path d="M1010 300 V170 M970 210 L1010 165 L1050 210" fill="none" stroke="#c8a154" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>')


def cena_cohab():
    # conjunto habitacional: três casas iguais (azuis) e um título dourado com sinal de conferido
    return (f'<polygon points="620,580 900,440 1180,580 900,720" fill="#12375b" fill-opacity=".55"/>'
            + cube(760, 470, 80, 90, *BLUE) + janelas('e', 760, 470, 80, 90, 2, 2, '#bcd3e6') + janelas('d', 760, 470, 80, 90, 2, 2, '#5f8fb8')
            + cube(900, 400, 80, 90, *BLUE) + janelas('e', 900, 400, 80, 90, 2, 2, '#bcd3e6') + janelas('d', 900, 400, 80, 90, 2, 2, '#5f8fb8')
            + cube(1040, 470, 80, 90, *PALE) + janelas('e', 1040, 470, 80, 90, 2, 2, '#5f8fb8') + janelas('d', 1040, 470, 80, 90, 2, 2, '#bcd3e6')
            + '<polygon points="960,150 1080,120 1120,230 1000,260" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M1012 196 l20 22 l46 -56" fill="none" stroke="#07172f" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>')


def cena_iptu_belem():
    # casa (azul) e carnê dourado com a etiqueta IPTU: a conta que se confere
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(820, 420, 100, 130, *BLUE) + janelas('e', 820, 420, 100, 130, 3, 3, '#bcd3e6') + janelas('d', 820, 420, 100, 130, 3, 3, '#5f8fb8')
            + '<rect x="960" y="170" width="150" height="200" rx="8" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<text x="1035" y="222" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="40" fill="#07172f" stroke="none">IPTU</text>'
            + '<path d="M982 250 h106 M982 280 h106 M982 310 h64" stroke="#07172f" stroke-width="6" stroke-linecap="round"/>')


def cena_vender_2027():
    # casa (azul) e placa dourada de 2027: a venda depois da virada do ano
    cx, cy, a, h = 850, 420, 110, 110
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(cx, cy, a, h, *BLUE)
            + f'<polygon points="{cx-a},{cy} {cx},{cy+a//2} {cx},285" fill="#1e5e91"/><polygon points="{cx+a},{cy} {cx},{cy+a//2} {cx},285" fill="#12375b"/>'
            + f'<polygon points="{face("e", cx, cy, a, h, [(0.35, 0.3), (0.65, 0.3), (0.65, 1), (0.35, 1)])}" fill="#bcd3e6"/>'
            + '<rect x="1038" y="230" width="14" height="260" fill="#bcd3e6"/>'
            + '<rect x="965" y="180" width="160" height="90" rx="8" fill="#c8a154"/>'
            + '<text x="1045" y="242" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="50" fill="#07172f" stroke="none">2027</text>')


def cena_divida_antigo_dono():
    # prédio (azul) e lupa dourada: a pesquisa sobre quem vende
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(840, 370, 110, 190, *BLUE) + janelas('e', 840, 370, 110, 190, 3, 4, '#bcd3e6') + janelas('d', 840, 370, 110, 190, 3, 4, '#5f8fb8', ouro=(1, 1))
            + '<path d="M1062 292 L1118 356" stroke="#c8a154" stroke-width="24" stroke-linecap="round"/>'
            + '<circle cx="1015" cy="238" r="66" fill="#0c2a4a" stroke="#c8a154" stroke-width="16"/>'
            + '<path d="M985 222 h60 M985 248 h40" stroke="#bcd3e6" stroke-width="8" stroke-linecap="round"/>')


def cena_leilao_acordo():
    # casa (azul) e martelo dourado: a venda concluída no leilão
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(810, 420, 95, 120, *BLUE) + janelas('e', 810, 420, 95, 120, 2, 2, '#bcd3e6') + janelas('d', 810, 420, 95, 120, 2, 2, '#5f8fb8')
            + cube(1010, 440, 75, 30, *PALE)
            + '<g transform="rotate(-35 1010 280)"><rect x="1002" y="280" width="18" height="170" rx="6" fill="#c8a154"/>'
            + '<rect x="945" y="225" width="132" height="70" rx="8" fill="#c8a154"/><rect x="932" y="215" width="20" height="90" rx="5" fill="#a8863f"/><rect x="1070" y="215" width="20" height="90" rx="5" fill="#a8863f"/></g>')


def cena_mcmv_2027():
    # dois blocos de apartamentos (azuis) e chave dourada: o primeiro imóvel
    return ('<polygon points="620,580 900,440 1180,580 900,720" fill="#12375b" fill-opacity=".55"/>'
            + cube(990, 390, 85, 150, *PALE) + janelas('e', 990, 390, 85, 150, 2, 4, '#5f8fb8') + janelas('d', 990, 390, 85, 150, 2, 4, '#1e5e91')
            + cube(800, 420, 85, 170, *BLUE) + janelas('e', 800, 420, 85, 170, 2, 4, '#bcd3e6') + janelas('d', 800, 420, 85, 170, 2, 4, '#5f8fb8')
            + '<circle cx="860" cy="220" r="42" fill="none" stroke="#c8a154" stroke-width="18"/>'
            + '<path d="M902 220 H1040 V256 M1000 220 V246" fill="none" stroke="#c8a154" stroke-width="18" stroke-linejoin="round"/>')


def cena_quarenta_anos():
    # casa (azul) e selo dourado com 40 anos: o tempo de moradia
    cx, cy, a, h = 850, 420, 110, 110
    return ('<polygon points="660,560 900,440 1140,560 900,680" fill="#12375b" fill-opacity=".55"/>'
            + cube(cx, cy, a, h, *BLUE)
            + f'<polygon points="{cx-a},{cy} {cx},{cy+a//2} {cx},285" fill="#1e5e91"/><polygon points="{cx+a},{cy} {cx},{cy+a//2} {cx},285" fill="#12375b"/>'
            + f'<polygon points="{face("e", cx, cy, a, h, [(0.35, 0.3), (0.65, 0.3), (0.65, 1), (0.35, 1)])}" fill="#bcd3e6"/>'
            + '<circle cx="1040" cy="240" r="76" fill="#c8a154"/><circle cx="1040" cy="240" r="62" fill="none" stroke="#07172f" stroke-width="3"/>'
            + '<text x="1040" y="250" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="58" fill="#07172f" stroke="none">40</text>'
            + '<text x="1040" y="280" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="22" fill="#07172f" stroke="none">ANOS</text>')


def cena_pai_filho():
    # casa grande (azul), casa menor (dourada) no mesmo terreno: o pai e o filho
    return ('<polygon points="620,570 900,430 1180,570 900,710" fill="#12375b" fill-opacity=".55"/>'
            + cube(820, 390, 110, 140, *BLUE) + janelas('e', 820, 390, 110, 140, 3, 3, '#bcd3e6') + janelas('d', 820, 390, 110, 140, 3, 3, '#5f8fb8')
            + cube(1030, 490, 65, 65, *GOLD) + janelas('e', 1030, 490, 65, 65, 2, 1, '#07172f') + janelas('d', 1030, 490, 65, 65, 2, 1, '#07172f')
            + '<path d="M850 300 C880 210 1000 210 1026 420" fill="none" stroke="#c8a154" stroke-width="8" stroke-dasharray="4 18" stroke-linecap="round"/>')


def cena_leguas():
    # duas faixas em arco (as léguas) sobre a orla, com um lote dourado na sobreposição
    arco1 = '<path d="M700 600 A260 150 0 0 1 1100 520" fill="none" stroke="#c8a154" stroke-width="10" stroke-linecap="round"/>'
    arco2 = '<path d="M640 640 A340 200 0 0 1 1160 520" fill="none" stroke="#5f8fb8" stroke-width="8" stroke-dasharray="18 12" stroke-linecap="round"/>'
    return (f'<polygon points="640,580 900,450 1160,580 900,710" fill="#12375b" fill-opacity=".55"/>'
            + arco2 + arco1
            + cube(840, 420, 90, 120, *BLUE) + janelas('e', 840, 420, 90, 120, 2, 3, '#bcd3e6') + janelas('d', 840, 420, 90, 120, 2, 3, '#5f8fb8')
            + cube(990, 470, 60, 40, *GOLD)
            + '<text x="1000" y="300" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="30" fill="#c8a154" stroke="none">1627 · 1899</text>')


# ---------- cluster usucapião (30/12/2026) ----------
def _chao():
    return '<polygon points="640,575 900,445 1160,575 900,705" fill="#12375b" fill-opacity=".55"/>'


def _casa(cx, cy, a, h):
    return (cube(cx, cy, a, h, *BLUE)
            + f'<polygon points="{cx-a},{cy} {cx},{cy+a//2} {cx},{cy-a+15}" fill="#1e5e91"/><polygon points="{cx+a},{cy} {cx},{cy+a//2} {cx},{cy-a+15}" fill="#12375b"/>'
            + f'<polygon points="{face("e", cx, cy, a, h, [(0.35, 0.35), (0.65, 0.35), (0.65, 1), (0.35, 1)])}" fill="#bcd3e6"/>')


def _selo(texto, sub='', x=1040, y=240):
    return (f'<circle cx="{x}" cy="{y}" r="74" fill="#c8a154"/><circle cx="{x}" cy="{y}" r="60" fill="none" stroke="#07172f" stroke-width="3"/>'
            f'<text x="{x}" y="{y + (8 if not sub else 4)}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="{46 if len(texto) < 4 else 32}" fill="#07172f" stroke="none">{texto}</text>'
            + (f'<text x="{x}" y="{y + 32}" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="20" fill="#07172f" stroke="none">{sub}</text>' if sub else ''))


def cena_bem_publico():
    # prédio público com bandeira dourada ao lado de uma casa
    return (_chao() + cube(860, 360, 120, 170, *PALE) + janelas('e', 860, 360, 120, 170, 3, 3, '#5f8fb8') + janelas('d', 860, 360, 120, 170, 3, 3, '#1e5e91')
            + '<path d="M860 300 V170" stroke="#c8a154" stroke-width="8"/><polygon points="864,172 960,196 864,222" fill="#c8a154"/>'
            + cube(1060, 520, 55, 45, *BLUE))


def cena_familiar():
    return _chao() + _casa(840, 420, 110, 110) + _selo('2', 'ANOS')


def cena_documentos():
    folhas = ''.join(f'<polygon points="{960 + k*14},{200 - k*18} {1110 + k*14},{230 - k*18} {1080 + k*14},{360 - k*18} {930 + k*14},{330 - k*18}" fill="{c}" stroke="#07172f" stroke-width="3"/>'
                     for k, c in enumerate(['#bcd3e6', '#8fb8dc', '#c8a154']))
    return _chao() + _casa(820, 430, 105, 105) + folhas


def cena_recibo_gaveta():
    return (_chao() + cube(860, 420, 130, 120, *BLUE)
            + f'<polygon points="{face("d", 860, 420, 130, 120, [(0.2, 0.3), (0.8, 0.3), (0.8, 0.7), (0.2, 0.7)])}" fill="#07172f"/>'
            + '<polygon points="900,330 1040,300 1060,380 920,410" fill="#c8a154" stroke="#07172f" stroke-width="3"/>'
            + '<path d="M935 350 H1020 M940 372 H1000" stroke="#07172f" stroke-width="5"/>')


def cena_sem_matricula():
    lotes = ''
    for i in range(3):
        for j in range(3):
            cx, cy = 820 + (i - j) * 90, 380 + (i + j) * 45
            lotes += cube(cx, cy, 80, 14 if (i, j) != (1, 1) else 70, *(GOLD if (i, j) == (1, 1) else BLUE))
    return lotes + '<path d="M1060 250 l40 40 M1100 250 l-40 40" stroke="#c8a154" stroke-width="10" stroke-linecap="round"/>'


def cena_justica():
    # fórum (pilares nas fachadas) e balança dourada
    return (_chao() + cube(880, 360, 130, 160, *PALE) + janelas('e', 880, 360, 130, 160, 4, 1, '#1e5e91') + janelas('d', 880, 360, 130, 160, 4, 1, '#12375b')
            + '<path d="M1070 170 V270 M1010 195 H1130" stroke="#c8a154" stroke-width="7" stroke-linecap="round"/>'
            + '<path d="M995 195 l-20 40 h40 z M1125 195 l-20 40 h40 z" fill="#c8a154"/>')


def cena_contestada():
    return _chao() + _casa(820, 430, 105, 105) + cube(1050, 500, 60, 60, *PALE) + _selo('!', x=1040, y=230)


def cena_financiado():
    return _chao() + _casa(830, 430, 110, 110) + _selo('%', x=1040, y=240)


CENAS = {'usucapiao-imovel-publico-cohab-terreno-de-marinha': cena_bem_publico, 'usucapiao-familiar-abandono-do-lar-dois-anos': cena_familiar, 'documentos-e-provas-para-usucapiao': cena_documentos, 'usucapiao-com-recibo-ou-contrato-de-gaveta': cena_recibo_gaveta, 'usucapiao-terreno-sem-matricula-loteamento-irregular': cena_sem_matricula, 'usucapiao-na-justica-quanto-custa-quanto-demora': cena_justica, 'usucapiao-contestada-o-dono-apareceu': cena_contestada, 'usucapiao-imovel-financiado-banco-caixa': cena_financiado, 'primeira-e-segunda-legua-patrimonial-belem-mapa-bairros': cena_leguas, 'iptu-belem-2027-o-que-muda-valor-venal-como-contestar': cena_iptu_belem, 'vender-imovel-2027-pessoa-fisica-paga-ibs-cbs': cena_vender_2027, 'comprar-imovel-divida-do-antigo-dono-risco-certidoes': cena_divida_antigo_dono, 'leilao-judicial-acordo-depois-da-arrematacao': cena_leilao_acordo, 'minha-casa-minha-vida-2027-belem-teto-juros': cena_mcmv_2027, 'moro-ha-40-anos-no-imovel-tenho-algum-direito': cena_quarenta_anos, 'filho-pode-usucapir-imovel-do-pai-vivo': cena_pai_filho, 'cohab-belem-ananindeua-regularizacao': cena_cohab, 'print-de-tela-vale-como-prova-no-processo-civil': cena_print_prova, 'adpf-1375-casamentos-antes-de-1988-partilhas-antigas': cena_adpf_1375, 'imovel-adjudicado-ocupado-pelo-estado-credor-recebe-o-valor': cena_adjudicado_estado, 'aluguel-reforma-tributaria-2027-quem-paga-ibs-cbs': cena_aluguel_tributo, 'aluguel-acima-da-inflacao-reajuste-segue-o-contrato': cena_aluguel_reajuste, 'condominio-furto-portaria-falha-de-quem-vigia': cena_furto_portaria, 'imovel-vendido-aos-netos-sem-pagamento-volta-ao-inventario': cena_colacao, 'herdeiro-usucapiao-imovel-da-familia-posse-exclusiva': cena_herdeiro, 'usucapiao-cartorio-ou-justica-quem-pode-discordar': cena_cartorio_justica, 'contrato-de-gaveta-vale-mas-nao-faz-dono': cena_gaveta, 'itbi-belem-base-de-calculo-e-capital-da-empresa': cena_itbi_belem, 'terreno-de-marinha-belem-regua-1831': cena_terreno_marinha, 'cartorio-violencia-patrimonial-mulher-provimento-222': cena_violencia_patrimonial, 'inventario-cartorio-itcmd-imposto-nao-sumiu': cena_inventario_itcmd, 'distrato-regime-define-retencao': cena_distrato, 'airbnb-condominio-destinacao-nao-plataforma': cena_airbnb, 'usucapiao-tempo-nao-faz-dono': cena_usucapiao}

def quebra(titulo, limite=17):
    linhas, atual = [], ''
    for palavra in titulo.split():
        if atual and len(atual) + 1 + len(palavra) > limite:
            linhas.append(atual); atual = palavra
        else:
            atual = f'{atual} {palavra}'.strip()
    linhas.append(atual)
    return linhas


def capa(a, hero=False):
    seed = int(hashlib.md5(a['slug'].encode()).hexdigest(), 16)
    titulo = a.get('titulo_capa', a['titulo']).rstrip('.')
    linhas = quebra(titulo if titulo.endswith('?') else titulo + '.')
    if len(linhas) > 5: linhas = linhas[:5]
    tam = 62 if len(linhas) <= 3 else 52
    y0 = 560 - (len(linhas) - 1) * (tam + 13)
    ts = ''.join(f'<tspan x="70" y="{y0 + i * (tam + 13)}">{html.escape(l)}</tspan>' for i, l in enumerate(linhas))
    rotulo = html.escape(f'{FORMATOS[a["formato"]]} · {a["area"]}'.upper())
    if hero and a.get('hero_local'):
        texto = (f'<text x="70" y="250" font-family="Arial,sans-serif" font-weight="700" font-size="30" letter-spacing="5" fill="#c8a154">{html.escape(a["hero_local"].upper())}</text>'
                 f'<text x="70" y="335" font-family="Arial,sans-serif" font-weight="700" font-size="76" fill="#fff">{html.escape(a["hero_titulo"])}</text>'
                 f'<text x="70" y="410" font-family="Arial,sans-serif" font-weight="700" font-size="40" letter-spacing="5" fill="#c8a154">{html.escape(FORMATOS[a["formato"]])}</text>'
                 '<rect x="70" y="440" width="90" height="5" fill="#c8a154"/>')
    elif hero and a.get('capa_chamada'):
        # capa com chamada própria (ex.: "Regularizando imóvel em Belém") e título em até 3 linhas
        lin = quebra(a['capa_titulo'], 16)[:3]
        tsp = ''.join(f'<tspan x="70" y="{330 + i * 66}">{html.escape(l)}</tspan>' for i, l in enumerate(lin))
        texto = (f'<text x="70" y="250" font-family="Arial,sans-serif" font-weight="700" font-size="30" letter-spacing="4" fill="#c8a154">{html.escape(a["capa_chamada"].upper())}</text>'
                 f'<text font-family="Arial,sans-serif" font-weight="700" font-size="58" fill="#fff">{tsp}</text>'
                 f'<rect x="70" y="{330 + (len(lin) - 1) * 66 + 40}" width="90" height="5" fill="#c8a154"/>')
    elif hero:
        texto = (f'<text x="70" y="300" font-family="Arial,sans-serif" font-weight="700" font-size="54" letter-spacing="6" fill="#c8a154">{html.escape(FORMATOS[a["formato"]])}</text>'
                 f'<text x="70" y="360" font-family="Arial,sans-serif" font-weight="700" font-size="34" fill="#fff">{html.escape(a["area"])}</text>'
                 '<rect x="70" y="392" width="90" height="5" fill="#c8a154"/>')
    else:
        texto = (f'<text x="70" y="110" font-family="Arial,sans-serif" font-weight="700" font-size="22" letter-spacing="5" fill="#c8a154">{rotulo}</text>'
                 f'<text font-family="Arial,sans-serif" font-weight="700" font-size="{tam}" fill="#fff">{ts}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" role="img">'
            '<rect width="1200" height="630" fill="#07172f"/><circle cx="900" cy="250" r="330" fill="#0c2a4a"/>'
            '<circle cx="900" cy="250" r="210" fill="#12375b"/>'
            '<g stroke="#1e5e91" stroke-opacity=".35" stroke-width="1"><path d="M0 120H1200M0 240H1200M0 360H1200M0 480H1200M300 0V630M600 0V630M900 0V630"/></g>'
            f'<g stroke="#07172f" stroke-width="3" stroke-linejoin="round">{CENAS[a["slug"]]() if a["slug"] in CENAS else blocos(seed)}</g>'
            f'{texto}</svg>\n')


# ---------- validação e páginas ----------
def palavras(a):
    blocos_ = list(a.get('resposta', [])) + list(a['abertura'])
    for sec in a['secoes']: blocos_ += [x[2:] if x.startswith('> ') else x[3:].replace('|', ' ') if x.startswith('|| ') else x for x in sec['paragrafos'] if not x.startswith('!! ')]
    blocos_ += [a.get('destaque', '')]
    return len(re.sub(r'\s+', ' ', plain(' '.join(blocos_))).split())


def validar(items, noticias):
    erros, vistos = [], set()
    slugs_n = {n['slug'] for n in noticias}
    for a in items:
        s = a.get('slug', '?')
        if s in vistos: erros.append(f'{s}: slug repetido')
        vistos.add(s)
        faltou = False
        for c in ('slug', 'titulo', 'subtitulo', 'descricao', 'area', 'formato', 'data_publicacao', 'abertura', 'secoes', 'fontes'):
            if not a.get(c): erros.append(f'{s}: falta {c}'); faltou = True
        if a.get('formato') not in FORMATOS: erros.append(f'{s}: formato inválido')
        if faltou: continue
        if not 3 <= len(a['secoes']) <= 5: erros.append(f'{s}: precisa de 3 a 5 seções')
        if any(sum(1 for x in sec['paragrafos'] if not x.startswith(('> ', '|| '))) < 2 for sec in a['secoes']): erros.append(f'{s}: cada seção precisa de ao menos 2 parágrafos (texto corrido)')
        n = palavras(a)
        teto = 1600 if a['formato'] == 'guia' else 1300
        if not 700 <= n <= teto: erros.append(f'{s}: {n} palavras (esperado 700 a {teto})')
        if a['formato'] == 'guia' and not a.get('resposta'): erros.append(f'{s}: guia prático precisa de "resposta" (resposta rápida)')
        if a['formato'] == 'guia' and not a.get('pagina_area'): erros.append(f'{s}: guia prático precisa de "pagina_area"')
        pa = a.get('pagina_area')
        if pa and not (DIST / pa.get('arquivo', '')).is_file(): erros.append(f'{s}: pagina_area inexistente: {pa.get("arquivo")}')
        if not all(f['url'].startswith('https://') for f in a['fontes']): erros.append(f'{s}: fontes precisam de https')
        for r in a.get('relacionadas', []):
            if r not in slugs_n: erros.append(f'{s}: notícia relacionada inexistente: {r}')
        pq = a.get('perguntas', [])
        if pq and not 3 <= len(pq) <= 6: erros.append(f'{s}: perguntas frequentes devem ser de 3 a 6')
        for p in pq:
            if not p.get('pergunta', '').endswith('?') or not p.get('resposta'): erros.append(f'{s}: pergunta frequente incompleta: {p.get("pergunta", "?")}')
            elif not 20 <= len(plain(p['resposta']).split()) <= 90: erros.append(f'{s}: resposta da pergunta frequente deve ter de 20 a 90 palavras: {p["pergunta"]}')
    return erros


CONTATOS = '<section class="cv-contact" id="contatos">\n<span class="cv-kicker">CONTATOS</span>\n<h2>Liandro Faro</h2>\n<p class="cv-contact-sub">Advogado e professor · OAB/PA 14.611-A</p>\n<a class="cv-wa" href="https://wa.me/5591984529721" target="_blank" rel="noopener" aria-label="Conversar pelo WhatsApp"><svg class="cv-ic" aria-hidden="true"><use href="footer-icons.svg#icon-whatsapp"></use></svg><span>Conversar no WhatsApp</span></a>\n<ul class="cv-contact-list">\n<li><a href="mailto:liandro@faroadvocacia.adv.br"><svg class="cv-ic" aria-hidden="true"><use href="footer-icons.svg#icon-mail"></use></svg><span><small>E-mail</small>liandro@faroadvocacia.adv.br</span></a></li>\n<li><a href="https://www.instagram.com/liandrofaro/" target="_blank" rel="noopener"><svg class="cv-ic" aria-hidden="true"><use href="footer-icons.svg#icon-instagram"></use></svg><span><small>Instagram</small>@liandrofaro</span></a></li>\n<li><div class="cv-contact-loc"><svg class="cv-ic" aria-hidden="true"><use href="footer-icons.svg#icon-location"></use></svg><span><small>Atendimento</small>Belém · Pará · Brasil</span></div></li>\n</ul>\n</section>\n\n'


def pagina_main(a, noticias):
    n = palavras(a)
    minutos = max(1, round(n / 200))
    atual = f' · Atualizado em {curta(a["data_atualizacao"])}' if a.get('data_atualizacao') and a['data_atualizacao'] != a['data_publicacao'] else ''
    meta = f'Por Liandro Faro · {curta(a["data_publicacao"])}{atual} · Leitura de {minutos} minutos'
    nav = [(f's{i+1}', sec['titulo']) for i, sec in enumerate(a['secoes'])] + ([('perguntas', 'Perguntas frequentes')] if a.get('perguntas') else []) + [('fontes', 'Fontes e leitura relacionada')]
    aside = ''.join(f'<a href="#{i}">{html.escape(t)}</a>\n' for i, t in nav)
    resposta = (f'<div class="art-resposta" id="resposta">\n<span class="label">RESPOSTA RÁPIDA</span>\n{paras(a["resposta"])}</div>\n'
                if a.get('resposta') else '')
    out = f'''<div class="reading-head wrap">
<a class="back-link" href="artigos.html">← Artigos</a>
<p class="label">{html.escape((FORMATOS[a["formato"]] + " · " + a["area"]).upper())}</p>
<h1>{html.escape(a["titulo"])}</h1>
<p class="article-deck">{html.escape(a["subtitulo"])}</p>
<div class="article-meta">{html.escape(meta)}</div>
<div class="cv-author">
<img src="liandro-sentado.jpg" width="1365" height="2048" alt="Liandro Faro, advogado">
<div class="cv-author-info">
<span class="cv-author-by">Por</span>
<strong>Liandro Faro</strong>
<span>Advogado e professor · Belém, Pará · OAB/PA 14.611-A</span>
<a class="cv-insta" href="https://www.instagram.com/liandrofaro/" target="_blank" rel="noopener"><svg class="cv-ic" aria-hidden="true"><use href="footer-icons.svg#icon-instagram"></use></svg> @liandrofaro</a>
</div>
</div>
</div>
<figure class="news-hero art-hero wrap">
<img src="capa-{a["slug"]}-hero.svg" width="1200" height="630" alt="{html.escape("Capa do artigo: " + a["titulo"])}">
</figure>
<div class="article-layout wrap">
<aside class="article-aside">
<span class="label">NESTE ARTIGO</span>
{aside}</aside>
<article class="article-body art-essay cv-article">
{resposta}<div class="art-lead">
{paras(a["abertura"])}</div>
'''
    apos = a.get('destaque_apos_secao', 1)
    for i, sec in enumerate(a['secoes']):
        out += f'<section id="s{i+1}">\n<h2>{html.escape(sec["titulo"])}</h2>\n{paras(sec["paragrafos"])}</section>\n'
        if a.get('destaque') and i + 1 == apos:
            out += f'<blockquote class="art-pull">{inline(a["destaque"])}</blockquote>\n'
    if a.get('perguntas'):
        out += '<section id="perguntas" class="art-faq">\n<h2>Perguntas frequentes</h2>\n' + ''.join(
            f'<h3>{html.escape(plain(p["pergunta"]))}</h3>\n<p>{inline(p["resposta"])}</p>\n' for p in a['perguntas']) + '</section>\n'
    if a.get('pagina_area'):
        pa = a['pagina_area']
        out += (f'<aside class="art-area">\n<span class="label">{html.escape(pa.get("rotulo_bloco", "ÁREA DE ATUAÇÃO"))}</span>\n<p><a href="{html.escape(pa["arquivo"])}">{html.escape(pa["rotulo"])}</a></p>\n'
                f'<p class="art-area-sub">{html.escape(pa.get("texto", "Veja como funciona o atendimento nesta área, com as dúvidas mais comuns."))}</p>\n</aside>\n')
    out += CONTATOS
    out += '<section class="source-box art-fontes" id="fontes">\n<span class="label">FONTES E LEITURA RELACIONADA</span>\n'
    if a.get('decisoes'):
        out += '<ul class="art-decisoes">\n' + ''.join(f'<li>{inline(x)}</li>\n' for x in a['decisoes']) + '</ul>\n'
    out += ''.join(f'<a href="{html.escape(f["url"])}" target="_blank" rel="noopener">{html.escape(f["rotulo"])}</a>\n' for f in a['fontes'])
    rel = [x for x in noticias if x['slug'] in a.get('relacionadas', [])]
    if rel:
        out += '<span class="label art-legal">NOTÍCIAS RELACIONADAS</span>\n<ul>\n' + ''.join(f'<li><a href="noticia-{x["slug"]}.html">{html.escape(x["titulo"])}</a></li>\n' for x in rel) + '</ul>\n'
    if a.get('base_legal'):
        out += '<span class="label art-legal">BASE LEGAL</span>\n<ul>\n' + ''.join(f'<li>{inline(l)}</li>\n' for l in a['base_legal']) + '</ul>\n'
    out += '</section>\n'
    aviso = ('Conteúdo informativo. ' if a['formato'] == 'guia' else 'Conteúdo informativo e opinativo. ') + 'Não substitui a análise individual de uma situação concreta.'
    if a.get('hipotetico'): aviso = 'Os casos descritos neste artigo são hipotéticos, criados para ilustrar o tema. ' + aviso
    out += f'<p class="art-aviso">{html.escape(aviso)}</p>\n<div class="art-autor"><strong>Liandro Faro</strong><span>Advogado e professor · Belém, Pará · OAB/PA 14.611-A</span><a href="sobre.html">Quem sou →</a></div>\n'
    out += '<a class="text-link" href="artigos.html">Veja outros artigos <span>→</span>\n</a>\n</article>\n</div>'
    return out


def trocar(arquivo, ini, fim, novo):
    t = arquivo.read_text(encoding='utf-8')
    pad = re.compile(re.escape(ini) + r'.*?' + re.escape(fim), re.S)
    if not pad.search(t): sys.exit(f'marcadores {ini} não encontrados em {arquivo.name}')
    arquivo.write_text(pad.sub(lambda _: ini + '\n' + novo + fim, t), encoding='utf-8')


def main():
    items = json.loads((ROOT / 'content' / 'artigos.json').read_text(encoding='utf-8'))
    noticias = json.loads((ROOT / 'content' / 'noticias.json').read_text(encoding='utf-8'))
    erros = validar(items, noticias)
    if erros: sys.exit('Erros na lista de artigos:\n- ' + '\n- '.join(erros))
    # mais recentes primeiro; na mesma data, o último incluído na lista vem antes
    items = [a for _, a in sorted(enumerate(items), key=lambda x: (x[1]['data_publicacao'], x[0]), reverse=True)]
    modelo = (ROOT / 'content' / 'artigo-template.html').read_text(encoding='utf-8')
    # Páginas feitas à mão (não vêm de artigos.json): ficam fora da limpeza e entram nas listas pela data,
    # junto com os demais. Não há destaque fixo: o artigo mais novo aparece primeiro.
    FIXOS = [dict(arq='artigo-usucapiao-quando-cabe.html', capa='capa-usucapiao-quando-cabe-hero.svg', cat='usucapião',
                  meta='USUCAPIÃO · GUIA PRÁTICO', titulo='Usucapião: quando cabe, quando não cabe e como pedir.',
                  data='2026-10-17', atualizado='2026-12-30'),
             dict(arq='artigo-cohab-belem-ananindeua-regularizacao.html', capa='capa-cohab-belem-ananindeua-regularizacao-hero.svg', cat='registro de imóveis',
                  gerar=dict(slug='cohab-belem-ananindeua-regularizacao', formato='guia', area='Regularização de imóveis', titulo_capa='Casa da COHAB: já é sua no papel?', titulo='', hero_local='Belém e Ananindeua', hero_titulo='Casa da COHAB'),
                  meta='REGISTRO DE IMÓVEIS · GUIA', titulo='Casa da COHAB em Belém e Ananindeua: ela já é sua no papel? Como saber e como regularizar.',
                  data='2026-11-29', atualizado='2026-12-12',
                  perguntas=[{'pergunta': 'Casa da COHAB tem escritura?', 'resposta': 'Algumas têm: as que já receberam o título e o registraram na matrícula. Muitas outras ficaram no contrato ou na quitação. Para saber, peça a certidão da matrícula no cartório de registro de imóveis: só ela mostra em nome de quem a casa está.'}, {'pergunta': 'Termo de quitação da COHAB é escritura?', 'resposta': 'Não. O termo ou recibo de quitação prova que a dívida acabou, mas não transfere a propriedade. Depois da quitação, ainda é preciso obter o título, quando falta, e registrá-lo na matrícula, como prevê o art. 1.245 do Código Civil.'}, {'pergunta': 'Casa da COHAB pode ser vendida?', 'resposta': 'Pode. Se está registrada em nome do vendedor, a venda é normal, por escritura e registro. Se está só no contrato ou quitada sem registro, o vendedor transfere direitos, e o comprador precisa regularizar depois. Há um guia específico sobre a venda neste site.'}, {'pergunta': 'O mutuário da COHAB faleceu. A casa fica quitada?', 'resposta': 'Em regra, o seguro habitacional do contrato quita o saldo devedor na data do óbito, na proporção da renda do falecido. A quitação não transfere a casa: os herdeiros ainda precisam do inventário para registrá-la em seu nome.'}, {'pergunta': 'Comprei a casa de outra pessoa, por contrato de gaveta. Dá para regularizar?', 'resposta': 'Na maioria dos casos, sim. A COHAB-PA tem procedimento de regularização patrimonial para casas repassadas a terceiros, e, conforme os documentos, cabem cessão formal, adjudicação compulsória ou usucapião. O primeiro passo é reunir a cadeia de contratos e recibos.'}, {'pergunta': 'Como acompanhar um processo na COHAB-PA?', 'resposta': 'Se já existe processo aberto na companhia, o andamento pode ser consultado pela consulta pública do Processo Administrativo Eletrônico (PAE) do Estado, como indica a página de perguntas frequentes da COHAB-PA. Guarde sempre o número do protocolo.'}])]
    gerados = set(x['arq'] for x in FIXOS)
    for x in FIXOS:  # dados estruturados nas páginas-guia feitas à mão
        f = DIST / x['arq']; pg = f.read_text(encoding='utf-8')
        desc = re.search(r'<meta name="description" content="([^"]*)"', pg).group(1)
        capa_og = f'og-{x["capa"].removesuffix("-hero.svg")}.png'
        capa_og = capa_og if (DIST / capa_og).exists() else x['capa']
        novo = geo.trocar_ld(pg, geo.ld_guia(x['arq'], x['titulo'], html.unescape(desc), x['data'], capa_og, x.get('perguntas'), x.get('atualizado')))
        if novo != pg: f.write_text(novo, encoding='utf-8')
    for x in FIXOS:
        if 'gerar' in x:
            g = x['gerar']
            (DIST / f'capa-{g["slug"]}.svg').write_text(capa(g), encoding='utf-8')
            (DIST / f'capa-{g["slug"]}-hero.svg').write_text(capa(g, hero=True), encoding='utf-8')
    for a in items:
        arq = f'artigo-{a["slug"]}.html'
        pag = (modelo.replace('<title>{{TITULO}}', '<title>' + html.escape(geo.titulo_busca(a))).replace('{{MAIN}}', pagina_main(a, noticias)).replace('{{TITULO}}', html.escape(a['titulo']))
               .replace('{{DESCRICAO}}', html.escape(a['descricao'])).replace('{{ARQUIVO}}', arq)
               .replace('{{IMAGEM}}', f'capa-{a["slug"]}.svg')
               .replace('{{IMAGEM_OG}}', f'og-capa-{a["slug"]}.png').replace('{{DESCRICAO_OG}}', html.escape(a['subtitulo'])))
        pag = geo.no_head(pag, geo.ld_artigo(a, palavras(a)))
        if not (DIST / f'og-capa-{a["slug"]}.png').exists(): print(f'aviso: falta og-capa-{a["slug"]}.png; rode scripts/build-og-images.py')
        pag = pag.replace('Newsletter', 'Newsletter') if False else pag
        (DIST / arq).write_text(pag, encoding='utf-8')
        (DIST / f'capa-{a["slug"]}.svg').write_text(capa(a), encoding='utf-8')
        (DIST / f'capa-{a["slug"]}-hero.svg').write_text(capa(a, hero=True), encoding='utf-8')
        gerados.add(arq)
    for velho in list(DIST.glob('artigo-*.html')) + list(DIST.glob('capa-*.svg')):
        if velho.name.startswith('artigo-') and velho.name not in gerados: velho.unlink()
        if velho.name.startswith('capa-') and not velho.name.startswith('capa-usucapiao-quando-cabe') and f'artigo-{velho.stem[5:].removesuffix("-hero")}.html' not in gerados: velho.unlink()
    def fixo(x, h, extra=''):
        return (f'<a class="pub-row{extra}" href="{x["arq"]}"' + (f' data-category="{x["cat"]}"' if extra else '') + '>\n'
                f'<figure><img class="art-thumb" src="{x["capa"]}" alt="" width="1200" height="630" loading="lazy" decoding="async"></figure>\n'
                f'<div>\n<span class="publication-meta">{x["meta"].replace(" · ", " <i aria-hidden=\"true\">·</i> ")}</span>\n'
                f'<{h}>{html.escape(x["titulo"])}</{h}>\n</div>\n<span class="pub-row-arrow" aria-hidden="true">→</span>\n</a>\n')
    # ordem única por data (mais novo primeiro); na mesma data, o artigo da lista vem antes do fixo
    todos = sorted([(f['data'], 0, i, f) for i, f in enumerate(FIXOS)] + [(a['data_publicacao'], 1, -i, a) for i, a in enumerate(items)],
                   key=lambda t: t[:3], reverse=True)
    todos = [(t[1] == 0, t[3]) for t in todos]
    linhas = ''
    for e_fixo, a in todos:
        if e_fixo:
            linhas += fixo(a, 'h2', ' lst-row'); continue
        cat = a['area'].lower()
        linhas += (f'<a class="pub-row lst-row" href="artigo-{a["slug"]}.html" data-category="{html.escape(cat)}">\n'
                   f'<figure><img class="art-thumb" src="capa-{a["slug"]}-hero.svg" alt="" width="1200" height="630" loading="lazy" decoding="async"></figure>\n'
                   f'<div>\n<span class="publication-meta">{html.escape(a["area"].upper())} <i aria-hidden="true">·</i> {html.escape(FORMATOS[a["formato"]])}</span>\n'
                   f'<h2>{html.escape(a["titulo"])}</h2>\n</div>\n<span class="pub-row-arrow" aria-hidden="true">→</span>\n</a>\n')
    trocar(DIST / 'artigos.html', '<!-- ARTIGOS:START -->', '<!-- ARTIGOS:END -->', linhas)
    areas = sorted({a['area'] for a in items} | {'Condomínio'})
    botoes = '<button data-filter="all" aria-pressed="true" class="active">Todos</button>\n' + ''.join(
        f'<button data-filter="{html.escape(x.lower())}" aria-pressed="false">{html.escape(x)}</button>\n' for x in areas)
    trocar(DIST / 'artigos.html', '<!-- FILTROS:START -->', '<!-- FILTROS:END -->', botoes)
    u = items[0]

    def lane(n_itens):
        h = '<div class="pub-rows" tabindex="0" role="region" aria-label="Lista rolável">\n'
        for e_fixo, x in todos[:n_itens + len(FIXOS)]:
            if e_fixo:
                h += fixo(x, 'h4'); continue
            h += (f'<a class="pub-row" href="artigo-{x["slug"]}.html">\n'
                  f'<figure><img class="art-thumb" src="capa-{x["slug"]}-hero.svg" alt="" width="1200" height="630" loading="lazy" decoding="async"></figure>\n'
                  f'<div>\n<span class="publication-meta">{html.escape(FORMATOS[x["formato"]])} <i aria-hidden="true">·</i> {html.escape(x["area"].upper())}</span>\n'
                  f'<h4>{html.escape(x["titulo"])}</h4>\n</div>\n<span class="pub-row-arrow" aria-hidden="true">→</span>\n</a>\n')
        return h + '</div>\n'
    trocar(DIST / 'index.html', '<!-- ARTIGO-DESTAQUE:START -->', '<!-- ARTIGO-DESTAQUE:END -->', lane(10))
    trocar(DIST / 'publicacoes.html', '<!-- ARTIGO-DESTAQUE:START -->', '<!-- ARTIGO-DESTAQUE:END -->', lane(12))
    convite = (f'<p class="eyebrow">LEITURA COM CONTEXTO</p>\n<h2>{html.escape(u["titulo"])}</h2>\n<p>{html.escape(u["subtitulo"])}</p>\n'
               f'<a class="inline-link" href="artigo-{u["slug"]}.html">Leia o artigo <span>↗</span>\n</a>\n')
    trocar(DIST / 'noticias.html', '<!-- CONVITE:START -->', '<!-- CONVITE:END -->', convite)
    ver = {'analise': 'Ler análise', 'explicativo': 'Ler explicação', 'debate': 'Ler debate', 'caso': 'Ler caso', 'roteiro': 'Ler roteiro', 'guia': 'Ler guia'}
    feed = ''
    for x in items[:2]:
        minutos = max(1, round(palavras(x) / 200))
        feed += (f'<li><a href="artigo-{x["slug"]}.html" data-ler="{ver[x["formato"]]}"><span class="nl-feed-meta">{html.escape(FORMATOS[x["formato"]])} · {html.escape(x["area"].upper())} · {minutos} MIN</span>'
                 f'<strong>{html.escape(x["titulo"])}</strong></a></li>\n')
    trocar(DIST / 'newsletter.html', '<!-- NLART:START -->', '<!-- NLART:END -->', f'<ul class="nl-feed">\n{feed}</ul>\n')
    mapa = DIST / 'sitemap.xml'
    t = re.sub(r'[ \t]*<url><loc>' + re.escape(ORIGIN) + r'/artigo-[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>\n', '', mapa.read_text(encoding='utf-8'))
    datas = {f'artigo-{x["slug"]}.html': x.get('data_atualizacao', x['data_publicacao']) for x in items}
    datas.update({x['arq']: x.get('atualizado', x['data']) for x in FIXOS})
    t = t.replace('</urlset>', ''.join(f'  <url><loc>{ORIGIN}/{x}</loc>' + (f'<lastmod>{datas[x]}</lastmod>' if x in datas else '') + '</url>\n' for x in sorted(gerados)) + '</urlset>')
    longos = [x['slug'] for x in items if len(geo.titulo_busca(x)) > 55]
    if longos: print('Aviso: crie "titulo_seo" (até 50 caracteres) para: ' + ', '.join(longos))
    mapa.write_text(t, encoding='utf-8')
    geo.llms()
    print(f'{len(items)} artigos; {len(gerados)} páginas geradas.')


if __name__ == '__main__':
    main()
