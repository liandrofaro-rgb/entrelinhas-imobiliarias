#!/usr/bin/env python3
"""Coleta dados do Google Search Console e do Bing Webmaster Tools e grava em content/geo/buscadores.json.

Roda no GitHub Actions (.github/workflows/buscadores.yml), que tem acesso livre às APIs.
As rotinas do Claude leem o JSON gerado; elas não precisam de acesso às APIs.

Variáveis de ambiente (segredos do repositório no GitHub):
  GSC_SERVICE_ACCOUNT_JSON  conteúdo do arquivo JSON da conta de serviço do Google Cloud
  GSC_SITE                  propriedade no Search Console: "sc-domain:liandrofaro.adv.br" ou "https://liandrofaro.adv.br/"
  BING_WEBMASTER_KEY        chave de API do Bing Webmaster Tools (Configurações > Acesso à API)

Sem um dos segredos, a parte correspondente fica registrada como "não configurado" e o resto segue.
"""
import json, os, re, sys, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAIDA = ROOT / 'content' / 'geo' / 'buscadores.json'
SITEMAP = ROOT / 'dist' / 'sitemap.xml'
ORIGEM = 'https://liandrofaro.adv.br'
DIAS = 28


def periodo():
    fim = date.today() - timedelta(days=3)  # o Search Console fecha os dados com ~2 dias de atraso
    return (fim - timedelta(days=DIAS - 1)).isoformat(), fim.isoformat()


def urls_para_inspecionar():
    """Páginas permanentes (artigos, áreas, pilares, home) e as 20 notícias mais recentes do sitemap."""
    itens = []
    for u in ET.parse(SITEMAP).getroot():
        loc = u.find('{*}loc').text
        mod = (u.find('{*}lastmod').text if u.find('{*}lastmod') is not None else '')
        itens.append((loc, mod))
    fixas = [l for l, _ in itens if '/noticia-' not in l]
    noticias = sorted([x for x in itens if '/noticia-' in x[0]], key=lambda x: x[1], reverse=True)[:20]
    recentes = [l for l, _ in noticias]
    do_cluster = [l for l, _ in itens if '/noticia-' in l and no_cluster('usucapiao', l) and l not in recentes]  # notícias do tema, todas
    return fixas + recentes + do_cluster


# Clusters de assunto (mapa de autoridade). Cada um junta as páginas do tema para medir o assunto inteiro, não a peça.
CLUSTERS = {
    'usucapiao': {'trechos': ['usucap'], 'paginas': ['advogado-usucapiao-belem.html', 'artigo-documentos-e-provas-para-usucapiao.html',
                  'artigo-moro-ha-40-anos-no-imovel-tenho-algum-direito.html', 'artigo-legitimacao-fundiaria-x-usucapiao.html',
                  'artigo-contrato-de-gaveta-vale-mas-nao-faz-dono.html', 'noticia-recibo-compra-venda-justo-titulo.html']},
    'terreno_belem': {'trechos': ['marinha', 'codem', 'legua', 'laudemio', 'spu', 'aforamento', 'foreiro'],
                      'paginas': ['advogado-terreno-de-marinha-belem.html', 'advogado-codem-aforamento-belem.html']},
    'heranca': {'trechos': ['inventario', 'heranca', 'herdeiro', 'itcmd', 'itcd', 'colacao', 'doacao'],
                'paginas': ['advogado-inventario-belem.html', 'advogado-planejamento-patrimonial-belem.html',
                            'artigo-cohab-quitacao-morte-mutuario.html']},
    'compra_venda': {'trechos': ['matricula', 'escritura', 'gaveta', 'adjudicacao', 'itbi', 'habite'],
                     'paginas': ['advogado-contratos-imobiliarios-belem.html', 'artigo-comprar-imovel-divida-do-antigo-dono-risco-certidoes.html',
                                 'artigo-vender-imovel-2027-pessoa-fisica-paga-ibs-cbs.html']},
    'aluguel_condominio': {'trechos': ['aluguel', 'locacao', 'despejo', 'inquilino', 'condominio', 'airbnb'],
                           'paginas': ['advogado-condominio-locacao-belem.html']},
}


