# Construit, pour chaque lecture linéaire : l'audio (commentaire + lecture du poème), les chapitres,
# les temps de chaque vers et de chaque paragraphe, et le JSON lu par le site.
import asyncio, os, re, sys, json, hashlib, subprocess, html, unicodedata
import numpy as np, edge_tts
sys.path.insert(0, '/home/claude/ll/tools'); from phon import phon
from poemes import POEMES
from diction import voix, affichage, feminin, split_enj

V = "fr-FR-RemyMultilingualNeural"; RATE_POEM = "-12%"; RATE_COM = "-5%"; SR = 24000
CLIPS = '/home/claude/ll/clips2'; os.makedirs(CLIPS, exist_ok=True)
OUT = '/home/claude/ll/out'
CHOIX = json.load(open('choix2.json', encoding='utf-8'))
UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sources', 'oral') + '/'
LL = [
 dict(id="ma-boheme", num=1, src="Ma_Boh_me.txt", auteur="Arthur Rimbaud", oeuvre="Cahier de Douai", annee="1870"),
 dict(id="cabaret-vert", num=2, src="Au_Cabaret-Vert.txt", auteur="Arthur Rimbaud", oeuvre="Cahier de Douai", annee="1870"),
 dict(id="dormeur-du-val", num=3, src="Le_Dormeur_du_val.txt", auteur="Arthur Rimbaud", oeuvre="Cahier de Douai", annee="1870"),
 dict(id="une-charogne", num=4, src="Une_charogne.txt", auteur="Charles Baudelaire", oeuvre="Les Fleurs du mal", annee="1857"),
]
# Retouches de prononciation dans le commentaire (mots cités pour leur diérèse).
COM_VOIX = {"une-charogne": [("« passion » rime avec « infection »", "« passiyon » rime avec « infecsiyon »")]}
P = dict(para=0.65, section=1.15, head=0.6, lire=0.9, titre=1.1, apres_poeme=1.6,
         fin_phrase=0.75, fin_pv=0.55, strophe=1.2, debut=0.35, fin=1.0)
VOY = set("aeiouyɛɔəøœɑɐɨɜʊɪæʌɒ"); BAD = set("ɹrŋðθæ")
def nsyl(ipa): return sum(1 for ch in unicodedata.normalize('NFD', ipa) if ch in VOY)

async def tts(text, rate, words=False, sem=None, take=0):
    key = hashlib.md5(f"{text}|{rate}|{int(words)}|{take}".encode()).hexdigest()[:14]
    mp3, meta = f"{CLIPS}/{key}.mp3", f"{CLIPS}/{key}.json"
    if os.path.exists(mp3) and os.path.exists(meta) and os.path.getsize(mp3) > 1000:
        return mp3, json.load(open(meta))
    async with sem:
        for k in range(6):
            try:
                c = edge_tts.Communicate(text, V, rate=rate, boundary="WordBoundary" if words else "SentenceBoundary",
                                         proxy=os.environ["HTTPS_PROXY"])
                audio = bytearray(); b = []
                async for ch in c.stream():
                    if ch["type"] == "audio": audio += ch["data"]
                    elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                        b.append([ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]])
                if len(audio) < 1000: raise RuntimeError("audio vide")
                open(mp3, 'wb').write(audio); json.dump(b, open(meta, 'w'), ensure_ascii=False)
                return mp3, b
            except Exception as e:
                print("  retry", k, str(e)[:80], flush=True); await asyncio.sleep(2 + 3 * k)
    raise RuntimeError("TTS KO: " + text[:60])

def normalise(mp3):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '24000',
                    '-c:a', 'libmp3lame', '-b:a', '64k', '/tmp/_norm.mp3'], check=True)
    return '/tmp/_norm.mp3'

def decode(mp3):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    thr = 10 ** (-45 / 20); idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x, 0.0
    a = max(0, idx[0] - int(0.02 * SR)); z = min(len(x), idx[-1] + int(0.06 * SR))
    return x[a:z], a / SR


