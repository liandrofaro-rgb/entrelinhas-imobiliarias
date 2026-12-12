#!/usr/bin/env python3
"""Avisa os buscadores (IndexNow: Bing, Yandex, Seznam, Naver e parceiros) das páginas novas ou alteradas.

O Bing alimenta a busca do ChatGPT e do Copilot, então o aviso acelera a chegada do conteúdo às IAs.
O Google não usa IndexNow: ele lê o sitemap.xml.

Uso, depois do push e com o site já no ar:
  python3 scripts/indexnow.py                 # páginas de dist/ alteradas no último commit
  python3 scripts/indexnow.py --desde REF     # alteradas desde um commit
  python3 scripts/indexnow.py --todas         # todas as páginas do sitemap (primeiro envio)
  python3 scripts/indexnow.py URL ...         # endereços específicos
"""
import json, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo

HOST = 'liandrofaro.adv.br'


def alteradas(ref):
    saida = subprocess.run(['git', 'diff', '--name-only', ref, 'HEAD', '--', 'dist'], cwd=geo.ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    nomes = [Path(x).name for x in saida if x.endswith('.html') and not Path(x).name.startswith('404')]
    return [geo.ORIGIN + ('/' if n == 'index.html' else '/' + n) for n in nomes]


def todas():
    return [l.text for l in ET.parse(geo.DIST / 'sitemap.xml').findall('.//{*}loc')]


def main():
    args = sys.argv[1:]
    if args[:1] == ['--todas']: urls = todas()
    elif args[:1] == ['--desde']: urls = alteradas(args[1])
    elif args: urls = args
    else: urls = alteradas('HEAD~1')
    urls = sorted(set(urls))
    if not urls:
        print('IndexNow: nenhuma página alterada.'); return
    corpo = json.dumps({'host': HOST, 'key': geo.INDEXNOW_KEY, 'keyLocation': f'{geo.ORIGIN}/{geo.INDEXNOW_KEY}.txt',
                        'urlList': urls[:10000]}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=corpo, method='POST',
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f'IndexNow: {len(urls)} endereços enviados (HTTP {r.status}).')
    except Exception as e:
        print(f'IndexNow: falha no envio ({e}). Não é grave: o sitemap continua valendo.')


if __name__ == '__main__':
    main()
