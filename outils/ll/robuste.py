# Choix robuste : chaque variante est synthétisée 3 fois ; on garde celle qui passe le plus souvent au bon mètre.
import asyncio, os, sys, json, hashlib, unicodedata
import edge_tts
sys.path.insert(0, '/home/claude/ll/tools'); from phon import phon
from poemes import POEMES
from diction import voix, feminin
V = "fr-FR-RemyMultilingualNeural"; RATE = "-12%"; TAKES = 3
VOY = set("aeiouyɛɔəøœɑɐɨɜʊɪæʌɒ"); BAD = set("ɹrŋðθæ")
def nsyl(ipa): return sum(1 for ch in unicodedata.normalize('NFD', ipa) if ch in VOY)
D = '/home/claude/ll/clips3'; os.makedirs(D, exist_ok=True)
async def tts(text, take, sem):
    out = f"{D}/{hashlib.md5(f'{text}|{RATE}|{take}'.encode()).hexdigest()[:12]}.mp3"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    async with sem:
        for k in range(6):
            try:
                c = edge_tts.Communicate(text, V, rate=RATE, boundary="WordBoundary", proxy=os.environ["HTTPS_PROXY"])
                a = bytearray()
                async for ch in c.stream():
                    if ch["type"] == "audio": a += ch["data"]
                if len(a) > 1000: open(out, 'wb').write(a); return out
            except Exception: await asyncio.sleep(2 + 3 * k)
    raise RuntimeError(text)
ORDER = [('ee', 'nat'), ('eu', 'nat'), ('ee', 'eu'), ('eu', 'eu')]
async def main(keys):
    sem = asyncio.Semaphore(5); cand = {}
    for k in keys:
        n = POEMES[k]['debut']
        for st in POEMES[k]['strophes']:
            for l, m in st:
                vs = []
                for fv, iv in ORDER:
                    t = voix(l, fv, iv)
                    if t not in vs: vs.append(t)
                cand[(k, n)] = (l, m, vs); n += 1
    allj = [(t, i) for (l, m, vs) in cand.values() for t in vs for i in range(TAKES)]
    paths = await asyncio.gather(*[tts(t, i, sem) for t, i in allj])
    P = dict(zip(allj, paths))
    res = json.load(open('choix2.json')) if os.path.exists('choix2.json') else {}
    for (k, n), (l, m, vs) in cand.items():
        lo = m; hi = m + (1 if feminin(l) else 0); best = None; lines = []
        for t in vs:
            ok = 0; det = []
            for i in range(TAKES):
                ip = phon(P[(t, i)]); c = nsyl(ip); bad = bool(BAD & set(ip.split()))
                ok += (lo <= c <= hi and not bad); det.append(f"{c}{'L' if bad else ''}")
            lines.append((ok, t, det))
            if best is None or ok > best[0]: best = (ok, t)
        res[f"{k}:{n}"] = best[1]
        flag = '✓' if best[0] == TAKES else ('~' if best[0] else '✗')
        print(f"{flag} {k[:8]} v{n:<2} {best[0]}/{TAKES} {best[1][:60]}")
        if best[0] < TAKES:
            for ok, t, det in lines: print(f"        {ok}/{TAKES} {','.join(det):9s} {t[:60]}")
    json.dump(res, open('choix2.json', 'w'), ensure_ascii=False, indent=1)
asyncio.run(main(sys.argv[1:] or list(POEMES)))
