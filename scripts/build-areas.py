#!/usr/bin/env python3
"""Gera as páginas por área (intenção de busca "advogado de X em Belém") a partir de content/areas.json.

Uso: python3 scripts/build-areas.py
Escreve: dist/<slug>.html, o bloco de links em dist/atuacao.html, as entradas no sitemap e o llms.txt.
Layout: cabeçalho e rodapé do site (content/artigo-template.html) com os blocos da landing (landing.css).
Dados estruturados: Service + FAQPage + BreadcrumbList + autor.
"""
import html, json, re, sys, urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo

ROOT, DIST, ORIGIN = geo.ROOT, geo.DIST, geo.ORIGIN
WA = 'https://wa.me/5591984529721?text='
AREAS_ATENDIDAS = ['Belém', 'Ananindeua', 'Marituba', 'Benevides', 'Santa Bárbara do Pará', 'Castanhal', 'Pará']


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return t


def plain(t):
    return re.sub(r'<[^>]+>', '', re.sub(r'\*\*', '', t))


def validar(areas):
    erros, vistos = [], set()
    for a in areas:
        s = a.get('slug', '?')
        if s in vistos: erros.append(f'{s}: slug repetido')
        vistos.add(s)
        for c in ('slug', 'area', 'titulo_seo', 'descricao', 'kicker', 'h1', 'lead', 'wa', 'situacoes', 'entenda', 'passos', 'documentos', 'perguntas', 'base_legal'):
            if not a.get(c): erros.append(f'{s}: falta {c}')
        if len(a.get('titulo_seo', '')) > 70: erros.append(f'{s}: titulo_seo acima de 70 caracteres')
        if not 110 <= len(a.get('descricao', '')) <= 170: erros.append(f'{s}: descricao deve ter de 110 a 170 caracteres ({len(a.get("descricao", ""))})')
        if not 3 <= len(a.get('perguntas', [])) <= 6: erros.append(f'{s}: de 3 a 6 perguntas')
        for p in a.get('perguntas', []):
            if not p['pergunta'].endswith('?'): erros.append(f'{s}: pergunta sem "?": {p["pergunta"]}')
        for _, url in a.get('pilares', []):
            if not (DIST / url).is_file(): erros.append(f'{s}: página pilar inexistente {url}')
        for _, url in a.get('leia_fixos', []):
            if not (DIST / url).is_file(): erros.append(f'{s}: leia_fixos inexistente {url}')
    return erros


def leia_tambem(a, artigos, noticias):
    """Lista do bloco "Leia também": pilares, depois os itens fixos (leia_fixos) e, nas vagas que sobrarem,
    as recomendações automáticas por palavra-chave. leia_excluir tira um endereço só da lista automática desta área.
    O tamanho do bloco é o da regra automática (pilares + até 4 artigos + até 4 notícias), salvo se leia_total o fixar."""
    pilares = [(t, u) for t, u in a.get('pilares', [])]
    fixos = [(t, u) for t, u in a.get('leia_fixos', [])]
    excluir = set(a.get('leia_excluir', []))
    chaves = [k.lower() for k in a.get('palavras', [])]
    bate = lambda *txt: any(k in ' '.join(txt).lower() for k in chaves)
    pil = {u for _, u in pilares}
    cand_a = [(x['titulo'], f'artigo-{x["slug"]}.html') for x in artigos if f'artigo-{x["slug"]}.html' not in pil and bate(x['titulo'], x['area'])]
    cand_n = [(x['titulo'], f'noticia-{x["slug"]}.html') for x in noticias if not x.get('externo') and bate(x['titulo'], x['area'])]
    vagas = len(cand_a[:4]) + len(cand_n[:4])
    links, vistos = list(pilares), set(pil)
    for t, u in fixos:
        if u not in vistos: links.append((t, u)); vistos.add(u)
    livres = lambda c: [(t, u) for t, u in c if u not in vistos and u not in excluir][:4]
    links += livres(cand_a) + livres(cand_n)
    return links[:a.get('leia_total', len(pilares) + max(vagas, len(fixos)))]


