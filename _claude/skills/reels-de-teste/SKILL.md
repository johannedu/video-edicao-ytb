---
name: reels-de-teste
description: Pesquisa o perfil da Laquila e perfis de referencia do nicho, posta reels de teste (trial reels) no Instagram pela API oficial da Meta, le os numeros de cada reel e aponta o vencedor. So roda quando eu chamar /reels-de-teste.
disable-model-invocation: true
---

# Reels de teste pela API oficial do Instagram (login unificado)

## Regras fixas

- Credenciais em `~/.instagram-teste.env`, nas variaveis `IG_TOKEN` e `IG_ID`. O arquivo foi criado no Bloco de Notas do Windows, entao carregue SEMPRE assim, no comeco de cada comando:
  `set -a; source <(tr -d '\r' < ~/.instagram-teste.env); set +a`
- Nunca mostre o token, nunca grave ele em outro arquivo e nunca mande ele pra outro endereco alem de `graph.facebook.com`. Se uma resposta da API trouxer o token, troque por [TOKEN] antes de mostrar.
- Token em cabecalho, nunca na URL: `-H "Authorization: Bearer ${IG_TOKEN}"`.
- API: login unificado, host `graph.facebook.com`, versao `v27.0`.
- Token de usuario do sistema (claude-reels-pesquisa, portfolio Grupo Laquila). Ele nao expira, entao nao existe renovacao.
- Conta: @laquilaadvogados.
- Planilhas: a base sao 3 CSV fixos em `~/reels-de-teste/` (`laquila.csv`, `nicho.csv` e `testes.csv`), que so acumulam; `painel.xlsx` e so visualizacao e e recriado no fim de cada pesquisa e de cada leitura de testes (regras na secao "Planilhas" abaixo). Videos de cada semana em `~/reels-de-teste/lote-AAAA-MM-DD/`. Pesquisas antigas ficam em `~/reels-de-teste/arquivo/`: nao apague nem altere nada la.
- Python no Windows pode ser `python` em vez de `python3`. Teste os dois.
- Nunca publique nada sem eu ter aprovado, nesta conversa, a lista de arquivos e legendas.
- Esta skill so publica os meus videos e le numeros. Nunca curta, comente, siga ou mande mensagem.

## 1. Pesquisa do meu perfil

1. Liste TODOS os posts da conta (pagine com `limit=100` e o cursor `after` ate acabar; no maximo 1 chamada por segundo):
   `curl -s "https://graph.facebook.com/v27.0/${IG_ID}/media?fields=id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count&limit=100" -H "Authorization: Bearer ${IG_TOKEN}"`
2. Leia os numeros de cada post, 1 chamada por segundo:
   - Todos: `curl -s "https://graph.facebook.com/v27.0/ID/insights?metric=views,reach,shares,saved,likes,comments" -H "Authorization: Bearer ${IG_TOKEN}"`
   - Reels: alem desses, `reels_skip_rate` e `ig_reels_avg_watch_time`, como na secao 5.
   - Videos antigos do IGTV (link com `/tv/`) dao erro 100 ("does not support ... for this media product type"). Isso e esperado: anote a mensagem na coluna `erro` e siga, sem tentar de novo.
   - Grave todos os posts em `laquila.csv` (veja "Planilhas") e, no fim da pesquisa, recrie o painel (`python ~/reels-de-teste/painel.py`). A analise dos passos 4 a 6 usa os reels entre os 30 posts mais recentes.
