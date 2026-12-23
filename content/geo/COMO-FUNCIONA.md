# Mecanismo de visibilidade (Google e IAs)

Versão própria do que ferramentas como o ClickHunt fazem, rodando dentro deste site.

## As peças
| Etapa | Onde fica | Quem faz |
|---|---|---|
| Contexto do projeto (quem é, público, áreas, regras da OAB, perguntas monitoradas, concorrentes) | `content/geo/projeto.json` | Liandro ajusta; a rotina lê |
| Pauta: perguntas reais de quem pesquisa, ainda sem resposta no site | `content/geo/pauta.json` | rotina semanal |
| Rascunho do artigo, com perguntas frequentes | `content/rascunhos/<slug>.json` | rotina semanal |
| Aprovação | e-mail para liandrofaro@gmail.com; ele responde **APROVO** ou pede ajustes | Liandro |
| Publicação | `python3 scripts/aprovar-artigo.py <slug>` + commit na main (a Cloudflare publica sozinha) | rotina diária |
| Sinais técnicos | JSON-LD (Article, NewsArticle, FAQPage, autor), `dist/llms.txt`, sitemap | gerados por `build-articles.py` e `build-news.py` (`scripts/geo.py`) |
| Aviso de indexação | `.github/workflows/indexnow.yml`: a cada push na main que altera `dist/`, o GitHub espera a Cloudflare publicar e roda `scripts/indexnow.py` (Bing, que alimenta ChatGPT e Copilot). Envio geral: Actions > IndexNow > Run workflow, marcando "todas". As rotinas na nuvem não alcançam o IndexNow, por isso o envio saiu delas | GitHub Actions (automático) |
| Dados reais dos buscadores (impressões, cliques, consultas, páginas indexadas, sitemaps) | `content/geo/buscadores.json`, gerado por `scripts/buscadores.py` no GitHub Actions (`.github/workflows/buscadores.yml`, segundas de madrugada ou Run workflow). Precisa dos segredos `GSC_SERVICE_ACCOUNT_JSON`, `GSC_SITE` e `BING_WEBMASTER_KEY` no GitHub | GitHub Actions (automático) |
| Monitoramento: o site aparece nas perguntas monitoradas? quem aparece no lugar? | `content/geo/visibilidade.json` | rotina semanal |

## Estados da pauta
`sugerida` → `rascunho` (e-mail enviado) → `ajustes` (Liandro pediu mudanças) → `publicado`; ou `recusado`.

## O que ficou de fora de propósito
- Rede de backlinks automáticos entre blogs: o Google trata como esquema de links e pode punir o site.
- Publicação de artigo sem revisão: artigos são assinados pelo Liandro e seguem as regras de publicidade da OAB.

## Título para o Google (`titulo_seo`)
Todo artigo e toda notícia levam, além do `titulo`, um `titulo_seo` de até 50 caracteres: é o que aparece na aba e no resultado do Google (seguido de "| Liandro Faro"). O `titulo` longo continua no topo da página e no compartilhamento. Sem `titulo_seo`, o build usa o trecho antes dos dois-pontos, se couber, e avisa quais itens precisam de um.