def ld(a, arq):
    servico = {'@type': 'Service', '@id': f'{ORIGIN}/{arq}#servico', 'name': plain(a['titulo_seo']), 'serviceType': a['area'],
               'description': a['descricao'], 'provider': {'@id': geo.AUTOR['@id']}, 'url': f'{ORIGIN}/{arq}',
               'areaServed': [{'@type': 'City' if x != 'Pará' else 'State', 'name': x} for x in AREAS_ATENDIDAS]}
    trilha = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': ORIGIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Área de atuação', 'item': ORIGIN + '/atuacao.html'},
        {'@type': 'ListItem', 'position': 3, 'name': a['area'], 'item': f'{ORIGIN}/{arq}'}]}
    return geo.bloco({'@context': 'https://schema.org', '@graph': [servico, geo.faq(a['perguntas']), trilha, geo.AUTOR, geo.ESCRITORIO, geo.SITE]})


def botao(a, onde, classe='sb-btn', texto='Enviar meu caso pelo WhatsApp'):
    return f'<a class="{classe}" data-wa="{onde}" href="{WA}{urllib.parse.quote(a["wa"])}" target="_blank" rel="noopener">{texto}</a>'


def main_html(a, artigos, noticias):
    sit = ''.join(f'<li>{inline(x)}</li>\n' for x in a['situacoes'])
    ent = ''.join(f'<p>{inline(x)}</p>\n' for x in a['entenda'])
    pas = ''.join(f'<li><span class="sb-num">{i}</span><div><h3>{html.escape(p["t"])}</h3><p>{inline(p["p"])}</p></div></li>\n' for i, p in enumerate(a['passos'], 1))
    doc = ''.join(f'<li>{inline(x)}</li>\n' for x in a['documentos'])
    faq = ''.join(f'<details>\n<summary>{html.escape(p["pergunta"])}</summary>\n<p>{inline(p["resposta"])}</p>\n</details>\n' for p in a['perguntas'])
    links = leia_tambem(a, artigos, noticias)
    leia = ''
    if links:
        leia = ('<section class="sb-section" aria-labelledby="leia">\n<div class="sb-wrap sb-split">\n<h2 id="leia">Leia também</h2>\n<ul class="sb-checks">\n'
                + ''.join(f'<li><a class="sb-text-link" href="{u}">{html.escape(plain(t))}</a></li>\n' for t, u in links) + '</ul>\n</div>\n</section>\n\n')
    base = '; '.join(a['base_legal'])
    return f'''<section class="sb-hero sb-hero-area">
<div class="sb-wrap sb-hero-grid">
<div class="sb-hero-copy">
<p class="sb-kicker">{html.escape(a["kicker"])}</p>
<h1>{a["h1"]}</h1>
<p class="sb-lead">{inline(a["lead"])}</p>
{botao(a, "topo")}
<p class="sb-note">Atendimento em Belém, na região metropolitana e online.</p>
</div>
<figure class="sb-photo">
<img src="liandro-sentado.jpg" alt="Liandro Faro, advogado em Belém" width="1280" height="1920" fetchpriority="high">
</figure>
</div>
</section>

<div class="sb-strip">
<ul class="sb-wrap">
<li><strong>OAB/PA 14.611-A</strong></li>
<li>Quase 20 anos de advocacia</li>
<li>Doutor em Direito</li>
<li>Atendimento em Belém e online</li>
</ul>
</div>

<section class="sb-section" aria-labelledby="situacoes">
<div class="sb-wrap sb-split">
<h2 id="situacoes">Isso acontece com você?</h2>
<ul class="sb-checks">
{sit}</ul>
</div>
</section>

<section class="sb-section sb-tint" aria-labelledby="entenda">
<div class="sb-wrap sb-split">
<h2 id="entenda">{html.escape(a["entenda_titulo"])}</h2>
{ent}<p class="sb-fact">{inline(a["fato"])}</p>
</div>
</section>

<section class="sb-section" aria-labelledby="ajuda">
<div class="sb-wrap sb-split">
<h2 id="ajuda">Como eu ajudo</h2>
<ol class="sb-steps">
{pas}</ol>
</div>
</section>

<section class="sb-section sb-sand" aria-labelledby="documentos">
<div class="sb-wrap sb-split">
<h2 id="documentos">O que separar para a primeira conversa</h2>
<ul class="sb-checks">
{doc}</ul>
<p class="sb-after">Não tem tudo? Comece com o que tiver. {botao(a, "documentos", "sb-inline-wa", "Conte o seu caso pelo WhatsApp.")}</p>
</div>
</section>

<section class="sb-section sb-tint" aria-labelledby="duvidas">
<div class="sb-wrap sb-split">
<h2 id="duvidas">Dúvidas comuns</h2>
<div class="sb-faq">
{faq}</div>
<p class="sb-note">Base legal: {html.escape(base)}.</p>
</div>
</section>

{leia}<section class="sb-section" aria-labelledby="quem">
<div class="sb-wrap sb-split">
<h2 id="quem">Quem vai cuidar do seu caso</h2>
<p class="sb-about"><strong>Liandro Faro</strong>, advogado em Belém, OAB/PA 14.611-A, sócio da FARO Advocacia. Quase 20 anos de advocacia em questões imobiliárias, fundiárias, patrimoniais e sucessórias. Doutor em Direito e professor universitário.</p>
<a class="sb-text-link" href="sobre.html">Conhecer minha trajetória</a>
</div>
</section>

<section class="sb-section sb-close" aria-labelledby="fechamento">
<div class="sb-wrap sb-split">
<h2 id="fechamento">Vamos conversar sobre o seu caso.</h2>
<p class="sb-lead">Conteúdo informativo. Prazos, custos e caminhos dependem da análise dos documentos de cada situação.</p>
{botao(a, "fechamento")}
</div>
</section>
'''