3. Leia a duracao de todos os reels (a API nao tem campo de duracao; `video_duration`, `length` e `duration` dao erro 100, nao tente).
   - Pegue o endereco do video: `curl -s "https://graph.facebook.com/v27.0/ID_DO_REEL?fields=media_url" -H "Authorization: Bearer ${IG_TOKEN}"`
   - Leia so a duracao direto desse endereco, sem salvar o video e sem mostrar o endereco na tela:
     `ffprobe -v error -show_entries format=duration -of csv=p=0 "MEDIA_URL"`
   - Se nao tiver ffprobe, use python lendo so o comeco do arquivo (cabecalho `Range`) e o atomo `mvhd`:
     ```python
     import struct,sys,urllib.request
     def dur(u):
         for rng in ("bytes=0-262143", "bytes=-1048576"):
             b=urllib.request.urlopen(urllib.request.Request(u,headers={"Range":rng}),timeout=30).read()
             i=b.find(b"mvhd")
             if i<0: continue
             ts,d=struct.unpack(">IQ",b[i+24:i+36]) if b[i+4]==1 else struct.unpack(">II",b[i+16:i+24])
             return d/ts
     print(dur(sys.argv[1]))
     ```
   - Se nada funcionar, deixe a duracao e a % assistida em branco, nunca zero.
   - % assistida = (ig_reels_avg_watch_time / 1000) / duracao * 100.
   - Avise os reels com mais de 90 segundos.
4. Leia os comentarios dos 10 reels com mais views:
   `curl -s "https://graph.facebook.com/v27.0/ID_DO_REEL/comments?fields=text,timestamp&limit=50" -H "Authorization: Bearer ${IG_TOKEN}"`
   e liste as perguntas que se repetem.
5. Devolva uma tabela: data, tema, tipo_gancho (numero, erro, pergunta, comparacao, bastidor, lista ou historia), gancho_escrito, gancho_falado (veja "Ganchos"), link (o `permalink` de cada reel, sempre), duracao, views, taxa de pulo, tempo medio em segundos, % assistida, pct_curtidas, pct_comentarios e compartilhamentos a cada mil views.
6. Depois diga: os 3 temas que mais seguram, os 3 tipos de gancho com menos pulo, a faixa de duracao com maior % assistida e o que os 5 piores tem em comum.
   - Faixas de duracao: ate 30 s, 30-45 s, 45-60 s e mais de 60 s. Mostre quantos reels tem em cada faixa e a % assistida media.
   - Se um reel fora da curva (5x a mediana de views ou mais) puxar a media de uma faixa, mostre a media com e sem ele.

## 2. Pesquisa dos perfis de referencia (Business Discovery)

So funciona com perfis profissionais (empresa ou criador). Use os @ que eu passar, SEM o arroba.

### Regras padrao

1. Coleta: pagine com `media.limit(50)` e o cursor `after` ate chegar em 120 dias OU 120 posts por perfil, o que vier primeiro. No maximo 1 chamada por segundo. Ja existe um script que faz exatamente isso (le o token do ambiente, manda so pra `graph.facebook.com`, troca o token por [TOKEN] no que grava):
   `set -a; source <(tr -d '\r' < ~/.instagram-teste.env); set +a; python -I ~/reels-de-teste/coleta_bd.py PASTA_DE_SAIDA usuario1 usuario2 ...`
   Ele grava um `USUARIO.json` por perfil com seguidores, posts, chamadas feitas e o motivo da parada. Atencao: o Business Discovery devolve so `paging.cursors.after`, sem `paging.next`; pare quando a pagina vier vazia ou sem cursor.
   A consulta de cada pagina e: `business_discovery.username(USUARIO){username,followers_count,media_count,media.limit(50).after(CURSOR){id,caption,media_product_type,timestamp,permalink,like_count,comments_count,view_count}}` (sem `.after(...)` na primeira pagina).
2. Considere so reels (`media_product_type` REELS).
3. Reels com menos de 7 dias no ar vao para uma lista separada "ainda crescendo", fora dos rankings.
4. Criterio de "melhor": views por seguidor do perfil.

