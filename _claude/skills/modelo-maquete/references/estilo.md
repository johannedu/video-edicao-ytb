# Estilo Maquete: resumo de uma página

**Em uma frase:** maquete de mesa em papel creme, tinta marinho, nogueira e um único acento de latão; peões de madeira sem rosto, casinha de papel, e um documento que ganha nome e ✓ a cada item dito; a pessoa numa moldura de cantos redondos embaixo.

**Paleta (hex)**
| Uso | Cor |
|---|---|
| papel | `#F7F2E7` (sombra `#E9E1D1`) |
| mesa / fundo do palco | `#EFE8DC` · `#F4EFE6` → `#E7DFD0` |
| **tinta marinho** | `#1F2F4A` (suave `#4A5A74`) |
| telhado / parede | `#2A3A55` / `#F8F4EB` |
| nogueira / bordo | `#6E4A30` (escura `#4A3020`) / `#C29A6C` |
| **latão (único acento)** | `#B88E4E` · `#C9A05A` · claro `#E3C489` |
| luz quente da janela | `#FFD48A` |
| borda da moldura / linha de luz | `#24344F` / `#E9D3A6` |

**Fontes:** Sora 800 (títulos, frase-lição 112/88 px), Sora 700 (rótulos do documento), título do documento em **versal espaçada** (14 px de tracking), Manrope 600 (notas). Tracking ≥ −0,025em; nada condensado; nada abaixo de 28 px.

**Materiais:** papel rugosidade 0,86 + fibras; madeira torneada `MeshPhysical` rugosidade 0,5, clearcoat 0,35; latão metálico (`metalness 1`, `roughness 0.3`, env 1,15); vidro `#2C3445` rugosidade 0,18; selo de latão serrilhado e selo de cera marinho.

**Luz:** chave `#FFF3E2` 2,6 (sombra 4096, radius 9), hemisfério 1,05, fill frio `#E6EDF5` 0,42, `RoomEnvironment` 0,55; sombra de contato `#4A3725` 0,3.

**Câmera:** uma câmera para a mesa inteira (documento na origem, diorama em x = 100), focal 2400 px, `cy` 470–660 no palco (~1000 na tela cheia); movimentos 0,5–0,7 s ease-in-out; "respira" 4% + 1,4° em 7 s; "uau" final de 2–2,5 s (de cima para o frontal).

**Ritmo:** algo muda a cada 1,5–2,5 s; ✓ desenhado em 0,24 s; texto sobe por máscara em 0,36 s; "Espera." congela objetos e dessatura 50%.

**Moldura:** r 46, borda 2,5 px `#24344F`, sombra `0 30px 70px rgba(31,47,74,.22)`, x 40–1040 × y 780–1856, rosto em (540, 1230), escala 0,94.
**Legenda:** Sora 800 52 px branca, contorno 8 px, uma linha ≤ 800 px, y ≈ 1490; escondida na frase-lição.
**SFX:** 8 cues tonais, 0,18–0,30, ≥ 1,5 s entre si, gerados com ffmpeg; nenhum nos 2 primeiros s.

**NUNCA:** neon, partículas, grades genéricas, brilho atrás da pessoa, peão com rosto, qualquer marca (cartório, tribunal, banco), "Dr.", número de conselho, número não falado, nome da ferramenta, música de batida, coluna lateral estreita para a pessoa, mais de um acento de cor, texto abaixo de y 1540.
