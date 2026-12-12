# Guia editorial: artigos e análises

Artigos são **autorais** (assinados por Liandro Faro) e **sempre passam pela aprovação dele antes de publicar**. Notícias respondem "o que aconteceu?"; artigos respondem "o que isso significa e o que pensar a respeito?".

## Princípio: artigo defende uma tese
Artigo **não reconta uma notícia**. Parte de uma **tese** (título afirmativo), usa **várias decisões ou fontes como prova**, toma posição de forma firme (na voz impessoal) e mostra a conexão entre os casos. Mínimo de 2 fontes. Se o texto só descreve uma decisão, é notícia, não artigo.

## Tamanho
Padrão de **700 a 1.300 palavras** (3 a 7 minutos de leitura). O "Em resumo" no topo permite a leitura rápida.

## Voz
Clara, para leigo interessado e para quem pesquisa, sem juridiquês, com precisão. **Voz impessoal** (terceira pessoa; nada de "eu"/"minha leitura"). A opinião do artigo aparece em "Nas entrelinhas" e em expressões como "vale notar", "a leitura mais provável", sempre separada do **fato** ("o tribunal decidiu").

## Formatos
`analise` (aprofunda uma decisão), `explicativo` (como funciona um tema), `debate` (tese com contra-argumento), `caso` (caso hipotético, sempre marcado como hipotético), `roteiro` (lista do que conferir).

## Anatomia (texto corrido, como um artigo de verdade)
Sem caixas e sem mini-seções. O artigo é um texto contínuo, com ideias encadeadas por transições:
1. Título afirmativo + subtítulo de uma frase
2. Abertura (2 parágrafos): gancho e tese
3. **3 a 5 seções** com intertítulo, cada uma com **2 ou mais parágrafos** longos (80 a 130 palavras), sem listas
4. Os termos técnicos são explicados **dentro do texto**, na primeira vez que aparecem
5. O contra-argumento entra no desenvolvimento ("a objeção é previsível…") e não em um quadro à parte
6. A última seção é **"Nas entrelinhas"** e deve ser uma **análise crítica**, em prosa: testa a tese contra os melhores argumentos de cada lado (a favor e contra), aponta a dúvida real que a decisão deixa, toma uma posição fundamentada e registra os limites da leitura
7. **Citações literais em destaque** (2 a 4 por artigo): trechos dos votos ou da lei, entre aspas, com autor e processo, em bloco próprio logo depois do parágrafo que os introduz; mais uma frase de tese (a do autor) em destaque no meio do texto. Trechos curtos, copiados exatamente da fonte e conferidos; nunca inventados ou "melhorados".
8. Rodapé discreto: decisões citadas, fontes, notícias relacionadas e base legal

## Estilo de leitura
Parágrafos curtos (uma ideia cada); negrito só em termos-chave; marca-texto (`==assim==`) em ideias centrais, no máximo 3; sem HTML.

## Regras
- **Toda decisão ou norma citada é referenciada no corpo do texto, em prosa**, no ponto em que aparece, sem link: data, órgão e identificação do processo, no formato "Em 30.06.26, o STJ divulgou a decisão unânime da Quarta Turma (REsp 0.000.000, rel. Min. Fulano) que…". Quando a data é de divulgação (e não de julgamento), usar "divulgou". O rodapé traz a lista completa e os links das fontes.
- Toda afirmação sobre decisão ou lei traz fonte e data.
- Nada de promessa de resultado nem conselho para caso concreto (regras de publicidade da OAB).
- Caso hipotético: sempre marcado como hipotético, sem nomes reais.
- Direitos autorais: tudo reescrito; imagens só as geradas no projeto.

## Guia prático (formato `guia`): artigos que respondem dúvidas de busca
Usado para as perguntas que as pessoas fazem no Google sobre as áreas de atuação (pauta em `content/geo/projeto.json`, `sugestoes_google`). O objetivo é **resolver a dúvida por inteiro**, com a identidade visual e o rigor dos demais artigos. Não exige tese nem opinião: o foco é a solução. Base: guias do Google (conteúdo útil, 2026; busca com IA, mai/2026) e do Bing/Copilot (out/2025).

**Tese só quando existe.** Se a pergunta tem uma resposta que contraria o senso comum ("o termo de quitação não é escritura"), o título e o destaque a afirmam. Se a pergunta é prática ("documentos, prazo e custo"), não se inventa tese.

