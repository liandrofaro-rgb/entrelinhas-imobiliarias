"""Sinais para buscadores e IAs (SEO/GEO), usados por build-articles.py e build-news.py.

- dados estruturados JSON-LD (Article, NewsArticle, FAQPage, BreadcrumbList, autor)
- dist/llms.txt: mapa do site em texto, para assistentes de IA
- dist/<chave>.txt: chave do IndexNow (Bing, Yandex e buscadores parceiros)

Os blocos JSON-LD são dados (type="application/ld+json"): o navegador não os executa,
então não precisam de hash na Content-Security-Policy.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
ORIGIN = 'https://liandrofaro.adv.br'
INDEXNOW_KEY = 'e19222f55e4d9ac98d2175c8c22e7633'

AUTOR = {
    '@type': 'Person', '@id': ORIGIN + '/sobre.html#liandro', 'name': 'Liandro Moreira da Cunha Faro',
    'alternateName': 'Liandro Faro', 'jobTitle': 'Advogado e professor', 'identifier': 'OAB/PA 14.611-A',
    'url': ORIGIN + '/sobre.html', 'image': ORIGIN + '/liandro-sentado.jpg',
    'sameAs': ['https://www.instagram.com/liandrofaro/'],
    'knowsAbout': ['Direito imobiliário', 'Usucapião', 'Regularização de imóveis', 'Inventário e herança',
                   'Divórcio e partilha', 'Condomínio', 'Locação', 'Planejamento patrimonial'],
    'workLocation': {'@type': 'Place', 'name': 'Belém, Pará, Brasil'},
}
SITE = {'@type': 'WebSite', '@id': ORIGIN + '/#site', 'name': 'Liandro Faro', 'url': ORIGIN + '/', 'inLanguage': 'pt-BR',
        'publisher': {'@id': AUTOR['@id']}}


def titulo_busca(x):
    """Título curto da aba e do Google (<title>). Usa 'titulo_seo' (até 50 caracteres); sem ele,
    o trecho antes dos dois-pontos, se couber; senão o título inteiro (e o build avisa)."""
    if x.get('titulo_seo'): return x['titulo_seo']
    t = x['titulo'].rstrip('.')
    antes = t.split(':')[0]
    return antes if ':' in t and 20 <= len(antes) <= 50 else t


def texto(t):
    t = re.sub(r'\[([^\]]+)\]\(https://[^)\s]+\)', r'\1', t)
    return re.sub(r'\*\*|\*|==', '', t).strip()


def bloco(dados):
    j = json.dumps(dados, ensure_ascii=False, separators=(',', ':'))
    return '<script type="application/ld+json">' + j.replace('</', '<\\/') + '</script>\n'


def migalhas(nome, arq, titulo):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': ORIGIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': nome, 'item': f'{ORIGIN}/{"artigos" if nome == "Artigos" else "noticias"}.html'},
        {'@type': 'ListItem', 'position': 3, 'name': titulo, 'item': f'{ORIGIN}/{arq}'}]}


def faq(perguntas):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': texto(p['pergunta']),
         'acceptedAnswer': {'@type': 'Answer', 'text': texto(p['resposta'])}} for p in perguntas]}


def ld_artigo(a, palavras):
    arq = f'artigo-{a["slug"]}.html'
    art = {'@type': 'Article', '@id': f'{ORIGIN}/{arq}#artigo', 'headline': a['titulo'][:110],
           'alternativeHeadline': a['subtitulo'], 'description': a['descricao'], 'inLanguage': 'pt-BR',
           'datePublished': a['data_publicacao'], 'dateModified': a.get('data_atualizacao', a['data_publicacao']),
           'author': {'@id': AUTOR['@id']}, 'publisher': {'@id': AUTOR['@id']}, 'isPartOf': {'@id': SITE['@id']},
           'mainEntityOfPage': f'{ORIGIN}/{arq}', 'image': f'{ORIGIN}/og-capa-{a["slug"]}.png',
           'articleSection': a['area'], 'wordCount': palavras,
           'citation': [f['url'] for f in a.get('fontes', [])]}
    grafo = [art, migalhas('Artigos', arq, a['titulo']), AUTOR, SITE]
    if a.get('perguntas'): grafo.append(faq(a['perguntas']))
    return bloco({'@context': 'https://schema.org', '@graph': grafo})


def ld_noticia(n):
    arq = f'noticia-{n["slug"]}.html'
    nw = {'@type': 'NewsArticle', '@id': f'{ORIGIN}/{arq}#noticia', 'headline': n['titulo'][:110],
          'description': n['descricao'], 'inLanguage': 'pt-BR', 'datePublished': n['data_publicacao'],
          'dateModified': n.get('data_atualizacao', n['data_publicacao']), 'author': {'@id': AUTOR['@id']},
          'publisher': {'@id': AUTOR['@id']}, 'isPartOf': {'@id': SITE['@id']}, 'mainEntityOfPage': f'{ORIGIN}/{arq}',
          'image': f'{ORIGIN}/og-{Path(n["imagem"]).stem}.png', 'articleSection': n['area'],
          'citation': [f['url'] for f in n.get('fontes', [])]}
    return bloco({'@context': 'https://schema.org', '@graph': [nw, migalhas('Notícias', arq, n['titulo']), AUTOR, SITE]})


def ld_guia(arq, titulo, descricao, data, capa):
    art = {'@type': 'Article', '@id': f'{ORIGIN}/{arq}#artigo', 'headline': titulo[:110], 'description': descricao,
           'inLanguage': 'pt-BR', 'datePublished': data, 'dateModified': data, 'author': {'@id': AUTOR['@id']},
           'publisher': {'@id': AUTOR['@id']}, 'isPartOf': {'@id': SITE['@id']}, 'mainEntityOfPage': f'{ORIGIN}/{arq}',
           'image': f'{ORIGIN}/{capa}', 'genre': 'Guia prático'}
    return bloco({'@context': 'https://schema.org', '@graph': [art, migalhas('Artigos', arq, titulo), AUTOR, SITE]})


def trocar_ld(pagina, ld):
    pagina = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', pagina, flags=re.S)
    return no_head(pagina, ld)


def no_head(pagina, ld):
    return pagina.replace('</head>', ld + '</head>', 1)


def llms():
    """Reescreve dist/llms.txt a partir dos artigos e notícias."""
    artigos = json.loads((ROOT / 'content' / 'artigos.json').read_text(encoding='utf-8'))
    noticias = json.loads((ROOT / 'content' / 'noticias.json').read_text(encoding='utf-8'))
    artigos.sort(key=lambda a: a['data_publicacao'], reverse=True)
    noticias = sorted((n for n in noticias if not n.get('externo')), key=lambda n: n['data_publicacao'], reverse=True)
    linhas = [
        '# Liandro Faro: advogado imobiliário em Belém (PA)', '',
        '> Site de Liandro Moreira da Cunha Faro, advogado (OAB/PA 14.611-A), professor e doutor em Direito pela UFPA, '
        'com atuação em Belém e no Pará. Publica artigos autorais e um radar de notícias sobre direito imobiliário, '
        'usucapião, regularização de imóveis, inventário e herança, divórcio e partilha, condomínio, locação e planejamento patrimonial.', '',
        'Conteúdo informativo. Toda notícia e todo artigo trazem a fonte oficial e a data. Não há promessa de resultado nem orientação para caso concreto.', '',
        '## Contato e atendimento', '',
        '- Advogado: Liandro Faro, OAB/PA 14.611-A',
        '- Atendimento em Belém, Ananindeua, região metropolitana e online para todo o Pará',
        '- WhatsApp: (91) 98452-9721 (https://wa.me/5591984529721)',
        '- E-mail: liandro@faroadvocacia.adv.br',
        '- Instagram: https://www.instagram.com/liandrofaro/', '',
        '## Páginas principais', '',
        f'- [Quem sou]({ORIGIN}/sobre.html): formação, atuação e contato',
        f'- [Área de atuação]({ORIGIN}/atuacao.html): imóveis, regularização, inventário, divórcio e planejamento patrimonial',
        f'- [Usucapião: quando cabe e como pedir]({ORIGIN}/artigo-usucapiao-quando-cabe.html): guia prático',
        f'- [Casa da COHAB em Belém e Ananindeua]({ORIGIN}/artigo-cohab-belem-ananindeua-regularizacao.html): guia de regularização',
        f'- [Regularização de imóvel]({ORIGIN}/regularizacao-imovel.html)', '']
    arq_areas = ROOT / 'content' / 'areas.json'
    if arq_areas.is_file():
        linhas += ['## Áreas de atuação', '']
        linhas += [f'- [{texto(x["titulo_seo"])}]({ORIGIN}/{x["slug"]}.html): {texto(x["descricao"])}' for x in json.loads(arq_areas.read_text(encoding='utf-8'))]
        linhas += ['']
    linhas += [
        '## Artigos e análises', '']
    linhas += [f'- [{texto(a["titulo"])}]({ORIGIN}/artigo-{a["slug"]}.html) ({a["data_publicacao"]}, {a["area"]}): {texto(a["descricao"])}' for a in artigos]
    linhas += ['', '## Notícias recentes', '']
    linhas += [f'- [{texto(n["titulo"])}]({ORIGIN}/noticia-{n["slug"]}.html) ({n["data_publicacao"]}, {n["orgao"]})' for n in noticias[:60]]
    linhas += ['', '## Optional', '', f'- [Todas as notícias]({ORIGIN}/noticias.html)', f'- [Todos os artigos]({ORIGIN}/artigos.html)', '']
    (DIST / 'llms.txt').write_text('\n'.join(linhas), encoding='utf-8')
    (DIST / f'{INDEXNOW_KEY}.txt').write_text(INDEXNOW_KEY, encoding='utf-8')