GROUPES = {"dormeur-du-val": [(13, 14)]}   # rejet « Tranquille. » : lu dans l'élan du vers précédent
def pause_apres(v, vers_list, poem):
    if v is vers_list[-1]: return P['apres_poeme']
    body, enj = split_enj(v['l'])
    fin_strophe = any(v['n'] == poem['debut'] + sum(len(s) for s in poem['strophes'][:k + 1]) - 1 for k in range(len(poem['strophes'])))
    if enj == '>>': return 0.6
    if fin_strophe: return P['strophe']
    if enj == '>': return 0.32
    t = body.rstrip()
    if t.endswith(('.', '!', '?', '—')): return P['fin_phrase']
    if t.endswith((';', ':')): return P['fin_pv']
    return 0.42

def parse_script(path, poem):
    t = open(path, encoding='utf-8').read().replace('\r', '')
    ps = [re.sub(r'\s+', ' ', p.strip()) for p in re.split(r'\n\s*\n', t) if p.strip()]
    i_lire = next(i for i, p in enumerate(ps) if p.startswith('Je vais maintenant lire'))
    skip = (1 if poem['lu_titre'] else 0) + len(poem['strophes'])
    intro, lire, rest = ps[:i_lire], ps[i_lire], ps[i_lire + 1 + skip:]
    assert len(rest[0].split()) > 15, rest[0]
    mv = re.compile(r'^(Premier|Deuxième|Second|Troisième|Quatrième|Cinquième) mouvement\s*:\s*(.+?)\.?$')
    secs = [dict(titre="Introduction", court="Intro", paras=intro)]
    secs.append(dict(titre="Lecture du texte", court="Lecture", paras=[lire], lecture=True))
    cur = dict(titre="Problématique et plan", court="Problématique", paras=[]); secs.append(cur); k = 0
    for p in rest:
        m = mv.match(p)
        if m:
            k += 1; cur = dict(titre=f"Mouvement {k}", court=f"M{k}", sous=m.group(2).rstrip('.'), head=p, paras=[]); secs.append(cur)
        elif p.startswith('Pour conclure'):
            cur = dict(titre="Conclusion", court="Conclusion", paras=[p]); secs.append(cur)
        else:
            cur['paras'].append(p)
    return secs

def para_html(p):
    h = html.escape(p, quote=False)
    h = re.sub(r'«\s?(.+?)\s?»', lambda m: '<q>' + m.group(1) + '</q>', h)
    h = re.sub(r'^((?:Au|Aux|Des|Dès|Du|Dans)\s(?:[^,:.]{0,40}?\s)?vers[^,:.]{0,45}?)(,|:)', r'<b>\1</b>\2', h)
    return h

def chunks_of(poem, key):
    """Groupes de vers lus d'une traite : on coupe après . ! ? ; : en fin de vers ou en fin de strophe (sauf >>)."""
    out = []; n = poem['debut']; cur = []
    for si, st in enumerate(poem['strophes']):
        for li, (l, m) in enumerate(st):
            body, enj = split_enj(l)
            txt = CHOIX.get(f"{key}:{n}") or voix(l)
            last_in_st = li == len(st) - 1
            cur.append(dict(n=n, l=l, m=m, txt=txt, fem=feminin(l)))
            end_punct = re.search(r'[.!?;:—]\s*$', body.replace('(e)', 'e'))
            if (end_punct and enj == '') or (last_in_st and enj != '>>'):
                if last_in_st and enj != '>>': pause = P['strophe']
                elif re.search(r'[.!?]\s*—?\s*$', body): pause = P['fin_phrase']
                else: pause = P['fin_pv']
                out.append(dict(vers=cur, pause=pause)); cur = []
            n += 1
    if cur: out.append(dict(vers=cur, pause=P['strophe']))
    out[-1]['pause'] = P['apres_poeme']
    return out

