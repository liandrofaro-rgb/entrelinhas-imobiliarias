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

ESCRITORIO = {
    '@type': ['LegalService', 'Attorney'], '@id': ORIGIN + '/#faro', 'name': 'FARO Advocacia', 'alternateName': 'Liandro Faro Advogado',
    'url': ORIGIN + '/', 'image': ORIGIN + '/og-liandro-faro.jpg', 'logo': ORIGIN + '/liandro-faro.png',
    'description': 'Advocacia imobiliária e patrimonial em Belém e no Pará: regularização de imóveis urbanos e rurais, usucapião, '
                   'inventário, divórcio e partilha, contratos imobiliários, condomínio, locação e planejamento patrimonial.',
    'telephone': '+55-91-98452-9721', 'email': 'liandro@faroadvocacia.adv.br',
    'address': {'@type': 'PostalAddress', 'streetAddress': 'Rua Antônio Barreto, 130, Edifício Village Office, sala 907',
                'addressLocality': 'Belém', 'addressRegion': 'PA', 'addressCountry': 'BR'},
    'areaServed': [{'@type': 'City', 'name': 'Belém'}, {'@type': 'City', 'name': 'Ananindeua'},
                   {'@type': 'AdministrativeArea', 'name': 'Região Metropolitana de Belém'}, {'@type': 'State', 'name': 'Pará'}],
    'founder': {'@id': ORIGIN + '/sobre.html#liandro'}, 'employee': {'@id': ORIGIN + '/sobre.html#liandro'},
    'sameAs': ['https://www.instagram.com/liandrofaro/'],
    'contactPoint': {'@type': 'ContactPoint', 'contactType': 'atendimento', 'telephone': '+55-91-98452-9721',
                     'url': 'https://wa.me/5591984529721', 'availableLanguage': 'pt-BR', 'areaServed': 'BR'}}
_areas = ROOT / 'content' / 'areas.json'
if _areas.is_file():
    ESCRITORIO['hasOfferCatalog'] = {'@type': 'OfferCatalog', 'name': 'Áreas de atuação', 'itemListElement': [
        {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': x['titulo_seo'], 'url': f"{ORIGIN}/{x['slug']}.html"}}
        for x in json.loads(_areas.read_text(encoding='utf-8'))]}
AUTOR = {
    '@type': 'Person', '@id': ORIGIN + '/sobre.html#liandro', 'name': 'Liandro Moreira da Cunha Faro',
    'alternateName': ['Liandro Faro', 'Dr. Liandro Faro', 'Prof. Dr. Liandro Faro'], 'jobTitle': 'Advogado imobiliário',
    'identifier': 'OAB/PA 14.611-A', 'url': ORIGIN + '/sobre.html', 'image': ORIGIN + '/liandro-sentado.jpg',
    'description': 'Advogado em Belém (OAB/PA 14.611-A) há quase 20 anos, sócio da FARO Advocacia. '
                   'Atua em advocacia imobiliária e patrimonial, com foco em regularização de imóveis, inventário, divórcio e partilha, '
                   'usucapião, contratos imobiliários e conflitos de posse, com imóveis urbanos e rurais, perante CODEM, ITERPA, INCRA e SPU. Presidiu a Comissão de Direito Agrário da OAB/PA (2022-2024). '
                   'Mestre e doutor em Direito pela UFPA e professor universitário.',
    'sameAs': ['https://www.instagram.com/liandrofaro/', 'https://www.facebook.com/liandrofaro/', 'https://br.linkedin.com/in/liandro-faro-32b138292', 'https://www.escavador.com/sobre/8574977/liandro-moreira-da-cunha-faro', 'http://lattes.cnpq.br/4901845729722660', 'https://busca-cv-lattes.cnpq.br/curriculo/4901845729722660'],
    'subjectOf': {'@type': 'WebPage', 'name': 'Defesa de tese do discente Liandro Moreira da Cunha Faro (PPGD/UFPA)', 'url': 'https://www.ppgd.propesp.ufpa.br/index.php/br/programa/noticias/todas/467-defesa-de-tese-do-discente-liandro-moreira-da-cunha-faro'},
    'worksFor': {'@id': ORIGIN + '/#faro'},
    'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Universidade Federal do Pará', 'sameAs': 'https://www.ufpa.br/'},
    'affiliation': {'@type': 'CollegeOrUniversity', 'name': 'Centro Universitário do Estado do Pará (CESUPA)', 'sameAs': 'https://www.cesupa.br/'},
    'hasCredential': [
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'Doutorado em Direito', 'recognizedBy': {'@type': 'CollegeOrUniversity', 'name': 'Universidade Federal do Pará'}},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'Mestrado em Direito', 'recognizedBy': {'@type': 'CollegeOrUniversity', 'name': 'Universidade Federal do Pará'}},
        {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'Inscrição na OAB/PA 14.611-A', 'recognizedBy': {'@type': 'Organization', 'name': 'Ordem dos Advogados do Brasil, Seção Pará'}}],
    'knowsAbout': ['Direito imobiliário', 'Regularização fundiária', 'Terrenos de marinha', 'Aforamento', 'REURB', 'Usucapião',
                   'Adjudicação compulsória', 'Contratos imobiliários', 'Incorporação imobiliária', 'Inventário e herança',
                   'Divórcio e partilha de bens', 'Planejamento patrimonial', 'Condomínio e locação', 'Ações possessórias',
                   'Direito agrário', 'Territórios de comunidades tradicionais'],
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
    t = re.sub(r'\[([^\]]+)\]\((?:https://|/)[^)\s]+\)', r'\1', t)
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
    grafo = [art, migalhas('Artigos', arq, a['titulo']), AUTOR, ESCRITORIO, SITE]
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
    return bloco({'@context': 'https://schema.org', '@graph': [nw, migalhas('Notícias', arq, n['titulo']), AUTOR, ESCRITORIO, SITE]})


