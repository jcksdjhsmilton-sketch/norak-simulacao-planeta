"""Compara vozes pt-BR masculinas gratuitas e sem conta. Gera amostras mp3."""
import asyncio, os, subprocess, sys, traceback
import numpy as np

TXT = ("Daqui a cinco bilhões e meio de anos, nesse planeta, uma criatura de seis patas vai acender o próprio corpo "
       "no escuro de uma caverna. A luz é azul. E o resto do bando vai responder, um por um, acendendo também.")
OUT = "out/voices"
os.makedirs(OUT, exist_ok=True)


def mp3(wav, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-b:a", "128k", f"{OUT}/{name}.mp3"], check=True)
    print("OK", name, os.path.getsize(f"{OUT}/{name}.mp3"), "bytes", flush=True)


# 1) Kokoro (Apache-2.0, roda na CPU)
try:
    import soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="p")
    for v in ("pm_alex", "pm_santa"):
        for spd in (0.92,):
            ch = [np.asarray(a) for _, _, a in pipe(TXT, voice=v, speed=spd)]
            sf.write(f"/tmp/{v}.wav", np.concatenate(ch), 24000)
            mp3(f"/tmp/{v}.wav", f"kokoro_{v}")
except Exception:
    print("KOKORO FALHOU"); traceback.print_exc()

# 2) Piper (offline, voz masculina pt-BR)
try:
    base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium"
    for ext in (".onnx", ".onnx.json"):
        subprocess.run(["curl", "-sL", "-o", f"/tmp/faber{ext}", base + ext], check=True)
    p = subprocess.run([sys.executable, "-m", "piper", "-m", "/tmp/faber.onnx", "-f", "/tmp/faber.wav"], input=TXT.encode(), capture_output=True)
    print(p.stderr.decode()[-300:])
    mp3("/tmp/faber.wav", "piper_faber")
except Exception:
    print("PIPER FALHOU"); traceback.print_exc()

# 3) Edge (a que eu usei antes) só para comparar
try:
    import edge_tts
    asyncio.run(edge_tts.Communicate(TXT, "pt-BR-AntonioNeural", rate="-6%", pitch="-4Hz").save(f"{OUT}/edge_antonio.mp3"))
    print("OK edge_antonio")
except Exception:
    print("EDGE FALHOU"); traceback.print_exc()