async def build(ll, sem):
    poem = POEMES[ll['id']]; secs = parse_script(UP + ll['src'], poem)
    fixes = COM_VOIX.get(ll['id'], [])
    def com_txt(p):
        for a, b in fixes: p = p.replace(a, b)
        return p
    # 1) synthèses
    jobs = []
    for s in secs:
        if 'head' in s: jobs.append(tts(com_txt(s['head']), RATE_COM, False, sem))
        for p in s['paras']: jobs.append(tts(com_txt(p), RATE_COM, False, sem))
    chs = chunks_of(poem, ll['id'])
    for c in chs:
        c['text'] = ' '.join(v['txt'] for v in c['vers'])
        jobs.append(tts(c['text'], RATE_POEM, True, sem))
    if poem['lu_titre']: jobs.append(tts(poem['lu_titre'], RATE_POEM, False, sem))
    await asyncio.gather(*jobs)
    # 2) montage
    buf = [np.zeros(int(P['debut'] * SR), np.float32)]; pos = [len(buf[0])]
    def add(x): buf.append(x); pos[0] += len(x)
    def sil(s): add(np.zeros(int(s * SR), np.float32))
    def now(): return pos[0] / SR
    chap, data_secs, verses = [], [], {}
    report = []
    for si, s in enumerate(secs):
        if si > 0: sil(P['section'])
        ds = dict(titre=s['titre'], court=s['court'], paras=[])
        if 'sous' in s: ds['sous'] = s['sous']
        chap.append(dict(t=round(now(), 2), court=s['court'], titre=s['titre'] + (' — ' + s['sous'] if 'sous' in s else '')))
        ds['t'] = chap[-1]['t']
        if 'head' in s:
            x, _ = decode((await tts(com_txt(s['head']), RATE_COM, False, sem))[0]); add(x); sil(P['head'])
        for pi, p in enumerate(s['paras']):
            if pi > 0: sil(P['para'])
            t0 = now(); x, _ = decode((await tts(com_txt(p), RATE_COM, False, sem))[0]); add(x)
            ds['paras'].append(dict(h=para_html(p), t=round(t0, 2)))
        if s.get('lecture'):
            sil(P['lire']); lecture_debut = now()
            if poem['lu_titre']:
                x, _ = decode((await tts(poem['lu_titre'], RATE_POEM, False, sem))[0]); add(x); sil(P['titre'])
            vers_list = [v for c in chs for v in c['vers']]
            grp = GROUPES.get(ll['id'], [])
            i = 0
            while i < len(vers_list):
                v = vers_list[i]
                g = next((gg for gg in grp if gg[0] == v['n']), None)
                if g:   # groupe lu d'une traite (vérifié), temps des vers par alignement des mots
                    vs = [w for w in vers_list if g[0] <= w['n'] <= g[1]]
                    text = ' '.join(w['txt'] for w in vs)
                    lo = sum(w['m'] for w in vs); hi = lo + sum(w['fem'] for w in vs); pick = None
                    for take in range(3):
                        mp3, bounds = await tts(text, RATE_POEM, True, sem, take)
                        ip = phon(mp3); n_ = nsyl(ip); bad = bool(BAD & set(ip.split()))
                        if lo <= n_ <= hi and not bad: pick = (mp3, bounds, n_); break
                    assert pick, ('groupe KO', ll['id'], g)
                    mp3, bounds, n_ = pick; x, lead = decode(mp3); t0 = now()
                    starts, acc = [], 0
                    for w in vs: starts.append(acc); acc += len(w['txt']) + 1
                    first = {}; cur = 0
                    for (off, dur_, wd) in bounds:
                        p_ = text.find(wd, cur)
                        if p_ < 0: continue
                        vi = max(k for k, s0 in enumerate(starts) if s0 <= p_)
                        first.setdefault(vi, off - lead); cur = p_ + len(wd)
                    for k, w in enumerate(vs): verses[w['n']] = round(t0 + max(0, first.get(k, 0)), 2)
                    add(x); last = vs[-1]; report.append((vs[0]['n'], last['n'], n_, lo, hi, False, 'groupe'))
                    i += len(vs)
                else:   # vers lu seul : meilleure de 3 prises au bon mètre
                    lo, hi = v['m'], v['m'] + int(v['fem']); pick = None; tried = []; best = (-1, None)
                    for take in range(5):
                        mp3, _ = await tts(v['txt'], RATE_POEM, False, sem, take)
                        sc = 0
                        for ip in (phon(mp3), phon(normalise(mp3))):
                            n_ = nsyl(ip); sc += (lo <= n_ <= hi and not (BAD & set(ip.split())))
                        tried.append(sc)
                        if sc > best[0]: best = (sc, mp3)
                        if sc == 2: pick = mp3; break
                    if not pick and best[0] >= 1: pick = best[1]
                    x, _ = decode(pick or mp3); verses[v['n']] = round(now(), 2); add(x)
                    report.append((v['n'], v['n'], n_ if pick else -1, lo, hi, False, '' if pick else f'KO {tried}'))
                    last = v; i += 1
                sil(pause_apres(last, vers_list, poem))
            lecture_fin = now() - P['apres_poeme'] + 0.3
            ds['poeme'] = True
        data_secs.append(ds)
    sil(P['fin'])
    audio = np.concatenate(buf); dur = len(audio) / SR
    raw = f"/tmp/{ll['id']}.f32"; audio.astype(np.float32).tofile(raw)
    name = f"{ll['num']:02d}-{ll['id']}.mp3"; dst = f"{OUT}/audio/oral/{name}"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw,
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '64k',
                    '-id3v2_version', '3', '-metadata', f"title=LL {ll['num']} · {poem['titre']}",
                    '-metadata', 'artist=Bac de français', '-metadata', 'album=Oral — lectures linéaires',
                    '-metadata', f"track={ll['num']}", dst], check=True)
    # poème pour l'affichage
    strophes = []; n = poem['debut']
    for st in poem['strophes']:
        rows = []
        for l, m in st:
            h, plain, enj = affichage(l); rows.append(dict(n=n, h=h, p=plain, t=verses.get(n), enj=enj)); n += 1
        strophes.append(rows)
    prob = next((re.sub(r'^.*?(?=Nous nous demanderons)', '', p) for s in secs for p in s['paras'] if 'nous demanderons' in p.lower()), '')
    js = dict(id=ll['id'], num=ll['num'], titre=poem['titre'], sous_titre=poem['sous_titre'], auteur=ll['auteur'],
              oeuvre=ll['oeuvre'], annee=ll['annee'], audio=f"audio/oral/{name}", dur=round(dur, 1),
              chapitres=chap, lecture=dict(debut=round(lecture_debut, 2), fin=round(lecture_fin, 2)),
              poeme=dict(premier_vers=poem['debut'], strophes=strophes),
              essentiel=dict(problematique=prob, mouvements=[s.get('sous', '') for s in secs if 'sous' in s]),
              sections=data_secs)
    json.dump(js, open(f"{OUT}/data/oral/{ll['id']}.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    words = sum(len(p.split()) for s in secs for p in s['paras'] + ([s['head']] if 'head' in s else []))
    print(f"\n#### LL{ll['num']} {poem['titre']}: {dur/60:.1f} min ; lecture {lecture_fin-lecture_debut:.0f} s ; commentaire {words} mots")
    for c in chap: print(f"   {c['t']:7.1f}s  {c['titre']}")
    for a, b, n_, lo, hi, bad, ip in report:
        if n_ < 0 or a != b: print(f"   {'✗' if n_ < 0 else '✓'} v{a}-{b}: {n_} syll. (attendu {lo}-{hi}) {ip}")
    print(f"   vers vérifiés : {sum(1 for r in report if r[2] >= 0)}/{len(report)} lectures au bon mètre")
    return js

async def main(ids):
    sem = asyncio.Semaphore(4)
    for ll in LL:
        if not ids or ll['id'] in ids: await build(ll, sem)
asyncio.run(main(sys.argv[1:]))