def pagina(a, modelo, artigos, noticias):
    arq = f'{a["slug"]}.html'
    p = (modelo.replace('{{MAIN}}', main_html(a, artigos, noticias)).replace('{{TITULO}}', html.escape(a['titulo_seo']))
         .replace('{{DESCRICAO}}', html.escape(a['descricao'])).replace('{{ARQUIVO}}', arq)
         .replace('{{IMAGEM_OG}}', 'liandro-sentado.jpg').replace('{{DESCRICAO_OG}}', html.escape(a['descricao'])))
    p = p.replace('<link rel="stylesheet" href="cartilha.css">', '<link rel="stylesheet" href="cartilha.css">\n<link rel="stylesheet" href="landing.css">\n<script src="landing.js"></script>')
    p = p.replace('<body>', '<body class="sb-page">', 1)
    p = p.replace('<a href="publicacoes.html" aria-current="page">', '<a href="publicacoes.html">')
    p = p.replace('<a href="atuacao.html">Área de atuação</a>', '<a href="atuacao.html" aria-current="page">Área de atuação</a>', 1)
    p = p.replace('</body>', f'<div class="sb-sticky">\n{botao(a, "barra-movel")}\n</div>\n</body>', 1)
    return arq, geo.no_head(p, ld(a, arq))


def trocar(arquivo, ini, fim, novo, ancora):
    t = arquivo.read_text(encoding='utf-8')
    if ini not in t:
        if ancora not in t: sys.exit(f'âncora não encontrada em {arquivo.name}')
        t = t.replace(ancora, ini + '\n' + fim + '\n' + ancora, 1)
    t = re.sub(re.escape(ini) + r'.*?' + re.escape(fim), lambda _: ini + '\n' + novo + fim, t, flags=re.S)
    arquivo.write_text(t, encoding='utf-8')


