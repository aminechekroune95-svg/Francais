# -*- coding: utf-8 -*-
import re, html
from poemes import POEMES, VOIX, LIAISON_T

def split_enj(line):
    m = re.search(r'\s*(>>?)\s*$', line)
    return (line[:m.start()], m.group(1)) if m else (line, '')

def affichage(line):
    """-> (html annoté, texte brut, enjambement '', '>' ou '>>')"""
    body, enj = split_enj(line)
    plain = body.replace('(e)', 'e').replace('·', '').replace('‿', ' ').replace('[', '').replace(']', '')
    h = html.escape(body, quote=False)
    h = h.replace('(e)', '<b class="em">e</b>').replace('·', '<i class="di">·</i>').replace('‿', '<i class="li">‿</i>')
    h = h.replace('[', '<u class="rj">').replace(']', '</u>')
    if enj: h += ' <i class="en" title="enjambement">↪</i>'
    return h, plain, enj

def voix(line, fv='ee', iv='nat'):
    body, enj = split_enj(line)
    s = body
    for k in sorted(VOIX, key=len, reverse=True):
        s = s.replace(k, VOIX[k])
    # liaisons
    def lia(m):
        w = m.group(1)
        return (w + " t'") if w in LIAISON_T else (w + ' ')
    s = re.sub(r"([\w'’-]+)‿", lia, s)
    s = s.replace('[', '').replace(']', '').replace('·', '')
    # e muets : devant trait d'union -> eu ; finaux -> variante fv ; internes -> variante iv
    s = re.sub(r'\(e\)(?=-)', 'eu', s)
    fin = {'ee': 'e-e', 'eu': 'eu'}[fv]
    s = re.sub(r'\(e\)s?(?![\w])', fin, s)
    s = s.replace('(e)', {'nat': 'e', 'eu': 'eu'}[iv])
    s = s.strip()
    if enj and not re.search(r'[,;:.!?—–]$', s):
        s += ','
    return s

def feminin(line):
    body, _ = split_enj(line)
    w = re.sub(r'[^\w]+$', '', body.replace('(e)', 'e').replace('·', '').replace('[', '').replace(']', ''))
    return bool(re.search(r'(e|es)$', w))

if __name__ == '__main__':
    for k, p in POEMES.items():
        print('=====', k)
        for st in p['strophes']:
            for l, m in st:
                print(f"{m:2d} {'F' if feminin(l) else 'M'} | {voix(l)}   ||  {voix(l,'eu','eu')}")
            print()
