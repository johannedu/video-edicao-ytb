# Levar a edição para outro PC

O GitHub (repositório privado) guarda as ferramentas e o estado leve de cada vídeo. O vídeo pesado vai à parte.

## 1. No PC novo
1. Instale: Git, Python 3.11, ffmpeg (no PATH), Node.js e o Claude Code.
2. Clone em `C:\Users\<você>\Documents\`:
   `git clone <link do repositório privado> edicao-video-ytb`
3. Dentro da pasta: `powershell -ExecutionPolicy Bypass -File .\instalar-no-pc-novo.ps1`
   (copia as skills `edit*`, `reel`, `reels-de-teste`, `modelo-maquete`, `modelo-narrador` e `modelo-animacao-3d` para `~\.claude\skills` e a memória do projeto).
4. Crie a variável de ambiente `ELEVENLABS_API_KEY` (a chave nunca fica em arquivo).
5. Plugins e skills de terceiros (HyperFrames, Remotion, Higgsfield, superpowers…): instalar de novo pelo Claude Code.

## 2. Pasta pesada (HD externo ou Google Drive, ~26 GB)
Copie do PC antigo para os mesmos lugares:
- `videos-brutos\`
- `entrega videos\`
- de cada vídeo em `videos\`: `Brutos\`, `Renders\`, `_CLAUDE\midia\` e os vídeos/áudios dentro de `_CLAUDE\` (motion, câmera, legendas, som)
- `_ferramentas\perfis\*\referencias\` (vídeos de referência dos perfis)
- `assets\animacoes\`, `assets\linhas\`, `assets\letterings\`, `assets\ambientacoes\` (pacotes comprados, ~2 GB; o catálogo `assets\CATALOGO.md` e as miniaturas já vêm pelo Git)

Sem eles as ferramentas funcionam e o estado de todo vídeo está aqui; só não dá para re-renderizar um vídeo antigo.
Os quadros do hook forte (`videos\*\_CLAUDE\motion\hook_forte\quadros`, `comp`, `mascaras_*`) não precisam ser copiados: saem de novo com `_ferramentas\scripts\hook_forte.py`.

## 2b. Recorte na placa de vídeo (opcional, 26/11)
O recorte preciso (`hook_forte.py remascara`, modelo birefnet) roda na placa NVIDIA. No `.venv`:
`_ferramentas\.venv\Scripts\python.exe -m pip install "onnxruntime-gpu[cuda,cudnn]==1.25.1" "nvidia-cudnn-cu12==9.10.2.21"`
(antes, `pip uninstall onnxruntime`). Versões mais novas pedem CUDA 13 (driver ≥ 580) ou falham no cuDNN. Sem placa, o script roda no processador, só que mais devagar.

## 3. Atenção
- Os caminhos gravados usam `C:\Users\deuse\OneDrive\Documentos\edicao-video-ytb\`. Se o usuário do Windows no PC novo não for `johan`, peça ao Claude para ajustar.
- `LeiteZ/fluxo-de-edicao` (público) é só o fluxo genérico. **Nunca** dar push deste repositório nele: o remoto `publico` está travado para push.
