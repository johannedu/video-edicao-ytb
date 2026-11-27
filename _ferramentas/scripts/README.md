# Scripts do fluxo de edição

Todos ficam aqui e são reaproveitados de vídeo para vídeo. O jeito de usar cada um está no cabeçalho do próprio arquivo (as primeiras linhas) e no passo a passo da skill da etapa (`_ferramentas/skills/edit-*/SKILL.md`).

- **Python:** o do sistema (3.11) serve para quase tudo. Os scripts que recortam a pessoa (rembg) rodam com `_ferramentas\.venv\Scripts\python.exe`.
- **Placa de vídeo (26/11):** o `.venv` tem o `onnxruntime-gpu 1.25.1` (CUDA 12) e o `nvidia-cudnn-cu12 9.10.2.21`, para o recorte preciso rodar na RTX 3050 (~4 s por quadro, contra 10–20 s no processador). A versão mais nova do onnxruntime pede CUDA 13 e não funciona com o driver 577. O cuDNN 9.28 falha nas convoluções do birefnet.
- **Chave da ElevenLabs:** só pela variável de ambiente `ELEVENLABS_API_KEY`, nunca em arquivo.
- Antes de rodar: `$env:PYTHONIOENCODING="utf-8"`.

## Por etapa

| Etapa | Script | O que faz |
|---|---|---|
| todas | `estado.py` | Lê e muda o estado do vídeo (`_CLAUDE/projeto.json`) sem abrir o arquivo inteiro |
| todas | `tempo.py` | Segundos ↔ quadros a 30 fps e timecode `M:SS,d` |
| preparar | `inventario.py` | Inventário do bruto (ffprobe) com alertas: HDR, rotação, taxa variável |
| preparar | `normalizar.py` | 30 fps constantes, rotação aplicada, HDR→SDR, áudio intacto |
| preparar | `transcrever.py` | Transcreve no ElevenLabs Scribe e guarda a resposta bruta (paga: nunca reenviar à toa) |
| preparar | `processar_transcricao.py` | Palavras, frases, pausas e quem fala (`[P]` principal / `[B]` bastidor) |
| preparar | `notas.py` | Acha as notas de edição faladas |
| cortes | `cortes_bordas.py` | Escolha de trechos → segmentos com bordas ajustadas pela energia do áudio |
| cortes | `tempo_revisao.py` | "Em 0:23,5 do vídeo de revisão" → tempo no arquivo de origem |
| mapa | `fala_sequencia.py` | Transcrição no tempo da sequência (o vídeo cortado) |
| mapa | `mapa_gravar.py` | Grava o plano das animações no estado, preservando o que já foi aprovado |
| assets | `assets_buscar.py` | Busca logos e ícones (Iconify) e monta a folha numerada |
| motion | `motion_hf_build.py` | Monta o projeto HyperFrames do vídeo (uma cena por item) |
| motion | `motion_registrar.py` | Confere o render de motion e registra no estado |
| motion | `motion_folha.py` | Folha de quadros-chave sobre a câmera, para conferir no chat |
| motion | `conferir_bordas.py` | Tiras quadro a quadro em volta de cada entrada e saída |
| motion | `motion_branca.py` | Tela branca do minimalista (palavra a palavra + cards) |
| motion | `motion_headline.py` | Headline de notícia do perfil organico |
| motion | `motion_texto_volta.py` + `motion_texto_volta_render.sh` | Texto em volta da cabeça (CTAs do lote 4x4) |
| motion | `recorte_pessoa.py` | Máscara da pessoa quadro a quadro, para texto passar atrás |
| motion | `motion_compor_recorte.py` | Compõe: camada de trás → pessoa recortada → camada da frente |
| motion | **`hook_forte.py`** | **Hook forte do minimalista (26/11):** preto quadriculado, pessoa recortada e título gigante atrás da cabeça. Tem opções para manter mesa e livro (leva 2) |
| legendas | `legendas_blocos.py` | Blocos de legenda palavra por palavra, respeitando o motion |
| legendas | `legendas_destaques.py` | Marca os pontos marcantes (estilos do `legenda.json` do perfil) |
| legendas | `legendas_hf_build.py` | Projeto HyperFrames da legenda |
| câmera | `rosto.py` | Detecta o rosto (ou modo fixo) e guarda em cache |
| câmera | `camera_calc.py` | Câmera quadro a quadro: planos, punches, zoom de entrada |
| som | `sfx_catalogo.py` | Catálogo da biblioteca `sfx/` (duração, pico) |
| som | `som_padrao.py`, `som_minimalista.py`, `som_organico.py`, `som_texto_volta.py` | Rascunho de efeitos de cada perfil |
| som | `som_gravar.py` | Rascunho → trilha de efeitos pronta, com nível e alinhamento |
| montagem | `montar.py` | Monta o vídeo a partir do estado, uma camada por etapa (revisão leve ou final) |
| lote | `combinar_4x4.py` | Junta HOOK + BODY + CTA com música única, sons de emenda e −14 LUFS (`--hook_v 02` usa os hooks com o hook forte) |
| outros | `broll_transicoes.py` | Junta cenas prontas (b-roll) com transições desenhadas (criativo 1, 26/11) |
| referências | `ref_sons_vs_imagem.py` | Mede onde caem os sons de uma referência em relação às mudanças na imagem |