def _sem_acento(t):
    import unicodedata
    return ''.join(ch for ch in unicodedata.normalize('NFD', (t or '').lower()) if unicodedata.category(ch) != 'Mn')


def no_cluster(nome, url):
    c = CLUSTERS[nome]
    return any(t in url for t in c['trechos']) or url.rsplit('/', 1)[-1] in c['paginas']


def resumo_clusters(g):
    out = {}
    for nome, c in CLUSTERS.items():
        pags = [p for p in g.get('paginas', []) if no_cluster(nome, p.get('page', ''))]
        cons = [q for q in g.get('consultas', []) if any(t in _sem_acento(q.get('query')) for t in c['trechos'])]
        insp = g.get('inspecao', {})
        nao = [x['url'] for x in insp.get('nao_indexadas', []) if no_cluster(nome, x['url'])]
        sim = [u for u in insp.get('indexadas_urls', []) if no_cluster(nome, u)]
        out[nome] = {'impressoes': sum(p['impressoes'] for p in pags), 'cliques': sum(p['cliques'] for p in pags),
                     'paginas_com_impressao': len(pags), 'consultas': cons[:20],
                     'indexadas': len(sim), 'nao_indexadas': nao}
    return out


# ---------------- Google Search Console ----------------

def google():
    cred_json, site = os.environ.get('GSC_SERVICE_ACCOUNT_JSON'), os.environ.get('GSC_SITE')
    if not cred_json or not site:
        return {'status': 'não configurado', 'falta': [n for n, v in (('GSC_SERVICE_ACCOUNT_JSON', cred_json), ('GSC_SITE', site)) if not v]}
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    cred = service_account.Credentials.from_service_account_info(
        json.loads(cred_json), scopes=['https://www.googleapis.com/auth/webmasters.readonly'])
    s = AuthorizedSession(cred)
    base = 'https://www.googleapis.com/webmasters/v3/sites/' + urllib.parse.quote(site, safe='')
    ini, fim = periodo()
    out = {'status': 'ok', 'site': site, 'periodo': {'inicio': ini, 'fim': fim}}

    def consulta(dimensoes, limite):
        r = s.post(base + '/searchAnalytics/query', json={'startDate': ini, 'endDate': fim, 'dimensions': dimensoes, 'rowLimit': limite})
        r.raise_for_status()
        return [{**({d: k for d, k in zip(dimensoes, row.get('keys', []))}), 'cliques': row['clicks'], 'impressoes': row['impressions'],
                 'ctr': round(row['ctr'], 4), 'posicao': round(row['position'], 1)} for row in r.json().get('rows', [])]

    try:
        tot = consulta([], 1)
        out['totais'] = tot[0] if tot else {'cliques': 0, 'impressoes': 0, 'ctr': 0, 'posicao': None}
        out['consultas'] = consulta(['query'], 100)
        out['paginas'] = consulta(['page'], 100)
        out['por_dia'] = consulta(['date'], 100)
    except Exception as e:
        out['status'] = 'erro'; out['erro_desempenho'] = str(e)[:300]

    try:
        r = s.get(base + '/sitemaps'); r.raise_for_status()
        out['sitemaps'] = [{'endereco': x.get('path'), 'ultimo_envio': x.get('lastSubmitted'), 'ultima_leitura': x.get('lastDownloaded'),
                            'erros': x.get('errors'), 'avisos': x.get('warnings'),
                            'enviados': sum(int(c.get('submitted', 0)) for c in x.get('contents', []))} for x in r.json().get('sitemap', [])]
    except Exception as e:
        out['erro_sitemaps'] = str(e)[:300]

    inspec, nao, erros = 0, [], 0
    indexadas, indexadas_urls = 0, []
    for url in urls_para_inspecionar():
        try:
            r = s.post('https://searchconsole.googleapis.com/v1/urlInspection/index:inspect',
                       json={'inspectionUrl': url, 'siteUrl': site, 'languageCode': 'pt-BR'})
            r.raise_for_status()
            idx = r.json().get('inspectionResult', {}).get('indexStatusResult', {})
            inspec += 1
            if idx.get('verdict') == 'PASS': indexadas += 1; indexadas_urls.append(url)
            else: nao.append({'url': url, 'situacao': idx.get('coverageState'), 'ultima_visita': idx.get('lastCrawlTime')})
        except Exception as e:
            erros += 1
            if erros == 1: out['erro_inspecao'] = str(e)[:300]
            if erros >= 5: break
    out['inspecao'] = {'verificadas': inspec, 'indexadas': indexadas, 'nao_indexadas': nao, 'indexadas_urls': indexadas_urls}
    out['clusters'] = resumo_clusters(out)
    return out


