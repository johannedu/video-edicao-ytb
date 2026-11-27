---
name: lote-4x4x4-hormozi
description: "Lote Hormozi 4x4x4 (24/11/2026) — 4 hooks, 4 bodies, 4 CTAs combináveis; estilos e regras de emenda"
metadata:
  node_type: memory
  type: project
  originSessionId: 49c44d84-36f5-4e2e-97ff-87843aa3474a
  modified: 2026-11-24T19:05:40.253Z
---

Lote iniciado em 24/11/2026 a partir de videos-brutos/ (hook 1-4, body 1-4, cta 1-4 .MOV). Pastas `videos/2026-11-24_4x4-<parte><n>`.

- Hooks e CTAs no perfil minimalista, mas com o azul #0150F0 do padrao no lugar do azul-marinho; bodies no perfil padrao.
- Peças sem música: música única e loudness final só na montagem de cada combinação hook+body+cta.
- Nenhuma animação atravessa início/fim da peça; cada peça abre e fecha com Johann em quadro limpo. Emenda = troca de plano: hook fecha no fechado 1,35× com flash de negativo nos 2 últimos quadros; **body abre no plano aberto 1,0×**. O som da emenda (whoosh+batida+estalo) entra na montagem, atravessando o corte.
- Hooks 1–4 concluídos em 24/11 (finais em videos/2026-11-24_4x4-hookN/Renders/*_final_v01.mp4, −14 LUFS, sem música). Hooks abrem com zoom brusco (zoom_entrada) e destaque do hook em y 230.
- Ordem: por grupo. Primeiro os 4 hooks juntos, levados etapa por etapa ([[lote-etapa-por-etapa]]); depois bodies e CTAs (pedido 24/11, substituiu o "1 por 1" inicial).

- Bodies 1–4 concluídos em 24/11 (padrao; finais em videos/2026-11-24_4x4-bodyN/Renders/*_final_v01.mp4, −14 LUFS, sem música, sem riser de abertura, abrem no plano aberto). Falta: 4 CTAs (minimalista) e a montagem das combinações.
- Entrega do lote (pedido 24/11): `entrega videos/24-11 LEVA RECESSO/` — copiar cada peça final como `HOOK N_v01.mp4`, `BODY N_v01.mp4`, `CTA N_v01.mp4` (e as combinações depois).
- Música do lote: musicas/YTSave.to_YouTube_Media_i1ovX-WiC-M_Reprise-Class-Act_007_vbr.mp3 (Reprise – Class Act), uma faixa contínua por combinação.
- Briefing único do lote (anúncio do recesso forense) está em `videos/2026-11-24_4x4-hook1/Docs/briefing.md`; copiar para cada peça nova trocando só a linha "Esta peça".

- CTAs 1–4 abertas em 24/11 (`videos/2026-11-24_4x4-ctaN`, minimalista). Pedido: legenda da CTA inteira no estilo da referência `cta1/Docs/referencia-texto-em-volta.mp4` — palavras em arco em volta da cabeça, tamanhos misturados, umas atrás da pessoa (recorte rembg u2net_human_seg no `_ferramentas/.venv`), destaques em #0150F0, botão "Clique no link" pulsando com seta ↓ na altura do Mac. Teste aprovado: `cta1/_CLAUDE/teste_recorte_v03.mp4`. Quadros do bruto HDR sempre pela mesma conversão HDR→SDR do normalizar.py, senão a cor muda.

- CTAs (Johann, 24/11): motion/legenda **não** é o minimalista (nada de tela branca nem legenda de 1 palavra) — a CTA inteira é texto em volta da cabeça da referência; perfil minimalista só como base de câmera/som. Mapas dos 4 CTAs aprovados em 24/11 (grupos de frase, palavra grande azul atrás, botão no fim; "Lakra"/"Lar" na transcrição = LAQUILA). CTAs 1–4 concluídos em 24/11 (legendas e câmera nao_precisa; SFX = teclas de teclado + whoosh leve, sem pops; finais em entrega videos/24-11 LEVA RECESSO/CTA N_v01.mp4). Combinações (24/11): 30 de 64, equilibradas (lista em videos/2026-11-24_4x4-combinacoes/lista_30.txt), montadas por _ferramentas/scripts/combinar_4x4.py (emenda H→B: whoosh+batida+flash; B→C: whoosh leve; música −26 LUFS com sidechain; −14 LUFS) e entregues em `entrega videos/24-11 LEVA RECESSO/24-11 entrega videos combinados/`.

**Why:** as 12 peças viram 64 combinações; emendas precisam ser invisíveis.
**How to apply:** ao abrir/editar qualquer peça do lote, seguir essas regras; no /edit-som da peça, pular a música.
