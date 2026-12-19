# Norak — Simulei um Planeta por 5,5 Bilhões de Anos

Vídeo longo no estilo "simulei um planeta", 100% renderizado por código (Python + ffmpeg) no GitHub Actions.
Nada é gerado por IA de imagem: planeta, células, recife, florestas e HUD são desenhados proceduralmente.

- `norak/roteiro.py` — roteiro completo (17 capítulos, narração + planos)
- `norak/planet.py` — globo pixelado com eras (lava, mar roxo, ferrugem, vegetação, gelo)
- `norak/scenes.py` — células, recife, terra firme, noite/caverna
- `norak/hud.py` — HUD (ano, espécies, velocidade, placar, roleta da catástrofe)
- `norak/audio.py` — trilha e efeitos sintetizados + mixagem com ducking
- `norak/tts.py` — narração (edge-tts, voz masculina pt-BR) + legendas .ass
- `norak/build.py` — monta um capítulo
- `.github/workflows/` — `smoke.yml` (teste rápido), `render.yml` (capítulos em paralelo + vídeo final)

Para renderizar: edite `triggers/render.json` e faça commit.