# ---------------- Bing Webmaster Tools ----------------

def _data_bing(v):
    m = re.search(r'/Date\((\d+)', str(v or ''))
    return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc).date().isoformat() if m else v


def bing():
    chave = os.environ.get('BING_WEBMASTER_KEY')
    if not chave:
        return {'status': 'não configurado', 'falta': ['BING_WEBMASTER_KEY']}
    site = ORIGEM + '/'

    def api(metodo):
        q = urllib.parse.urlencode({'siteUrl': site, 'apikey': chave})
        with urllib.request.urlopen(f'https://ssl.bing.com/webmaster/api.svc/json/{metodo}?{q}', timeout=60) as r:
            return json.loads(r.read().decode()).get('d')

    out = {'status': 'ok', 'site': site}
    limite = (date.today() - timedelta(days=DIAS)).isoformat()
    try:
        trafego = [{'data': _data_bing(x.get('Date')), 'cliques': x.get('Clicks'), 'impressoes': x.get('Impressions')} for x in api('GetRankAndTrafficStats') or []]
        trafego = [x for x in trafego if (x['data'] or '') >= limite]
        out['por_dia'] = trafego
        out['totais'] = {'cliques': sum(x['cliques'] or 0 for x in trafego), 'impressoes': sum(x['impressoes'] or 0 for x in trafego), 'periodo_dias': DIAS}
    except Exception as e:
        out['status'] = 'erro'; out['erro_trafego'] = str(e)[:300]
    try:
        consultas = {}
        for x in api('GetQueryStats') or []:
            if (_data_bing(x.get('Date')) or '') < limite: continue
            c = consultas.setdefault(x.get('Query'), {'consulta': x.get('Query'), 'cliques': 0, 'impressoes': 0, 'posicao_media': x.get('AvgImpressionPosition')})
            c['cliques'] += x.get('Clicks') or 0; c['impressoes'] += x.get('Impressions') or 0
        out['consultas'] = sorted(consultas.values(), key=lambda c: -c['impressoes'])[:100]
    except Exception as e:
        out['erro_consultas'] = str(e)[:300]
    try:
        rast = api('GetCrawlStats') or []
        if rast:
            u = rast[-1]
            out['rastreamento'] = {'data': _data_bing(u.get('Date')), 'no_indice': u.get('InIndex'), 'paginas_rastreadas': u.get('CrawledPages'),
                                   'erros_rastreamento': u.get('CrawlErrors'), 'bloqueadas_robots': u.get('BlockedByRobotsTxt')}
    except Exception as e:
        out['erro_rastreamento'] = str(e)[:300]
    return out


def main():
    dados = {'atualizado_em': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'google': google(), 'bing': bing()}
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    g, b = dados['google'], dados['bing']
    print('Google:', g['status'], g.get('totais', ''), '| inspeção:', g.get('inspecao', {}).get('indexadas'), 'de', g.get('inspecao', {}).get('verificadas'))
    print('Bing:', b['status'], b.get('totais', ''), b.get('rastreamento', ''))
    if 'erro' in (g['status'], b['status']): sys.exit(1)


if __name__ == '__main__':
    main()
