#!/usr/bin/env python3
"""Construit le site à partir des données : data/catalogue.json, data/ecrit/douai.json, sw.js, index.html,
fiches/oral/*.md (pour NotebookLM). Lancer depuis la racine du dépôt : python3 outils/build_site.py"""
import json, os, re, hashlib, html, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)

def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout.strip()
    return round(float(out), 1)
def mo(paths): return round(sum(os.path.getsize(p) for p in paths) / 1e6)
def hm(s):
    m = round(s / 60)
    return f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} min"
def strip(h): return re.sub(r'<[^>]+>', '', h)

# ---------- écrit : Cahier de Douai ----------
douai = json.load(open('data/ecrit/douai.json', encoding='utf-8'))
F = [f for f in douai['fiches'] if f.get('src') != 'md']   # les fiches issues du Markdown sont reconstruites à chaque fois
douai['fiches'] = F
# fiches Markdown ajoutées depuis (dans fiches/ecrit/douai/, avec leur audio « NN-<id>.mp3 ») : on les intègre
sys.path.insert(0, 'outils'); from md import md2html, inline
connus = {f['id'] for f in F}
for fn in sorted(os.listdir('fiches/ecrit/douai')):
    fid = fn[:-3]
    if not fn.endswith('.md') or fid in connus: continue
    raw = open('fiches/ecrit/douai/' + fn, encoding='utf-8').read()
    first, rest = raw.split('\n', 1)
    first = first.lstrip('# ').strip(); tag, ttl = [x.strip() for x in first.split('—', 1)]
    m = re.match(r'\s*\*(.+?)\*\s*\n', rest); sub = m.group(1).strip() if m else ''
    if m: rest = rest[m.end():]
    body = md2html(rest)
    aud = next(a for a in os.listdir('audio/ecrit/douai') if a.endswith('-' + fid + '.mp3'))
    court = {'11-lettres-de-rimbaud': 'Les lettres de Rimbaud', '12-prefaces-et-regards': 'Préfaces et regards'}.get(fid, strip(inline(ttl)).split(' : ')[0].capitalize())
    entry = dict(id=fid, tag=inline(tag), title=inline(ttl), plainTitle=tag.capitalize().replace('Fiche', 'Fiche') + ' · ' + court,
                 sub=inline(sub), kind='poeme' if fid.startswith('p') else 'transversal', body=body, audio=aud, dur=0,
                 plain=re.sub(r'<[^>]+>', ' ', body).lower(), src='md')
    pos = next((i for i, f in enumerate(F) if f['kind'] == 'poeme'), len(F)) if entry['kind'] == 'transversal' else len(F)
    F.insert(pos, entry); connus.add(fid)
p_douai = []
for f in F:
    lab, _, ttl = f['plainTitle'].partition(' · ')
    audio = 'audio/ecrit/douai/' + f['audio']
    p_douai.append(dict(id=f['id'], label=lab, titre=ttl or lab, tag=strip(f['tag']), titreHTML=f['title'], sub=f['sub'],
                        audio=audio, dur=dur(audio), href='#/ecrit/douai/' + f['id'], album='Écrit · Cahier de Douai'))
