# Fiche Markdown -> texte à lire (paragraphes séparés par une ligne vide), pour outils/tts_fiches.py.
# Usage : python3 outils/md2speech.py <fiche.md> <sortie.txt>
import json, os, re, sys

ORD = {'I': 'Première partie', 'II': 'Deuxième partie', 'III': 'Troisième partie', 'IV': 'Quatrième partie'}
SIECLES = {'XVᵉ': 'quinzième', 'XVIᵉ': 'seizième', 'XVIIᵉ': 'dix-septième', 'XVIIIᵉ': 'dix-huitième',
           'XIXᵉ': 'dix-neuvième', 'XXᵉ': 'vingtième', 'XXIᵉ': 'vingt et unième'}
# graphies destinées à la voix seulement (le texte affiché ne change pas)
DIRE = [
    ('Napoléon III', 'Napoléon trois'), ('Louis XVI', 'Louis seize'), ('Louis Seize', 'Louis seize'),
    ("Anch'io", 'Ankio'), ('Credo in unum Deum', 'Crédo inn ounoum Déoum'), ('Credo in unam', 'Crédo inn ounam'),
    ('Clara Venus', 'Clara Vénus'), ('Oremus', 'Orémus'), ('Saint-Cloud', 'Saint-Clou'),
    ('À *** Elle', 'À, trois étoiles, Elle'), ('À ∗∗∗ Elle', 'À, trois étoiles, Elle'), ('JE est un autre', 'Je est un autre'),
    ('LUI. —', 'Lui :'), ('ELLE. —', 'Elle :'), ('1er', 'premier'), ('N°', 'numéro'),
]
NOMS = ['Rimbaud', 'Douai', 'Cahier']


def inline(t):
    t = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t)
    t = t.replace('**', '').replace('`', '')
    t = re.sub(r'(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])', r'\1', t)   # italiques
    return t


def phrase(t):
    t = t.strip()
    return t if not t or t[-1] in '.!?:;…»' else t + '.'


def vers(t):
    # « vers / vers » : une pause légère, sans lire la barre
    return re.sub(r'\s+/\s+', lambda m: ' ', re.sub(r'([^\s.,;:!?…])\s+/\s+', r'\1, ', t))


def casse(titre):
    # « SUJETS ET PLANS : les annales » -> « Sujets et plans : les annales »
    tete, sep, reste = titre.partition(' : ')
    if tete.upper() == tete:
        tete = tete.lower().capitalize()
        for n in NOMS: tete = re.sub(r'\b' + n.lower() + r'\b', n, tete)
    return tete + sep + reste


def tableau(rows):
    h = [c.strip() for c in rows[0].strip('|').split('|')]
    body = [[c.strip() for c in r.strip('|').split('|')] for r in rows[2:]]
    out = []
    for c in body:
        c = [inline(x) for x in c]
        if h[:2] == ['À éviter', 'À préférer']:
            out.append(f"On évitera d'écrire : {c[0]} On préférera : {c[1]}")
        elif h[0] == 'Date':
            d = c[0][0].upper() + c[0][1:]
            if re.match(r'\d', d): d = ('Les ' if 'et' in d.split(' ')[1:3] else 'Le ') + d
            out.append(f"{d} : {phrase(c[1])} En regard : {phrase(c[2])}")
        elif h[0] == 'N°':
            out.append(f"Poème {c[0]} : {c[1]}. {c[2][0].upper() + c[2][1:]} ; {phrase(c[3])} Portée : {phrase(c[4])}")
        elif h[0] == 'Modèle':
            out.append(f"{c[0]}, avec {c[1]} : Rimbaud en conserve {c[2]} ; ce qu'il retourne : {phrase(c[3])}")
        else:
            out.append(' '.join(phrase(f"{a} : {b}") for a, b in zip(h, c)))
    return out


def convertir(path, titres):
    fid = os.path.basename(path)[:-3]
    raw = open(path, encoding='utf-8').read()
    for a, b in DIRE: raw = raw.replace(a, b)
    lignes = raw.split('\n')
    paras, buf, quote, table = [], [], [], []

    def flush():
        if buf: paras.append(' '.join(buf)); buf.clear()
        if quote: paras.append(' '.join(quote)); quote.clear()
        if table: paras.extend(tableau(table)); table.clear()

    tete = lignes[0].lstrip('# ').strip()
    tag, _, ttl = tete.partition(' — ')
    if fid in titres and fid.startswith('p'):
        lab, _, nom = titres[fid].partition(' · ')
        paras.append(f"{lab} : {nom}.")
    elif tag.upper() == tag:
        paras.append(f"{tag.capitalize()}. {phrase(casse(inline(ttl)))}")
    else:
        paras.append(phrase(inline(tag) + ' : ' + inline(ttl)))
    for l in lignes[1:]:
        s = l.strip()
        if not s: flush(); continue
        if s == '---': flush(); continue
        if s.startswith('|'):
            if buf or quote: flush()
            table.append(s); continue
        if table: flush()
        if s.startswith('#'):
            flush(); h = inline(s.lstrip('#').strip())
            m = re.match(r'(\d+)\.\s+(.*)', h)
            if m: h = (f"Sujet {m.group(1)} : " if fid.startswith('10-') else f"{m.group(1)}. ") + m.group(2)
            paras.append(phrase(h.replace(' — ', ' : '))); continue
        if s.startswith('>'):
            if buf: flush()
            q = s.lstrip('>').strip()
            if not q:
                if quote: paras.append(' '.join(quote)); quote.clear()
                continue
            quote.append(q); continue
        if quote: flush()
        if re.match(r'[-*] ', s):
            flush(); buf.append(s[2:]); flush(); continue
        if s.startswith('*') and s.endswith('*') and not s.startswith('**'):
            flush(); paras.append(phrase(inline(s).replace(' · ', ', '))); continue
        buf.append(s)
    flush()

    out = []
    for p in paras:
        m = re.match(r'\*\*(I{1,3}|IV)\.\s+', p)
        if m: p = ORD[m.group(1)] + '. ' + p[m.end():]
        p = inline(p)
        for k, v in SIECLES.items(): p = p.replace(k, v)
        p = re.sub(r'\bLUI\b', 'Lui', re.sub(r'\bELLE\b', 'Elle', p))
        p = vers(p)
        p = re.sub(r'\s+', ' ', p).strip()
        if p: out.append(p)
    return out


if __name__ == '__main__':
    titres = json.load(open(os.path.join(os.path.dirname(__file__), 'titres.json'), encoding='utf-8'))
    src, dst = sys.argv[1:3]
    open(dst, 'w', encoding='utf-8').write('\n\n'.join(convertir(src, titres)) + '\n')
