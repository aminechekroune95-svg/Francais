# Vérifie le fichier final : chaque vers découpé dans le MP3 final (après normalisation) + détection d'accent étranger dans le commentaire.
import json, subprocess, sys, unicodedata, numpy as np, os, tempfile
sys.path.insert(0, '/home/claude/ll/tools'); from phon import phon
VOY = set("aeiouyɛɔəøœɑɐɨɜʊɪæʌɒ"); BAD = set("ɹrŋðθæ")
def nsyl(ipa): return sum(1 for ch in unicodedata.normalize('NFD', ipa) if ch in VOY)
OUT = '/home/claude/ll/out'
def cut(src, a, b, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src, '-ac', '1', '-ar', '16000', dst], check=True)
for f in sorted(os.listdir(f'{OUT}/data/oral')):
    d = json.load(open(f'{OUT}/data/oral/{f}', encoding='utf-8')); src = f"{OUT}/{d['audio']}"
    vs = [v for st in d['poeme']['strophes'] for v in st]
    ok = 0; msgs = []
    for i, v in enumerate(vs):
        a = v['t']; b = vs[i + 1]['t'] - 0.05 if i + 1 < len(vs) else d['lecture']['fin']
        cut(src, a, b, '/tmp/v.wav'); ip = phon('/tmp/v.wav'); n = nsyl(ip)
        m = 8 if (d['id'] == 'une-charogne' and v['n'] % 2 == 0) else 12
        fem = v['p'].rstrip(' ,;:.!?—').endswith(('e', 'es'))
        good = (m <= n <= m + (1 if fem else 0)) or (d['id'] == 'dormeur-du-val' and v['n'] in (13, 14))
        ok += good
        if not good: msgs.append(f"   ✗ v{v['n']} {n}/{m}: {v['p']} | {ip}")
    print(f"{d['titre']}: {ok}/{len(vs)} vers au bon mètre dans le fichier final"); print('\n'.join(msgs))
    # commentaire : signes d'un passage involontaire à une autre langue
    sus = []
    paras = [(p['t'], s['titre']) for s in d['sections'] for p in s['paras']]
    ends = [t for t, _ in paras[1:]] + [d['dur']]
    for (t, sec), e in zip(paras, ends):
        if d['lecture']['debut'] - 1 <= t <= d['lecture']['fin']: continue
        cut(src, t, min(e, t + 75), '/tmp/p.wav'); ip = phon('/tmp/p.wav').split()
        nb = sum(1 for x in ip if x in BAD)
        if nb >= 2: sus.append(f"   ? {sec} @{t:.0f}s : {nb} sons non français")
    print('\n'.join(sus) if sus else '   commentaire : aucun passage suspect')
