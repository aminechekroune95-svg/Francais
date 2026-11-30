# Audio d'une fiche : paragraphe par paragraphe (voix Rémy, -5 %), pauses régulières, volume normalisé.
import asyncio, os, sys, re, hashlib, subprocess, numpy as np, edge_tts
V = "fr-FR-RemyMultilingualNeural"; RATE = "-5%"; SR = 24000
C = '/home/claude/ll/clips_fiches'; os.makedirs(C, exist_ok=True)
async def tts(t, sem):
    out = f"{C}/{hashlib.md5((t+RATE).encode()).hexdigest()[:14]}.mp3"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    async with sem:
        for k in range(6):
            try:
                c = edge_tts.Communicate(t, V, rate=RATE, proxy=os.environ["HTTPS_PROXY"]); await c.save(out)
                if os.path.getsize(out) > 1000: return out
            except Exception: await asyncio.sleep(2 + 3 * k)
    raise RuntimeError(t[:50])
def dec(p):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)
    i = np.where(np.abs(x) > 10 ** (-45 / 20))[0]
    return x[max(0, i[0] - 480):min(len(x), i[-1] + 1440)] if len(i) else x
async def main(src, dst, title, track):
    paras = [re.sub(r'\s+', ' ', p).strip() for p in open(src, encoding='utf-8').read().split('\n\n') if p.strip()]
    sem = asyncio.Semaphore(4); clips = await asyncio.gather(*[tts(p, sem) for p in paras])
    parts = [np.zeros(int(.3 * SR), np.float32)]
    for i, c in enumerate(clips):
        parts.append(dec(c)); parts.append(np.zeros(int((1.0 if i == 0 else .7) * SR), np.float32))
    a = np.concatenate(parts); raw = dst + '.f32'; a.tofile(raw)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', str(SR), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '56k', '-id3v2_version', '3', '-metadata', f'title={title}',
                    '-metadata', 'artist=Bac de français', '-metadata', f'track={track}', dst], check=True)
    os.remove(raw); print(dst, f"{len(a)/SR/60:.1f} min")
args = sys.argv[1:]
asyncio.run(main(*args))