for f, p in zip(F, p_douai): f['dur'] = p['dur']
json.dump(douai, open('data/ecrit/douai.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- oral : lectures linéaires ----------
ORDRE = ['ma-boheme', 'cabaret-vert', 'dormeur-du-val', 'une-charogne']
FICHE_DU_POEME = {'ma-boheme': 'p22-ma-boheme', 'cabaret-vert': 'p18-au-cabaret-vert', 'dormeur-du-val': 'p17-le-dormeur-du-val'}
p_oral = []
os.makedirs('fiches/oral', exist_ok=True)
for lid in ORDRE:
    path = f'data/oral/{lid}.json'
    d = json.load(open(path, encoding='utf-8'))
    d['mots'] = sum(len(strip(p['h']).split()) for s in d['sections'] for p in s['paras'] if not s.get('poeme'))
    d['dur'] = dur(d['audio'])
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    nm = len(d['essentiel']['mouvements'])
    p_oral.append(dict(id=lid, label=f"LL {d['num']}", titre=d['titre'], tag=f"Texte {d['num']} · {d['auteur'].split()[-1]}",
                       sub=f"{d['oeuvre']} · {nm} mouvements · lecture {int((d['lecture']['fin']-d['lecture']['debut'])//60)}:{int((d['lecture']['fin']-d['lecture']['debut'])%60):02d}",
                       audio=d['audio'], dur=d['dur'], href='#/oral/' + lid, album='Oral · Lectures linéaires',
                       data=path, chapitres=d['chapitres']))
    # version Markdown (NotebookLM)
    md = [f"# Lecture linéaire {d['num']} — {d['titre']}", '', f"*{d['auteur']}, {d['oeuvre']} ({d['annee']})*", '',
          '## Le texte — partition de lecture', '',
          'Légende : **e** en gras = e muet à prononcer · « · » = diérèse · « ‿ » = liaison · ↪ = enjambement · [crochets] = rejet.', '']
    for st in d['poeme']['strophes']:
        for v in st:
            t = v['h'].replace('<b class="em">e</b>', '**e**').replace('<i class="di">·</i>', '·').replace('<i class="li">‿</i>', '‿')
            t = t.replace('<u class="rj">', '[').replace('</u>', ']')
            t = re.sub(r'\s*<i class="en"[^>]*>↪</i>', ' ↪', t)
            md.append(f"{v['n']}. {strip(t)}  ")
        md.append('')
    md += ['## Problématique', '', d['essentiel']['problematique'], '', '## Mouvements', '']
    md += [f"{i+1}. {m}" for i, m in enumerate(d['essentiel']['mouvements'])] + ['', '## Mon explication', '']
    for s in d['sections']:
        md += [f"### {s['titre']}" + (f" — {s['sous']}" if s.get('sous') else ''), '']
        for p in s['paras']:
            md += [html.unescape(strip(p['h'].replace('<q>', '« ').replace('</q>', ' »'))), '']
    open(f"fiches/oral/{d['num']:02d}-{lid}.md", 'w', encoding='utf-8').write('\n'.join(md))

# ---------- oral, 2e partie : pages simples (Markdown → HTML) ----------
p_oral2 = []
for fn in sorted(os.listdir('fiches/oral')):
    if 'partie-2' not in fn: continue
    raw = open('fiches/oral/' + fn, encoding='utf-8').read()
    first, rest = raw.split('\n', 1)
    m = re.match(r'\s*\*(.+?)\*\s*\n', rest); sub = m.group(1).strip() if m else ''
    if m: rest = rest[m.end():]
    pid = 'presentation-douai'; audio = 'audio/oral/05-presentation-douai.mp3'
    page = dict(id=pid, kicker='Oral · 2ᵉ partie · œuvre choisie', titre=first.lstrip('# ').split('—', 1)[1].strip(),
                sub=inline(sub), body=md2html(rest), audio=audio, dur=dur(audio))
    json.dump(page, open(f'data/oral/p2-{pid}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    p_oral2.append(dict(id=pid, label='Oral · 2ᵉ partie', titre='Présenter le Cahier de Douai', tag='2ᵉ partie · œuvre choisie',
                        titreHTML='Présenter le <em>Cahier de Douai</em>', sub='Présentation modèle (3 min) + 10 questions d\'entretien',
                        audio=audio, dur=page['dur'], href='#/oral2/' + pid, album='Oral · 2ᵉ partie', data=f'data/oral/p2-{pid}.json'))

liste = json.load(open('data/liste.json', encoding='utf-8')) if os.path.exists('data/liste.json') else None
cat = dict(
  groupes=dict(douai=dict(label=f"Écrit · Cahier de Douai ({len(p_douai)} fiches)", mo=mo([p['audio'] for p in p_douai])),
               oral=dict(label=f"Oral · lectures linéaires ({len(p_oral)})", mo=mo([p['audio'] for p in p_oral])),
               oral2=dict(label="Oral · 2ᵉ partie : présenter l'œuvre", mo=mo([p['audio'] for p in p_oral2]))),
  pistes=dict(douai=p_douai, oral=p_oral, oral2=p_oral2),
  ecrit=dict(intro="Dissertation sur œuvre : une œuvre par objet d'étude. Chaque fiche a son audio.",
             oeuvres=[dict(id='douai', statut='ok', objet='Poésie du XIXᵉ au XXIᵉ siècle', titre='Cahier de Douai', auteur='Rimbaud',
                           sous=f"Parcours « Émancipations créatrices » · {len(p_douai)} fiches · {len(p_douai)} audios · "
                                + hm(sum(p['dur'] for p in p_douai)),
                           data='data/ecrit/douai.json',
                           pied="Fiches au format Markdown (pour NotebookLM) : dossier <a href=\"https://github.com/aminechekroune95-svg/Francais/tree/main/fiches/ecrit/douai\">fiches/ecrit/douai</a> du dépôt."),
                      dict(id='idees', statut='a-venir', objet="Littérature d'idées du XVIᵉ au XVIIIᵉ siècle", titre='À ajouter'),
                      dict(id='roman', statut='a-venir', objet='Roman et récit du Moyen Âge au XXIᵉ siècle', titre='À ajouter'),
                      dict(id='theatre', statut='a-venir', objet='Théâtre du XVIIᵉ au XXIᵉ siècle', titre='À ajouter')]),
  oral=dict(intro="Tes lectures linéaires : le texte annoté pour la diction (e muets, diérèses, liaisons, enjambements), "
                  "ton explication, et l'audio complet lu par la même voix que les fiches.",
            groupes=[dict(titre='Poésie · Cahier de Douai et parcours', textes=ORDRE)],
            a_venir=[dict(tag='Textes 5 à 7', titre='À ajouter')],
            partie2=[p['id'] for p in p_oral2]),
  liens={v: k for k, v in FICHE_DU_POEME.items()},
  liens_inv={k: ['douai', v] for k, v in FICHE_DU_POEME.items()},
  pied="Contenus : fiches et explications (Markdown) dans le dossier <a href=\"https://github.com/aminechekroune95-svg/Francais/tree/main/fiches\">fiches</a> du dépôt.",
)
if liste: cat['liste'] = liste
json.dump(cat, open('data/catalogue.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- coquille de l'app + service worker ----------
files = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png',
         './data/catalogue.json', './data/ecrit/douai.json'] + [f'./data/oral/{l}.json' for l in ORDRE] + [f"./{p['data']}" for p in p_oral2]
tpl = open('outils/template-index.html', encoding='utf-8').read()
h = hashlib.sha1()
for f in files[2:] + ['outils/template-index.html', 'outils/template-sw.js']:
    h.update(open(f if not f.startswith('./') else f[2:], 'rb').read())
V = h.hexdigest()[:10]
build = f"const BUILD={json.dumps(dict(v=V, shell='bacfr-shell-' + V, files=files), ensure_ascii=False)};"
open('index.html', 'w', encoding='utf-8').write(tpl.replace('/*__BUILD__*/', build))
fontcss = re.search(r'href="(https://fonts\.googleapis\.com/css2[^"]+)"', tpl).group(1).replace('&amp;', '&')
sw = open('outils/template-sw.js', encoding='utf-8').read().replace('__V__', V).replace('__FILES__', json.dumps(files)).replace('__FONTCSS__', json.dumps(fontcss))
open('sw.js', 'w', encoding='utf-8').write(sw)
print('ok', V, f"douai {len(p_douai)} pistes {cat['groupes']['douai']['mo']} Mo · oral {len(p_oral)} pistes {cat['groupes']['oral']['mo']} Mo")