def ld_guia(arq, titulo, descricao, data, capa, perguntas=None, atualizado=None):
    art = {'@type': 'Article', '@id': f'{ORIGIN}/{arq}#artigo', 'headline': titulo[:110], 'description': descricao,
           'inLanguage': 'pt-BR', 'datePublished': data, 'dateModified': atualizado or data, 'author': {'@id': AUTOR['@id']},
           'publisher': {'@id': AUTOR['@id']}, 'isPartOf': {'@id': SITE['@id']}, 'mainEntityOfPage': f'{ORIGIN}/{arq}',
           'image': f'{ORIGIN}/{capa}', 'genre': 'Guia prático'}
    grafo = [art, migalhas('Artigos', arq, titulo)] + ([faq(perguntas)] if perguntas else []) + [AUTOR, ESCRITORIO, SITE]
    return bloco({'@context': 'https://schema.org', '@graph': grafo})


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
        '## Sobre o autor', '',
        '- Nome: Liandro Moreira da Cunha Faro (Liandro Faro). Advogado, OAB/PA 14.611-A, sócio da FARO Advocacia, em Belém (PA).',
        '- OAB/PA: presidiu a Comissão de Direito Agrário da OAB/PA na gestão 2022-2024.',
        '- Formação: mestre e doutor em Direito pela Universidade Federal do Pará (UFPA). Professor universitário há 19 anos, de graduação e pós-graduação.',
        '- Ensino e pesquisa: coordena a CIPÓS (Clínica Integrada de Propriedade Intelectual, Tradicionalidade, Territorialidade e Sociobioeconomia) no CESUPA; dirige o Corrente Jurídica OAB, preparatório para o Exame de Ordem; pesquisa direito agrário, territórios de comunidades tradicionais e sociobioeconomia amazônica.',
        '- Atuação: advocacia imobiliária e patrimonial: família e sucessões, usucapião e adjudicação compulsória, contratos e incorporação imobiliária, regularização imobiliária e fundiária (SPU/terrenos de marinha, ITERPA, CODEM, COHAB, REURB), locações e condomínios, conflitos possessórios.',
        '',
        '## Páginas principais', '',
        f'- [Quem sou]({ORIGIN}/sobre.html): atuação, trajetória e formação',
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


def identidade():
    """Dados estruturados de quem é o autor: ProfilePage em sobre.html e Person na home (com hash na CSP)."""
    import base64, hashlib
    sobre = DIST / 'sobre.html'
    pg = sobre.read_text(encoding='utf-8')
    perfil = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'ProfilePage', '@id': ORIGIN + '/sobre.html#perfil', 'url': ORIGIN + '/sobre.html', 'inLanguage': 'pt-BR',
         'name': 'Liandro Faro: advogado e professor em Belém', 'mainEntity': {'@id': AUTOR['@id']}, 'isPartOf': {'@id': SITE['@id']}},
        AUTOR, ESCRITORIO, SITE]}
    novo = trocar_ld(pg, bloco(perfil))
    if novo != pg: sobre.write_text(novo, encoding='utf-8')
    home = DIST / 'index.html'
    h = home.read_text(encoding='utf-8')
    antigo = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    dados = json.dumps({'@context': 'https://schema.org', '@graph': [AUTOR, ESCRITORIO, SITE]}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    if antigo:
        cab = DIST / '_headers'
        hv = cab.read_text(encoding='utf-8')
        dig = lambda s: 'sha256-' + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
        if dig(dados) not in hv:
            hashes = set(re.findall(r"sha256-[A-Za-z0-9+/=]+", hv))
            alvo = dig(antigo.group(1)) if dig(antigo.group(1)) in hv else (hashes.pop() if len(hashes) == 1 else None)
            if alvo:
                cab.write_text(hv.replace(alvo, dig(dados)), encoding='utf-8')
        if antigo.group(1) != dados:
            home.write_text(h[:antigo.start(1)] + dados + h[antigo.end(1):], encoding='utf-8')