def atuacao(cfg):
    """Reescreve o miolo de dist/atuacao.html com os grupos de content/atuacao.json."""
    arq = DIST / 'atuacao.html'
    t = arq.read_text(encoding='utf-8')
    ini, fim = '<!-- ATUACAO:START -->', '<!-- ATUACAO:END -->'
    if ini not in t:
        t = re.sub(r'<div class="page-head wrap">.*?(?=<p class="practice-note wrap">)', lambda _: ini + '\n' + fim + '\n\n', t, count=1, flags=re.S)
        if ini not in t: sys.exit('atuacao.html: estrutura não reconhecida')
    g = cfg['grupos']
    jump = ''.join(f'<a href="#{x["id"]}">{html.escape(re.sub("<br>", " ", x["titulo"]))}</a>\n' for x in g)
    blocos = ''
    for n, x in enumerate(g, 1):
        itens = ''
        for texto, link, ancora in x['itens']:
            idattr = f' id="{ancora}"' if ancora else ''
            itens += f'<li{idattr}><a href="{link}">{html.escape(texto)}</a></li>\n'
        blocos += (f'<section class="practice-block" id="{x["id"]}" data-reveal>\n<span class="practice-block-number">{n:02d}</span>\n'
                   f'<div class="practice-block-copy">\n<h2>{x["titulo"]}</h2>\n<p>{html.escape(x["texto"])}</p>\n</div>\n'
                   f'<ul class="practice-topics">\n{itens}</ul>\n</section>\n\n')
    novo = (f'<div class="page-head wrap">\n<p class="eyebrow">ÁREAS DE ATUAÇÃO</p>\n<h1>{html.escape(cfg["titulo"])}</h1>\n'
            '<p>Questões imobiliárias, fundiárias, familiares e sucessórias analisadas a partir dos documentos, do patrimônio e das relações envolvidas.</p>\n</div>\n\n'
            f'<nav class="practice-jump wrap" aria-label="Áreas desta página">\n{jump}</nav>\n\n<div class="practice-details wrap">\n{blocos}</div>\n\n')
    t = re.sub(re.escape(ini) + r'.*?' + re.escape(fim), lambda _: ini + '\n' + novo + fim, t, flags=re.S)
    arq.write_text(t, encoding='utf-8')


def main():
    areas = json.loads((ROOT / 'content' / 'areas.json').read_text(encoding='utf-8'))
    erros = validar(areas)
    if erros: sys.exit('Erros nas páginas por área:\n- ' + '\n- '.join(erros))
    artigos = sorted(json.loads((ROOT / 'content' / 'artigos.json').read_text(encoding='utf-8')), key=lambda x: x['data_publicacao'], reverse=True)
    noticias = sorted(json.loads((ROOT / 'content' / 'noticias.json').read_text(encoding='utf-8')), key=lambda x: x['data_publicacao'], reverse=True)
    modelo = (ROOT / 'content' / 'artigo-template.html').read_text(encoding='utf-8')
    gerados = set()
    for a in areas:
        arq, pg = pagina(a, modelo, artigos, noticias)
        (DIST / arq).write_text(pg, encoding='utf-8')
        gerados.add(arq)
    for velho in DIST.glob('advogado-*.html'):
        if velho.name not in gerados: velho.unlink()
    atuacao(json.loads((ROOT / 'content' / 'atuacao.json').read_text(encoding='utf-8')))
    mapa = DIST / 'sitemap.xml'
    t = re.sub(r'[ \t]*<url><loc>' + re.escape(ORIGIN) + r'/advogado-[^<]*</loc></url>\n', '', mapa.read_text(encoding='utf-8'))
    t = t.replace('</urlset>', ''.join(f'  <url><loc>{ORIGIN}/{x}</loc></url>\n' for x in sorted(gerados)) + '</urlset>')
    mapa.write_text(t, encoding='utf-8')
    geo.llms()
    geo.identidade()
    print(f'{len(gerados)} páginas por área geradas.')


if __name__ == '__main__':
    main()
