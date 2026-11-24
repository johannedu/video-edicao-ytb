# Instala no PC novo o que fica fora desta pasta: skills do Claude Code e memória do projeto.
# Rodar uma vez, de dentro da pasta edicao-video-ytb, depois do git clone:
#   powershell -ExecutionPolicy Bypass -File .\instalar-no-pc-novo.ps1
$raiz = $PSScriptRoot
$skills = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force $skills | Out-Null

# skills de edição (edit, edit-*) e skills extras (reel, reels-de-teste, modelo-maquete, modelo-narrador, modelo-animacao-3d)
foreach ($pasta in @("_ferramentas\skills", "_claude\skills")) {
    Get-ChildItem (Join-Path $raiz $pasta) -Directory | ForEach-Object {
        Copy-Item $_.FullName (Join-Path $skills $_.Name) -Recurse -Force
        Write-Host "skill: $($_.Name)"
    }
}

# memória do projeto (o nome da pasta segue o caminho do projeto)
$slug = ($raiz -replace '[:\\/ ]', '-')
$mem = Join-Path $env:USERPROFILE ".claude\projects\$slug\memory"
New-Item -ItemType Directory -Force $mem | Out-Null
Copy-Item (Join-Path $raiz "_claude\memoria\*") $mem -Force
Write-Host "memória: $mem"

# Python das ferramentas
python -m pip install numpy opencv-python requests
Write-Host "Pronto. Falta: ffmpeg no PATH, Node (HyperFrames), ELEVENLABS_API_KEY e as pastas pesadas (ver LEIA-PC-NOVO.md)."
