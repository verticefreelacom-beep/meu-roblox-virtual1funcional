# BLACK STORE Blender + Remotion

Projeto pra repo privado `felipedudxzyy-hub/Pc-virtual-` (GitHub Actions, 4 CPU/16GB, sem GPU).

## Subir
1. Descompacte o zip na raiz do repo (ou numa pasta e ajuste caminhos no workflow).
2. Commit + push. O workflow fica em `.github/workflows/blender-render.yml`.
3. GitHub → Actions → "Blender BLACK STORE Render" → Run workflow (samples 32).
4. Ao terminar, baixe o artifact `black-store-blender-mp4`. Frames PNG ficam nos artifacts `frames-*`.

## Cena
`scene.py` procedural: logo BLACK STORE texto 3D extrudado, 5 discos de produto
(Robux/Nitro/Game Pass/Steam/Streaming) orbitando, partículas, luzes, câmera
travelling/orbital, 1080x1920, 30fps, 600 frames (20s), Cycles CPU + denoiser.

## Remotion (montagem final)
Use o MP4/PNGs como fundo no Video Studio existente
(`~/workspace/black-store-video-studio`) e adicione tipografia, SFX e CTA
`discord.gg/C7zBtjmQCB` por cima. Não publique sem autorização do dono.

## Limitações honestas
- Repo privado: minutos Actions grátis limitados/mês; 600 frames Cycles CPU pode
  consumir boa parte. Comece com samples 16 ou teste 60 frames editando TOTAL.
- Sem GPU: Cycles CPU é lento; Eevee headless no Actions é instável, por isso Cycles.
- Cena não foi renderizada localmente (Blender não instalado na máquina da Muse);
  sintaxe Python conferida, render real só no Actions.