- Se o perfil for pessoal ou nao existir, a API devolve erro. Anote "perfil nao profissional" e siga pro proximo.
- `view_count` pode vir vazio em alguns posts. Deixe em branco, nunca zero, e deixe esse reel fora dos rankings.
- Daqui NAO vem taxa de pulo, tempo assistido, alcance nem salvos. Nao invente esses numeros.
- tipo_gancho, gancho_escrito e gancho_falado seguem a secao "Ganchos". Tipo de gancho e tema saem da legenda. Quando a legenda nao disser nada, escreva "nao da pela legenda". Alem da lista da secao 1, use "noticia" para ganchos de decisao/lei/novidade.
- Sinalize reels com menos de 0,5% de curtidas por view: podem ter sido turbinados. Nao tire do ranking, so avise.

### Entregue

Grave todos os reels coletados em `nicho.csv` (veja "Planilhas") e recrie o `painel.xlsx`. Depois monte no chat, sempre a partir da coleta mais recente (o maior `data_hora_coleta` do `nicho.csv`), sem gravar outro arquivo:

A) Uma tabela por perfil com os 15 melhores reels dele: posicao, link (o `permalink`, sempre), data, dias no ar, tema, tipo_gancho, gancho_escrito, gancho_falado, views, views por seguidor, curtidas, pct_curtidas, comentarios, pct_comentarios.
B) O top 10 geral, juntando os perfis, com as mesmas colunas + o perfil.
C) A lista "ainda crescendo", com as mesmas colunas + o perfil.
Nas tabelas A, B e C do chat, nunca tire colunas pra encurtar: curtidas, pct_curtidas, comentarios e pct_comentarios aparecem sempre. Se precisar encurtar, corte so o texto dos ganchos (com "…") e diga que o texto completo esta no painel.
D) Os padroes de tema e gancho que se repetem no top 10 e o que eles tem em comum com os melhores reels da Laquila (secao 1).

Se eu pedir um ranking sem pedir coleta nova, monte do `nicho.csv` (coleta mais recente) e diga a data e hora dela.

## Planilhas

### BASE: CSV, so acumula, nunca apagar

So existem 3 CSV em `~/reels-de-teste/`: `laquila.csv`, `nicho.csv` e `testes.csv`. Nunca crie outros CSV de pesquisa (top 15, top 10, ainda crescendo, pastas por data).

- `laquila.csv` e `nicho.csv`: separador `;`, UTF-8 com BOM, decimal com virgula.
- Cada nova pesquisa ACRESCENTA linhas no fim, com a data e hora dela em `data_hora_coleta` (formato `AAAA-MM-DD HH:MM:SS`, horario de Brasilia). Use o MESMO valor em todas as linhas de uma pesquisa. Varias pesquisas no mesmo dia viram varios blocos, cada um com sua hora.
- Nunca apague, sobrescreva, reescreva ou corrija linhas antigas, nem recrie o arquivo. Abra sempre em modo de acrescentar (`"a"`) e confira que o cabecalho nao muda.
- "Coleta mais recente" = as linhas com o maior `data_hora_coleta` do arquivo.
- Se o CSV estiver aberto no Excel, a gravacao falha: pare e me peca pra fechar. Nunca grave em outro arquivo no lugar.
- Numero que nao veio fica em branco, nunca zero.
- Historico importado: `arquivo/pesquisa-2026-11-13/` ja esta dentro dos CSV (blocos de 13/11/2026 as 16:59:55, 17:01:39, 17:12:08 e 17:40:04). Nao importe de novo.

### PAINEL: `painel.xlsx`, so visualizacao, recriado sempre

- No fim de cada pesquisa (secao 1 ou 2) e de cada leitura de testes (secao 5), depois de gravar os CSV, rode (sem `-I`, porque o openpyxl esta instalado no usuario):
  `python ~/reels-de-teste/painel.py`
