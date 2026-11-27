# Montagem do fluxo de edição

Fase atual: concluída · teste e fechamento em 19/11/2026 · Atualizado em 18/11/2026

## Ambiente
- Sistema: Windows 11 · Python: 3.11.9 e 3.14.7 · FFmpeg: 9.0.2 · Node.js: 26.13 · Git: 2.56 · GPU: Intel Iris Xe (sem NVIDIA)
- Instalado nesta montagem: nada ainda
- **Atualização 26/11:** o PC atual tem placa **NVIDIA RTX 3050 6 GB** (driver 577); o `.venv` ganhou `onnxruntime-gpu 1.25.1` + CUDA 12 + cuDNN 9.10 para o recorte preciso. Scripts criados depois do teste: índice completo em `_ferramentas/scripts/README.md`; mapa das pastas em `ESTRUTURA.md`.

## Decisões
- Revisão: vídeo pronto (só assistindo; correções pelo chat)
- Tipo e formato: apresentador falando para a câmera (anúncio ou orgânico) · vertical 9:16 · iPhone 30–60 fps (variável) · entrega 1080×1920 a 30 fps constantes · bruto ~2:30 → final 40–60 s (sem trabalho por trecho)
- Pastas: raiz `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\`; ferramentas `_ferramentas\`; sons `sfx\`; músicas `musicas\`; vídeos `videos\AAAA-MM-DD_Nome\` com `Brutos\ Docs\ Assets\ Renders\ _CLAUDE\` (tudo fora do Git do repositório da skill)
- Transcrição: ElevenLabs Scribe (nuvem; tempo por palavra, marca hesitações e eventos de áudio). Chave de API criada pela pessoa, guardada em variável de ambiente (nunca no Git). Depois de transcrever, procurar trechos com som e sem palavra.
- Notas faladas: "nota de edição" … "fim da nota". Opcional: os brutos atuais não têm notas, então a etapa preparar procura e segue normalmente se não achar nenhuma.
- Cortes: ritmo apertado (quase sem ar). Corta só erros e sobras (hesitações, gaguejos, respirações, frases erradas, retomadas; fica o melhor take). Não corta frase inteira por conteúdo. Na dúvida, não corta e marca. Pode propor reordenar trazendo uma frase forte para o começo como gancho (com aprovação). Grava com roteiro, mas manda só o vídeo: o roteiro é opcional. Duas vozes na gravação: usar só a mais alta (microfone) e cortar o bastidor. Brutos novos ficam em `videos-brutos/` (pasta da pessoa).
- Animação: HyperFrames (também monta o vídeo inteiro: cortes, animações, legendas, som). Densidade ALTA: gancho animado nos primeiros 3 s, ênfases frequentes nas palavras-chave (texto, ícones, logos, prints) e telas de destaque (tipografia em tela cheia, tela dividida). Legenda palavra por palavra sincronizada, palavra-chave destacada. Fontes: Creato Display (legenda normal) e Apple Garamond (destaques) — arquivos em `edicao-video-ytb/fontes/` (pasta da pessoa, fora do Git; o perfil aponta para lá). Creato Display: SIL OFL. Apple Garamond: fonte da Apple, conferir licença para anúncio comercial.
- Câmera: movimento completo sobre o iPhone parado: alternar plano aberto/fechado nos cortes, punch nas ênfases, aproximação lenta, zoom centrado no rosto (detector leve, ex. YuNet), câmera casada com a entrada/saída das animações (feita depois do motion).
- Som: efeitos em camadas e enxutos, alinhados ao que se vê, abaixo da voz. Biblioteca `sfx/` da pessoa, já organizada (223 wav: click 46, extras 93, impact 21, pop 15, riser 7, whoosh 41) — não reorganizar; o catálogo (duração, tempo até o pico) é gerado em `_ferramentas/` na primeira vez. Música: o fluxo escolhe pelo clima entre as de `musicas/` (5 mp3, Epidemic Sound, livres segundo a pessoa) e faz ducking sob a voz. Final em −14 LUFS.
- Revisões: vídeo leve de revisão (contador de tempo no canto) depois de cortes, de motion+legendas e de câmera; render final 1080×1920 depois do som. Plano das animações aprovado pelo chat (mo01…). Correções pelo chat, por tempo do vídeo de revisão ou número do item.
- Nomes: prefixo `edit-` (a skill mestra é sempre /edit)

## Perfil
- padrao: referências (4 vídeos) analisadas na 1ª passada → `perfis/padrao/analises/sintese.md`. Logo em `perfis/padrao/marca/logo.jpg` (baixa resolução). Síntese confirmada; perfil escrito (identidade, estilo-motion, estilo-camera, estilo-cortes, estilo-som, catalogo). Falta: logo em PNG/SVG.
- Identidade: #245FDE, off-white, preto (explorar tons do azul); Creato Display + Apple Garamond; cor do vídeo = a do iPhone (sem correção); voz gravada com microfone, sem tratamento.

## Fluxo aprovado
1. iniciar — pasta do vídeo, cópia do bruto, estado, briefing
2. preparar — normaliza o iPhone (30 fps constantes), transcreve no Scribe, notas faladas, pausas
3. cortes — erros e sobras, melhor take, gancho opcional → vídeo leve
4. mapa — plano das animações (três palcos) + intenção da câmera → chat
5. assets — logos, ícones, prints → folha numerada
6. motion — HyperFrames, por item → quadros-chave
7. legendas — palavra por palavra, Creato + Garamond → vídeo leve (motion + legendas)
8. camera — planos, punches, rosto, tela dividida, casada com as animações → vídeo leve
9. som — efeitos, música, −14 LUFS, render final 1080×1920
Mais `/edit` (skill mestra) e `regras-comuns.md` (dentro de `~/.claude/skills/edit/`).

## Skills escritas (em `~/.claude/skills/`; cópia versionada em `_ferramentas/skills/`, atualizar a cada mudança)
- [x] regras comuns
- [x] edit (mestra)
- [x] edit-iniciar, edit-preparar, edit-cortes, edit-mapa, edit-assets, edit-motion, edit-legendas, edit-camera, edit-som
- Scripts: só `ref_sons_vs_imagem.py` (análise de referências). Os das etapas nascem no teste (fase 6).

## Teste (fase 6) — vídeo `videos/2026-11-18_teste-naodependa`
- Rodou o fluxo inteiro: iniciar → preparar → cortes → mapa → assets → motion → legendas → câmera → som → render final 1080×1920.
- Scripts nasceram e foram anotados em cada skill: estado, tempo, inventario, normalizar, transcrever (Scribe), processar_transcricao, notas, cortes_bordas, montar (camadas), tempo_revisao, fala_sequencia, mapa_gravar, assets_buscar, motion_hf_build, motion_registrar, motion_folha, conferir_bordas, legendas_blocos, legendas_hf_build, rosto (modo fixo), camera_calc, sfx_catalogo, som_gravar.
- Correções que vieram do teste: duas vozes (bastidor), um projeto HyperFrames por vídeo (camada única com alfa), tela dividida com fundo parado (duplicação), conferência de bordas quadro a quadro, brilho azul no texto, legenda com brilho azul-escuro.

## Próximo passo
Fechamento (fase 7) com Johann. Pendências: aplicar os aprendizados do caderno do vídeo de teste (`/edit aprendizados`); licença da Apple Garamond; trocar a chave da ElevenLabs (apareceu no chat); YuNet (modelo de rosto) se a pessoa se mexer mais nos próximos vídeos; instalar a /fluxo-de-edicao como skill, se Johann quiser.