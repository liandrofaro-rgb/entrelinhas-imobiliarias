#!/usr/bin/env python3
"""Rascunhos de artigo: conferir e publicar depois da aprovação do Liandro.

Os rascunhos ficam em content/rascunhos/<slug>.json (fora de dist/, portanto fora do ar).
Cada rascunho é um artigo no formato de content/artigos.json, com perguntas frequentes
obrigatórias e um bloco "_geo" com a pergunta-alvo e o controle da aprovação.

Uso:
  python3 scripts/aprovar-artigo.py --checar SLUG   # valida o rascunho, sem publicar
  python3 scripts/aprovar-artigo.py SLUG            # publica (só depois do APROVO do Liandro)
"""
import importlib.util, json, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RASC = ROOT / 'content' / 'rascunhos'
PAUTA = ROOT / 'content' / 'geo' / 'pauta.json'
spec = importlib.util.spec_from_file_location('build_articles', ROOT / 'scripts' / 'build-articles.py')
ba = importlib.util.module_from_spec(spec); spec.loader.exec_module(ba)


def hoje():
    return (datetime.now(timezone.utc) - timedelta(hours=3)).date().isoformat()  # horário de Belém


def carregar(slug):
    arq = RASC / f'{slug}.json'
    if not arq.is_file(): sys.exit(f'rascunho não encontrado: {arq.relative_to(ROOT)}')
    return arq, json.loads(arq.read_text(encoding='utf-8'))


def checar(r):
    artigos = json.loads((ROOT / 'content' / 'artigos.json').read_text(encoding='utf-8'))
    noticias = json.loads((ROOT / 'content' / 'noticias.json').read_text(encoding='utf-8'))
    a = {k: v for k, v in r.items() if k != '_geo'}
    a.setdefault('data_publicacao', hoje())
    erros = ba.validar(artigos + [a], noticias)
    if a['slug'] in {x['slug'] for x in artigos}: erros.append(f'{a["slug"]}: já existe artigo publicado com esse slug')
    if not a.get('perguntas'): erros.append(f'{a["slug"]}: rascunho precisa de 3 a 6 perguntas frequentes')
    if not r.get('_geo', {}).get('pergunta_alvo'): erros.append(f'{a["slug"]}: falta _geo.pergunta_alvo')
    return a, erros


def main():
    args = sys.argv[1:]
    if not args: sys.exit(__doc__)
    so_checar = args[0] == '--checar'
    slug = args[-1]
    arq, r = carregar(slug)
    a, erros = checar(r)
    if erros: sys.exit('Rascunho com problemas:\n- ' + '\n- '.join(erros))
    print(f'{slug}: rascunho válido ({ba.palavras(a)} palavras, {len(a["perguntas"])} perguntas frequentes).')
    if so_checar: return
    a['data_publicacao'] = hoje()
    artigos = json.loads((ROOT / 'content' / 'artigos.json').read_text(encoding='utf-8'))
    artigos.append(a)
    (ROOT / 'content' / 'artigos.json').write_text(json.dumps(artigos, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if PAUTA.is_file():
        pauta = json.loads(PAUTA.read_text(encoding='utf-8'))
        for p in pauta.get('itens', []):
            if p.get('slug') == slug: p.update(status='publicado', publicado_em=a['data_publicacao'])
        PAUTA.write_text(json.dumps(pauta, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    arq.unlink()
    subprocess.run([sys.executable, str(ROOT / 'scripts' / 'build-articles.py')], check=True)
    og = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'build-og-images.py'), f'capa-{slug}'])
    if og.returncode: print('aviso: imagem de compartilhamento não gerada (sem Chrome?); a página funciona sem ela.')
    subprocess.run([sys.executable, str(ROOT / 'scripts' / 'verify-site.py')], check=True)
    print(f'Publicado: https://liandrofaro.adv.br/artigo-{slug}.html (falta commit e push).')


if __name__ == '__main__':
    main()