- O script le os 3 CSV e recria `~/reels-de-teste/painel.xlsx` do zero. Nunca edite o painel a mao nem use ele como fonte de dados: a fonte e sempre o CSV.
- Abas: Laquila, Nicho top 10, Nicho por perfil (top 15 de cada), Ainda crescendo, Testes e Historico. As abas usam a coleta mais recente, menos Testes e Historico, que mostram tudo.
- Formatacao (ja feita pelo script): cabecalho em negrito com fundo, filtro ligado, primeira linha congelada, largura automatica, separador de milhar, links clicaveis, possivel turbinado em amarelo, pulo acima da mediana em vermelho claro, vencedor do lote em verde (mesma regra do `decidir.py`) e `pct_curtidas` verde acima de 3% e amarelo abaixo de 0,5%. Linhas divisorias: uma linha forte (cinza escuro) embaixo do cabecalho e uma linha fina e bem discreta (cinza claro) embaixo de cada linha de dados. As abas Laquila, Nicho e Historico mostram `tipo_gancho`, `gancho_escrito`, `gancho_falado`, `pct_curtidas` e `pct_comentarios`.
- Se o script sair com codigo 2 ("O painel.xlsx esta aberto no Excel"), me avise pra fechar e rode de novo. Nao grave o painel com outro nome.
- Se faltar o openpyxl: `python -m pip install --user openpyxl`.

Colunas de `laquila.csv` (um post por linha, todos os posts da conta):
`data_hora_coleta;id;data;tipo;link;tipo_gancho;gancho_escrito;gancho_falado;alcance;views;compartilhamentos;salvos;curtidas;pct_curtidas;comentarios;pct_comentarios;duracao_s;taxa_pulo;tempo_medio_s;pct_assistida;legenda_inicio;erro`
- `tipo`: reel, imagem, carrossel ou video (IGTV). `duracao_s`, `taxa_pulo`, `tempo_medio_s` e `pct_assistida` so em reels. `legenda_inicio`: os primeiros 120 caracteres da legenda, sem quebra de linha.

Colunas de `nicho.csv` (um reel por linha, todos os reels coletados na secao 2):
`data_hora_coleta;perfil;seguidores;link;data;dias_no_ar;tema;tipo_gancho;gancho_escrito;gancho_falado;views;views_por_seguidor;curtidas;pct_curtidas;comentarios;pct_comentarios;possivel_turbinado;situacao`
- `perfil` com @. `situacao`: "ranqueado" ou "ainda crescendo" (menos de 7 dias no ar na hora da coleta). `possivel_turbinado`: "sim" quando tiver menos de 0,5% de curtidas por view.

Colunas calculadas, nos dois CSV e em todas as abas do painel que tem curtidas:
- `pct_curtidas` = curtidas / views x 100, com 1 casa decimal, logo depois de `curtidas`.
- `pct_comentarios` = comentarios / views x 100, com 2 casas decimais, logo depois de `comentarios`.
- Se views vier em branco ou zero, deixe as duas em branco.
- No painel, `pct_curtidas` fica verde acima de 3% e amarelo abaixo de 0,5%.
- A aba Testes nao tem essas colunas porque o `testes.csv` nao guarda curtidas nem comentarios.

Mudanca de colunas em 13/11/2026: a coluna `gancho` virou `tipo_gancho` e entraram `gancho_escrito`, `gancho_falado`, `pct_curtidas` e `pct_comentarios`. Foi uma migracao pedida por mim: os CSV de antes estao em `arquivo/csv-antes-ganchos-2026-11-13/`. Fora isso, continua valendo: nunca reescreva linhas antigas.

## Ganchos

