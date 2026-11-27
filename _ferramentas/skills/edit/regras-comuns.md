# Regras comuns das skills edit-*

Lidas uma vez por sessão por todas as skills de edição. Mudou uma regra geral? Mude aqui, não em cada skill.

- **Raiz:** `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\`
- **Ferramentas:** `_ferramentas\` (scripts em `scripts\`; Python do ambiente em `_ferramentas\.venv\Scripts\python.exe`, criado na primeira `/edit-preparar`; o Git é o da pasta raiz, com cópia no GitHub privado).
- **Perfil (estilo):** `_ferramentas\perfis\<nome>\`. O nome vem do campo `perfil` do `projeto.json` do vídeo; **toda etapa lê o perfil desse campo, nunca um nome fixo**. Perfis hoje: `padrao` (motion denso, marca Laquila), `minimalista`, `organico`, `organico-padrao` e `caixinha` (resposta a pergunta da caixinha do Instagram: caixinha no topo + flash branco, 25/11). Cor, fonte, palcos, densidade, legenda e som vêm do perfil; as skills só trazem o ofício.
- **Fontes, cores e sons citados nas skills** são exemplos do `padrao`. Valendo outro perfil, vale o que ele disser.
- **Fontes:** `fontes\` (Creato Display, Apple Garamond). **Sons:** `sfx\`. **Músicas:** `musicas\`.
- **Montagem do fluxo:** `_ferramentas\montagem.md` (as decisões e o porquê).

## 1. Conversa e segurança
- Falar com Johann em português, de forma curta e sem jargão sem explicar.
- **Nunca mover, renomear ou apagar** arquivos da pessoa (brutos, roteiro, `fontes\`, `sfx\`, `musicas\`). Tudo o que o Claude gera fica em `_CLAUDE\` do vídeo (ou em `Renders\`, para as entregas). Brutos são **copiados**, nunca movidos.
- **Nunca sobrescrever** um arquivo já entregue: versão nova (`_v01`, `_v02`…).
- Apagar, quando precisar, é mover para `_CLAUDE\_lixo\` e deixar a pessoa apagar.
- **Nuvem:** só a transcrição vai para fora (ElevenLabs Scribe, decidido na montagem). Nada mais sobe sem pedido. No HyperFrames, proibidos `publish`/`share`.
- **Chave da ElevenLabs:** só pela variável de ambiente `ELEVENLABS_API_KEY`. Nunca escrever a chave em arquivo, comando, log ou chat.
- Mudança em skill, script ou perfil: só com o "sim" da pessoa, com commit no Git da pasta raiz (e push para o GitHub privado). Nunca push no remoto `publico`.

## 2. Pasta do vídeo
`videos\AAAA-MM-DD_Nome\` com `Brutos\`, `Docs\` (briefing e roteiro, se houver), `Assets\`, `Renders\` (entregas) e `_CLAUDE\` (estado, transcrição, projetos HyperFrames, caderno de aprendizados).

## 3. Estado do vídeo sem ler inteiro
O `_CLAUDE\projeto.json` cresce muito. Ler e mudar sempre pelo script `_ferramentas\scripts\estado.py` (escrito na primeira `/edit-iniciar`):
- `estado.py <pasta> status`: etapas, pendências, alertas e quantos aprendizados estão anotados;
- `estado.py <pasta> <bloco>`: resumo de um bloco; `--json` dá o bloco inteiro;
- `estado.py <pasta> --item <id>`: um item;
- `--set <caminho> <valor>` e `--etapa <etapa>=<status>`;
- `--pendencia <etapa> "<texto>"` e `--resolver <id>`.

Os blocos inteiros são gravados pelos scripts de cada etapa.
- **Etapas:** `iniciar`, `preparar`, `cortes`, `mapa`, `assets`, `motion`, `legendas`, `camera`, `som`.
- **Status:** `pendente`, `em_andamento`, `aguardando_aprovacao`, `aguardando_pessoa`, `concluido`, `nao_precisa`.
- **Tempos:** cortes e marcadores ficam no **tempo do arquivo normalizado** (`_CLAUDE\midia\`), nunca no tempo da sequência.
- **Ids estáveis:** `s001` (segmento), `m001` (marcador), `mo01` (animação), `a01` (asset), `cam01` (câmera), `sfx01` (som), `p01` (pendência).
- **Alertas:** se algo aprovado mudou depois (o corte mudou depois do mapa, uma animação mudou depois da câmera), o `status` mostra o que precisa ser refeito.

## 4. Tempo e frames
- Entrega: **1080×1920, 30 fps constantes**. O bruto do iPhone (taxa variável, 30 ou 60) é normalizado na `/edit-preparar`, e todos os tempos usam o arquivo normalizado.
- Segundos → frames sempre pela mesma função, em `_ferramentas\scripts\tempo.py`: `frame = round(segundos × 30)`. Nunca fazer a conta à mão.

## 5. Renders e revisão (Johann revisa assistindo)
- O vídeo é montado por script (cortes + câmera + animações + legendas + sons + música), a partir do estado. Sem programa de edição.
- **Render de revisão:** leve (540×960, qualidade baixa), com um **contador de tempo pequeno num canto**, em `Renders\<projeto>_<etapa>_vNN.mp4`. Rodar em segundo plano.
- **Render final:** só na `/edit-som`, 1080×1920, sem contador: `Renders\<projeto>_final_vNN.mp4`. Aprovado, uma cópia vai para `entrega videos\DD-MM - ASSUNTO\` na raiz (ex.: `19-11 - MARKETING`).
- **Cor:** manter a do iPhone. Nenhuma correção de cor, LUT ou filtro no vídeo da câmera.
- **Voz:** sem tratamento (gravada com microfone). Só o volume final do vídeo é igualado na `/edit-som`.
- **Pedidos da pessoa:**
  - por tempo do vídeo de revisão ("em 0:23,5…"): converter para o tempo de origem pela lista de segmentos, com script;
  - ou por número (`mo03`, `cam05`, `sfx07`).
- Agrupar vários pedidos antes de renderizar de novo.

## 6. Caderno de aprendizados (`_CLAUDE\aprendizados.md`)
Anotar na hora, durante a revisão de qualquer etapa, toda correção, elogio ou preferência que vale para outros vídeos:
- "zoom mais sutil", "esse som ficou ótimo": **anota**;
- "tira essa frase": **não anota** (é só deste vídeo);
- na dúvida, anota com "(talvez só deste vídeo)".

Formato: `- [ ] <etapa> · <o que foi pedido, com contexto> · <dd/mm>`.
- Depois de aplicado: `- [x] … → <onde entrou>`.
- Só daquele vídeo: `- [-] …`.
- Nunca apagar linhas.

Anotar não é mudar: as skills e o perfil só mudam quando Johann pedir (seção 8).

## 7. Ponto salvo e fechar uma etapa
- Os vídeos são curtos (40–60 s): cada etapa olha o vídeo inteiro. Trabalhar por trecho só se Johann pedir.
- **Ponto salvo:** etapa terminada, revisões aplicadas, entrega gerada. Só aí sugerir `/clear` e `/edit`.
- **Pendência:** pedido ainda não aplicado é anotado na hora (`--pendencia`) e aparece no status. Nunca sugerir `/clear` com revisão não aplicada nem anotada.
- **Fechar a etapa** (aprovada inteira): marcar `concluido`, dizer quantos aprendizados ficaram anotados, sugerir `/clear` e `/edit`.
- **Nunca encadear etapas sozinho.** Johann aprova uma e diz "sim" para a próxima.

## 8. Aplicar os aprendizados (quando Johann pedir: `/edit aprendizados`)
1. Ler as linhas `- [ ]` do caderno (do vídeo atual, ou de todos os vídeos em `videos\`, se pedir).
2. Propor onde cada uma entra:
   - gosto vai para o perfil (`estilo-*.md`, `identidade.md`, `catalogo.md`);
   - **motion e animações vão só para o perfil do vídeo de onde vieram** (`padrao`, `minimalista`…): nunca para a skill edit-motion nem para outro perfil, porque cada modelo de edição tem o seu gosto (pedido 19/11);
   - ofício (vale para qualquer vídeo) vai para a skill da etapa;
   - o que vale para todas as etapas vai para este arquivo.
3. Johann filtra. Gravar só o aprovado, mostrando antes o texto das mudanças maiores. Commit no Git da pasta raiz. Marcar cada linha.

## 9. Scripts
- Script escrito num vídeo fica em `_ferramentas\scripts\` e é reaproveitado. Na primeira vez, testar e anotar o uso na skill da etapa.
- O Claude decide sobre o texto (frases, itens); os scripts fazem as contas (frames, bordas, níveis, keyframes).
- Ao mexer num script que já funciona, comparar o resultado com o de antes num vídeo de teste (regressão). Mudança que ninguém pediu é bug.
