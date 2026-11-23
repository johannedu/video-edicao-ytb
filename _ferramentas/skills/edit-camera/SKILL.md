---
name: edit-camera
description: "Desenha o movimento de câmera sobre Johann (alternância de planos nos cortes, punches, aproximação lenta, zoom centrado no rosto, enquadramento na tela dividida, câmera casada com a entrada e saída das animações) e entrega vídeo leve para revisar. Use em /edit-camera, após a edit-legendas."
---

# edit-camera

O movimento da câmera do apresentador, desenhado **depois** das animações prontas, casado com a fala e com a entrada e a saída de cada animação. Aplicado pelo `montar.py` como escala e posição por quadro no vídeo normalizado.

- **Lê:** estado (`cortes`, `motions` com palco/saída/tempos, `camera.intencoes` do mapa), perfil (`estilo-camera.md`), cache de rosto.
- **Escreve:** bloco `camera` (movimentos `cam01…`, travas, base), `_CLAUDE\camera\rosto.json` (cache), `eventos_camera.json` (para o som); `Renders\<projeto>_camera_vNN.mp4`.
- **Próximo passo:** `/edit-som`

Se `legendas` não estiver `concluido`, pare e sugira terminar.

## Regras comuns
Antes de começar, leia `~/.claude/skills/edit/regras-comuns.md` (uma vez por sessão). Curvas: `~/.claude/skills/edit-motion/oficio-motion.md` §2–§4 (a câmera conversa com as animações).

## Perfil
`estilo-camera.md` do perfil do vídeo (`perfis\<perfil>\`): escala do plano fechado, força do punch, aproximação lenta, zoom no rosto. Valores iniciais a calibrar no primeiro vídeo (anotar o que Johann aprovar). **O ofício abaixo é o do `padrao`; quando o perfil disser outra coisa, vale o perfil.**
- **Perfil que troca plano por bloco** (ex.: `minimalista`): em `movimentos.json`, `"push": 0`, `"movs": []` e `"planos": [{"de": 0, "plano": "fechado"}, {"de": <tempo de um corte>, "plano": "aberto"}, …]`. O `camera_calc.py` troca de plano só nesses tempos (escolha tempos de corte) e não avisa "corte sem mudança de plano". Sem punch, sem acelerar para dentro, sem casar com as animações. Zoom lento contínuo por take (opcional, se o perfil pedir): `"deriva": {"vel": 0.025, "max": 0.08}` — aproxima/afasta alternando a cada corte, quantidade = vel × duração do take, limitada a `max`.
- **Flash de negativo** (se o perfil pedir): grave os trechos com `estado.py <pasta> --set camera.flashes '[[ini, fim], …]'` (segundos da sequência; 1 quadro = 1/30 s). O `montar.py` inverte o quadro final inteiro (câmera, motion e legenda) nesses trechos.

## Ofício
**Base automática (script):**
- Alternância de planos a cada corte: aberto ↔ fechado (perfil). O plano de cada corte é escolhido pelo lugar onde a câmera **de fato** terminou no take anterior; o corte sempre muda de plano (aviso se mudar menos de 5%). Primeiro segmento abre aberto.
- Aproximação lenta e contínua por baixo, numa camada própria.
- Tudo centrado no rosto (detector leve, ex.: YuNet do OpenCV, rodado uma vez e guardado em cache). Olhos a ~35% da altura no plano fechado.

**Casar com as animações:**
- Antes de uma animação que entra no corte: acelera para dentro do rosto nos últimos 0,2–0,25 s (`power4.in`, +7% a +18%).
- Depois de uma saída rápida: chega na mesma direção e freia (`expo.out`, 0,4–0,6 s). Saída para cima → chega de baixo.
- **Tela dividida:** enquadrar o rosto centrado na metade de baixo durante o item; entrar e sair junto com o painel.
- Cards embaixo no palco 1: o rosto sobe um pouco.
- **Sob tela cheia** a câmera não aparece: sem movimento ali (é onde dá para trocar de plano sem salto visível).

**Ênfases:** punch seco na palavra de ápice (entra ~5–7% acima e assenta em ~0,3 s, `power2.out`); zoom com speed ramp quando a viagem até o close importa. Variar; não repetir a mesma forma em sequência.

**Cuidados:** nada de salto de escala no meio de um take visível; todo movimento parte de onde a câmera está; não inverter a direção no corte; uma coisa por vez em cada camada; nunca mostrar a borda do quadro (escala ≥ 100%, deslocamento limitado pela margem).

## Scripts
| Script | O que faz | Armadilhas |
|---|---|---|
| `rosto.py` | detecta o rosto no vídeo normalizado (a cada N quadros, suavizado) e guarda em cache | rodar uma vez; suavizar para não tremer |
| `camera_calc.py` | base + movimentos desenhados → escala e posição por quadro com a curva embutida; avisa conflitos; gera eventos para o som | partir de onde a câmera está; borda do quadro; plano igual nos dois lados de um corte |
| `montar.py` (estende) | aplica a câmera por quadro no vídeo da câmera (e o layout `dividida`) | qualidade do redimensionamento (lanczos) para o zoom não borrar |

Na primeira vez, escreva os que faltam, teste e anote o uso aqui.
- **Uso (testado em 18/11, vídeo teste-naodependa):** `$env:PYTHONIOENCODING="utf-8"`; scripts em `_ferramentas\scripts\`:
  1. `python rosto.py <pasta> --fixo cx,cy,tam` — o OpenCV 5 instalado **não tem mais o Haar**, e o YuNet pede o modelo .onnx (download: pedir a Johann antes). Com a pessoa sentada no lugar, medir o rosto numa grade de 6 quadros (`drawgrid`) e usar o modo fixo; no 1º vídeo: `558,720,180`;
  2. o Claude escreve `_CLAUDE\camera\movimentos.json` (`aberto`, `fechado`, `push`, `olhos_y`, `split_escala`, `split_alvo_y`, `movs` com `punch` / `acelera` / `chega` / `sobe`, ids `cam01…`);
  3. `python camera_calc.py <pasta> --so_calcular` para ver os avisos; sem a flag, renderiza `_CLAUDE\camera\camera_vNN.mp4` (OpenCV, Lanczos, ~1,5 min para 52 s) e grava `camera.render`;
  4. `python montar.py <pasta> camera` — usa a câmera enquadrada como base (o áudio continua vindo da origem).
- **Plano do corte:** escolhido pelo lugar onde a câmera terminou (escala ≥ meio do caminho → abre; senão fecha), inclusive dentro da tela dividida (`split_escala ± ~0,07`). Valores iniciais: aberto 1,0, fechado 1,2, push 4%, punch 1,08–1,10 em 5 quadros, `sobe` −50 px nos palcos 1 com peça embaixo.

## Passo a passo
1. Status e pendências.
2. `rosto.py` (se não houver cache).
3. Rascunho dos movimentos numerados (`cam01…`: o quê, onde, duração, curva, de quanto a quanto), partindo das intenções do mapa.
4. `camera_calc.py`, corrigir avisos; `montar.py` → revisão em segundo plano.

## Resumo no chat
Quantos movimentos (e quais formas), avisos, o caminho do vídeo. Marque `aguardando_aprovacao`.

## Revisão
Por número ("cam07 mais lento", "cam05 mais forte", "cam12 tira") ou tempo. Ajustar só o citado, nova versão. Anotar aprendizados (sobretudo valores de zoom que Johann aprovar: vão para o perfil).

## Aprovação
Marque `concluido`, diga quantos aprendizados ficaram anotados e sugira `/clear` e `/edit`.

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto.
- Falar com Johann em português, de forma curta.