- `tipo_gancho`: numero, erro, pergunta, comparacao, bastidor, lista, historia ou noticia, lido na legenda. Sem gancho: "explicacao, sem gancho", "sem gancho (frase motivacional)", "sem gancho (data comemorativa)" ou "nao da pela legenda".
- `gancho_escrito`: a primeira frase da legenda, completa, sem cortar: a primeira linha com texto, sem as hashtags do fim, ate o primeiro `.`, `!`, `?` ou `…` seguido de espaco e letra maiuscula (ou emoji). Se nao tiver ponto, a linha inteira.
- `gancho_falado`: o que e falado nos 5 primeiros segundos. So para todos os reels da Laquila e os top 15 de cada perfil do nicho na coleta mais recente (o top 10 geral ja esta dentro deles). Nos outros, deixe em branco.
  1. Confira o Whisper: `python -c "import faster_whisper"`. Se der erro, me passe o comando `python -m pip install --user faster-whisper` e PARE antes de transcrever. O modelo `small` ja esta baixado em `~/.cache/huggingface`.
  2. Pegue o `media_url`: Laquila com `curl -s "https://graph.facebook.com/v27.0/ID_DO_REEL?fields=media_url" -H "Authorization: Bearer ${IG_TOKEN}"`; nicho pela mesma paginacao do Business Discovery, pedindo `media.limit(50){permalink,media_url}` e casando pelo `permalink`. 1 chamada por segundo.
  3. Monte um JSON `{"link": "media_url ou null"}` numa pasta temporaria e rode:
     `python ~/reels-de-teste/falado.py ENTRADA.json SAIDA.json`
     O script baixa so os 5 primeiros segundos de audio com ffmpeg direto pra memoria (nao grava video nem audio), transcreve com Whisper `small` em portugues e grava so o texto.
  4. Se o `falado.py` falhar com "Uma política de Controle de Aplicativo bloqueou este arquivo" (o Windows bloqueando a DLL do ctranslate2), NAO tente contornar nem mexer em configuracao de seguranca: grave "transcrição bloqueada pelo Windows" nos reels que iam ser transcritos, siga com o resto e me avise.
  5. Resultados especiais: sem `media_url` = "sem acesso ao vídeo" (o Business Discovery nao manda o video de muitos reels do nicho, isso e normal: siga); ffmpeg falhou = "erro ao baixar o vídeo"; nenhuma fala = "sem fala nos 5 primeiros segundos".
  6. Nunca guarde videos nem audios, nem o `media_url` nos CSV. Apague o JSON de entrada no fim.

`testes.csv`: continua como esta (separador `,`, lido pelo `decidir.py`).

## 3. Postar um lote

1. Confira os arquivos: nome sem espaco e sem acento, vertical 9:16, de 3 segundos a 15 minutos, ate 300 MB. Avise se algum passar de 90 segundos, porque ai nao pode ser turbinado depois.
2. Confira o teto de publicacao:
   `curl -s "https://graph.facebook.com/v27.0/${IG_ID}/content_publishing_limit?fields=quota_usage,config" -H "Authorization: Bearer ${IG_TOKEN}"`
3. Sirva so a pasta do lote, aceitando conexao apenas do proprio computador, em segundo plano, e guarde o PID:
   `python -m http.server 8765 --bind 127.0.0.1 --directory PASTA_DO_LOTE > /tmp/servidor-reels.log 2>&1 & echo $! > /tmp/servidor-reels.pid`
   Antes, confira que a porta esta livre (`netstat -ano | grep ":8765 .*LISTEN"` nao deve mostrar nada) e teste local: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8765/teste-01.mp4` tem que dar 200.
4. Ache o cloudflared. Ele esta instalado, mas NAO esta no PATH do Git Bash, entao use o caminho completo:
   `CF=$(command -v cloudflared || ls "/c/Program Files (x86)/cloudflared/cloudflared.exe" "/c/Program Files/cloudflared/cloudflared.exe" 2>/dev/null | head -1)`
   So se `$CF` vier vazio, me peca pra instalar com `winget install --id Cloudflare.cloudflared` e pare.
   Abra o tunel em segundo plano, gravando o log e o PID:
   `"$CF" tunnel --no-autoupdate --url http://localhost:8765 > /tmp/tunel-reels.log 2>&1 & echo $! > /tmp/tunel-reels.pid`