**Anatomia (blocos opcionais entre colchetes):**
1. **Título** com a pergunta nas palavras de quem busca, seguida da resposta curta quando couber: "Casa da COHAB pode ser vendida? Pode, mas o termo de quitação não basta". `titulo_seo` com até 50 caracteres.
2. **Subtítulo** de uma frase e **descrição** coerentes com o título (os três dizem a mesma coisa).
3. **`resposta`**: 2 ou 3 frases que respondem logo, já com o "depende de quê". Aparece no topo, em "Resposta rápida".
4. **`abertura`**: 1 ou 2 parágrafos curtos de contexto. Sem repetir a resposta.
5. **3 a 5 seções** com **intertítulo em forma de pergunta**, tirado das buscas reais. A primeira frase de cada seção responde; o resto explica. Frases que se sustentam sozinhas (podem ser citadas fora do contexto).
6. **Seção "Em Belém e no Pará"** sempre que houver particularidade local (órgão, cartório, imposto, prática). É o diferencial do site: usar a experiência do Liandro e fontes locais.
7. [**Quadro de dados**]: tabela (`|| `), passo a passo (`1. `) ou itens (`- `) **só quando houver dado real**: prazos, documentos, custos, etapas, comparação. Fora disso, prosa.
8. [**Citações literais**]: lei ou decisão, em `> “texto” | autor (processo)`. Só com conferência na fonte original; na dúvida, cita-se apenas a lei.
9. [**Destaque**]: frase-chave em destaque, se houver.
10. [**"Nas entrelinhas"**]: só quando há controvérsia real ou ponto de atenção relevante; no máximo 2 parágrafos. Não é obrigatório.
11. **`perguntas`**: 3 a 6, nas palavras de quem busca (regras abaixo).
12. **`pagina_area`**: link obrigatório para a página da área (`{"arquivo": "advogado-...-belem.html", "rotulo": "...", "texto": "..."}`).
13. Rodapé: fontes, base legal, decisões; `data_atualizacao` quando o texto mudar de fato.

**Regras específicas:**
- Não repetir a página da área: a página descreve o serviço; o artigo aprofunda **uma** dúvida. Conferir a página antes de escrever.
- Números que mudam (alíquotas, custas, prazos, valores) só com fonte oficial e data.
- Sem promessa de resultado e sem orientação para caso concreto (Provimento 205/2021 da OAB). "Quando procurar um advogado" é informativo, sem apelo comercial.
- Tamanho: o necessário para responder por inteiro, sem enchimento (o Google não tem número ideal de palavras). Em geral, 800 a 1.500 palavras.
- Sem repetir palavra-chave artificialmente; usar sinônimos e as variações que as pessoas digitam.
- Links internos com texto descritivo: página da área e 1 ou 2 artigos ou notícias relacionados.
- Capa isométrica exclusiva, como nos demais.

## Perguntas frequentes (busca e IAs)
Todo artigo novo traz o campo `perguntas`: de **3 a 6** pares `{"pergunta": "...?", "resposta": "..."}`, exibidos no fim do texto e enviados ao Google e às IAs como dados estruturados (FAQPage).
- As perguntas usam as palavras de quem pesquisa ("Quanto tempo demora a usucapião em cartório no Pará?"), não juridiquês.
- A resposta tem de 20 a 90 palavras, começa respondendo de forma direta e não promete resultado.
- A primeira pergunta é a **pergunta-alvo** do artigo (a que motivou a pauta, registrada em `_geo.pergunta_alvo` do rascunho).

## Rascunho e aprovação
Artigos novos nascem em `content/rascunhos/<slug>.json` (fora do ar). Só vão para `content/artigos.json` depois do **APROVO** do Liandro, com `python3 scripts/aprovar-artigo.py <slug>`. Detalhes em `content/geo/COMO-FUNCIONA.md`.

## Capa
Cada artigo tem **desenho exclusivo**: uma cena isométrica própria, na mesma identidade (azul-marinho, blocos isométricos e um detalhe dourado que simboliza o tema), criada em `CENAS` no `scripts/build-articles.py`. Se o artigo ainda não tiver cena, o gerador usa uma composição de blocos como alternativa temporária. Título longo? Usar o campo `titulo_capa` (versão curta, até 4 linhas).
Estilo "capa editorial": fundo azul-marinho, blocos isométricos em azul com um bloco dourado como destaque, rótulo do formato e área em dourado e o título em branco. Gerada por `scripts/build-articles.py`: `capa-<slug>.svg` (com título; usada em compartilhamento e listas) e `capa-<slug>-hero.svg` (sem título; usada no topo da página para não repetir o H1).

## Como publicar
Editar `content/artigos.json` e rodar `python3 scripts/build-articles.py` e `python3 scripts/verify-site.py`.
