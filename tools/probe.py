"""Teste rápido: vozes pt-BR do edge-tts, geração de amostras e tentativa no Speechma."""
import asyncio, json, os, sys, subprocess, importlib.metadata as md

print("python", sys.version.split()[0])
for pkg in ("edge-tts", "numpy", "scipy", "opencv-python-headless", "pillow"):
    try:
        print(pkg, md.version(pkg))
    except Exception as e:
        print(pkg, "ERRO", e)
print(subprocess.run("ffmpeg -hide_banner -filters | grep -E ' ass '", shell=True, capture_output=True, text=True).stdout.strip() or "SEM libass")
print(subprocess.run("fc-list | grep -ci 'dejavu'", shell=True, capture_output=True, text=True).stdout.strip(), "fontes DejaVu")

import edge_tts

TEXTO = "Daqui a cinco bilhões e meio de anos, nesse planeta, uma criatura de seis patas vai acender o próprio corpo no escuro de uma caverna. E eu não escrevi nada disso."


async def main():
    vs = await edge_tts.list_voices()
    pt = [v for v in vs if v["Locale"].lower() == "pt-br"]
    print("VOZES pt-BR:")
    for v in pt:
        print("  ", v["ShortName"], v["Gender"])
    os.makedirs("out/voices", exist_ok=True)
    homens = [v["ShortName"] for v in pt if v["Gender"] == "Male"]
    for name in homens:
        try:
            await edge_tts.Communicate(TEXTO, name, rate="+0%", pitch="-2Hz").save(f"out/voices/{name}.mp3")
            print("amostra ok:", name, os.path.getsize(f"out/voices/{name}.mp3"), "bytes")
        except Exception as e:
            print("amostra FALHOU:", name, e)


asyncio.run(main())

# tentativa (melhor esforço) no Speechma, só para registrar se responde sem conta
try:
    import urllib.request
    req = urllib.request.Request("https://speechma.com/", headers={"User-Agent": "Mozilla/5.0"})
    r = urllib.request.urlopen(req, timeout=20)
    print("SPEECHMA site:", r.status)
except Exception as e:
    print("SPEECHMA site FALHOU:", e)