5. Pegue no log o endereco que termina em `trycloudflare.com` (tente 1 vez por segundo, ate 30 segundos) e teste com `curl -sI ENDERECO/teste-01.mp4`. O endereco pode levar alguns segundos pra responder: tente a cada 5 segundos, ate 1 minuto. So siga se vier 200.
6. Pra cada video, crie o container (troque ENDERECO, ARQUIVO e LEGENDA; escape aspas da legenda). Se o video tiver rosto ou voz gerados por IA, acrescente `"is_ai_generated":true`.
   `curl -s -X POST "https://graph.facebook.com/v27.0/${IG_ID}/media" -H "Authorization: Bearer ${IG_TOKEN}" -H "Content-Type: application/json" -d '{"media_type":"REELS","video_url":"ENDERECO/ARQUIVO","caption":"LEGENDA","trial_params":{"graduation_strategy":"MANUAL"}}'`
7. Consulte o status uma vez por minuto, no maximo 5 vezes:
   `curl -s "https://graph.facebook.com/v27.0/ID_DO_CONTAINER?fields=status_code" -H "Authorization: Bearer ${IG_TOKEN}"`
   FINISHED: publique. IN_PROGRESS: espere. ERROR: pare e me mostre. EXPIRED: crie o container de novo.
8. Publique:
   `curl -s -X POST "https://graph.facebook.com/v27.0/${IG_ID}/media_publish" -H "Authorization: Bearer ${IG_TOKEN}" -H "Content-Type: application/json" -d '{"creation_id":"ID_DO_CONTAINER"}'`
9. Se o media_publish der erro, consulte o `status_code` do container antes de qualquer coisa. Se vier PUBLISHED, o reel ja esta no ar e nao pode ser publicado de novo.
10. Anote no testes.csv: numero do teste, gancho, duracao em segundos e o id devolvido. Espere 1 minuto entre um post e outro.
11. No fim, e tambem se o lote parar no meio por qualquer erro, feche o tunel e o servidor: `kill $(cat /tmp/tunel-reels.pid) $(cat /tmp/servidor-reels.pid)`. Confira que fechou: `tasklist //FI "IMAGENAME eq cloudflared.exe"` sem o processo, a porta 8765 livre no `netstat` e o endereco do tunel sem responder 200. Se algo continuar aberto, me mostre antes de matar qualquer outro processo. Depois me mostre a lista de arquivos com os ids.

## 4. Se a conta nao tiver reel de teste

Se vier o erro 2207081, pare o lote e me pergunte se quero postar como reel normal (o mesmo comando sem o `trial_params`). Nunca troque sozinho.

## 5. Ler os numeros (24 e 72 horas depois)

1. Pra cada id_reel:
   `curl -s "https://graph.facebook.com/v27.0/ID_DO_REEL/insights?metric=views,reach,reels_skip_rate,ig_reels_avg_watch_time,likes,comments,shares,saved" -H "Authorization: Bearer ${IG_TOKEN}"`
2. Numero que nao veio fica em branco, nunca zero, porque os dados podem atrasar ate 48 horas.
3. `reels_skip_rate` e a % de views que pularam nos 3 primeiros segundos. `ig_reels_avg_watch_time` vem em milissegundos: divida por 1000.
4. Grave views, taxa_pulo, tempo_medio_s, compartilhamentos e salvos no testes.csv e rode:
   `python ~/reels-de-teste/decidir.py ~/reels-de-teste/testes.csv`
5. Recrie o painel: `python ~/reels-de-teste/painel.py`

## Erros

- 190: token invalido. Pare e me avise. Nao tente gerar outro.
- 10 ou 200: falta permissao. Pare e me mostre a mensagem.
- 2207081: a conta nao tem reel de teste. Veja a secao 4.
- 2207078: a conta atingiu o limite de reels de teste. Pare e deixe o resto pro dia seguinte.
- Business Discovery com erro num perfil: anote e siga pro proximo.
- Qualquer outro erro: pare, mostre a mensagem e nao tente de novo sem me perguntar.

## O que fica comigo

- Gravar os videos.
- Aprovar a lista antes de postar.
- Compartilhar com todos: eu faco no app, em Visualizar informacoes do teste.
- Turbinar: eu faco no instagram.com, depois de aprovar o valor.
